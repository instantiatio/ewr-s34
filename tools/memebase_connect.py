#!/usr/bin/env python3
"""Inspect and connect an existing local Memebase under exclusive maintenance."""
import argparse
import hashlib
import json
import os
import re
import shutil
import stat
import tempfile
import uuid
from contextlib import contextmanager, nullcontext
from pathlib import Path

import memebase_index as idx
import memebase_usage as usage

PROJECT = Path(__file__).resolve().parents[1]
FIELDS = {'use_events', 'last_used', 'use_count'}
INDEX, LOG, WITNESS, GUIDE = 'Index.yaml', 'Usage.jsonl', 'Usage.legacy.json', 'Readmemebase.md'
ERRORS = usage.DATA_ERRORS + (RuntimeError, AttributeError, OverflowError)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def encode(obj):
    return (json.dumps(obj, sort_keys=True, ensure_ascii=False, allow_nan=False) + '\n').encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def tree(root):
    """Fingerprint every regular file and directory. Never follow a linked subtree."""
    found = {}
    def visit(path):
        st = path.lstat()
        key = str(path.relative_to(root))
        if stat.S_ISDIR(st.st_mode):
            found[key] = None
            for item in path.iterdir():
                visit(item)
        else:
            require(stat.S_ISREG(st.st_mode), f'Unsupported link or special file: {key}')
            with path.open('rb') as f:
                found[key] = hashlib.file_digest(f, 'sha256').hexdigest()
    require(root.is_dir(), 'Expected an existing Memebase directory')
    visit(root)
    return found


def history(meta):
    events = meta.get('use_events') or []
    ids = {usage.identifier(e) for e in events}
    count = meta.get('use_count')
    require(len(ids) == len(events), f"Duplicate use_events for {meta['id']}")
    require(count is None or count == len(ids),
            f"Cannot reconcile use_count and event IDs for {meta['id']}. Preserve totals and recover missing evidence")
    last = meta.get('last_used') or ''
    require(ids or not last, f"Last use without events for {meta['id']}")
    return ids, last


def clean(meta):
    return {k:v for k,v in meta.items() if k not in FIELDS}


def verify_index(root, rows):
    require(not (root/'Index.md').exists(),
            'Legacy Index.md: transfer and verify navigation on a copy first (DEC, Migrate an existing Memebase)')
    require((root/INDEX).is_file(), 'Missing Index.yaml. Reconcile the original catalogue before switching')
    raw = (root/INDEX).read_bytes()
    text = raw.decode('utf-8-sig')
    parsed = idx.JSON.decode(text) if text.lstrip().startswith('{') else idx.portable_mapping(text)
    version = parsed['schema_version']
    require(type(version) is int and version in (2,3), f'Unsupported index schema {version}. Check legacy navigation')
    require(set(parsed) == {'schema_version','entries'} and isinstance(parsed['entries'],list),
            'Unknown index shape')
    entries = parsed['entries']
    require(len(entries)==len(rows), 'Index and source membership differ')
    by_path = {r['path']:r for r in rows}
    for entry in entries:
        path = entry['path']
        require(path in by_path, f'Duplicate, missing or unsafe index path: {path}')
        row = by_path.pop(path)
        meta = row['metadata']
        if version == 2:
            flat = idx.query_view(row)
            require({'path','id','kind','status'} <= entry.keys(), 'Incomplete schema 2 entry')
            if 'source' in entry:
                stamp = entry['source']
                require(isinstance(stamp, list) and len(stamp)==5 and all(type(n) is int for n in stamp),
                        f'Unrecognized source stamp in schema 2: {path}')
            require(all(k == 'source' or (k in flat and encode(flat[k]) == encode(v))
                        for k,v in entry.items()), f'Schema 2 data differ: {path}')
            if meta.get('importance') is None:
                body = split_note(root/path)[2].decode()
                require(not re.search(r'(?im)^#+\s*(importance|важность)\s*$',body),
                        f'Check legacy Markdown importance for {path} before transfer')
            continue
        require(set(entry)=={'metadata','path'}, 'Unrecognized index fields')
        prev = entry['metadata']
        require(encode(clean(prev))==encode(clean(meta)), f'Non-usage metadata drift: {path}')
        idx.validate_metadata(prev)
        old, last = history(prev)
        now, current = history(meta)
        require(old <= now and last <= current and (old != now or last == current or not last),
                f'Index history ahead of or inconsistent with the source: {path}')
        require(not (FIELDS & prev.keys()) or FIELDS & meta.keys(), f'Partial migration: {path}')
    return version, raw != idx.encoded_index(rows).encode()


def split_note(path):
    raw = path.read_bytes()
    start = re.match(rb'(?:\xef\xbb\xbf)?---(\r\n|\n|\r)', raw)
    require(start, f'Invalid front matter: {path}')
    end = re.compile(rb'(?<=[\r\n])(?:---|\.\.\.)(?:\r\n|\n|\r|$)').search(raw,start.end())
    require(end, f'Unterminated front matter: {path}')
    return start[0],raw[start.end():end.start()],raw[end.start():]


def strip_fields(path, wanted):
    start, header, tail = split_note(path)
    if header.lstrip().startswith(b'{'):
        new = json.dumps(wanted,ensure_ascii=False,allow_nan=False,indent=2)
        new = idx.INDEX_YAML_ESCAPE.sub(lambda m: f'\\u{ord(m[0]):04x}',new)
        eol = b'\r\n' if start.endswith(b'\r\n') else start[-1:]
        head = new.encode().replace(b'\n',eol)+eol
    else:
        keep, skip = [], False
        for line in header.splitlines(keepends=True):
            if re.match(rb'^[a-zA-Z_]',line):
                skip = bool(re.match(rb'^(?:use_count|last_used|use_events):',line))
            if not skip or not line.strip() or line.lstrip().startswith(b'#'):
                keep.append(line)
        head = b''.join(keep)
    path.write_bytes(start+head+tail)
    require(split_note(path)[2]==tail and encode(idx.read_metadata(path))==encode(wanted),
            f'Content verification failed: {path}')


def guide_name(root):
    names = [p.name for p in root.iterdir() if p.name.casefold()==GUIDE.casefold()]
    require(len(names)<=1, 'Multiple memory handbooks. Reconcile them before connection')
    return names[0] if names else GUIDE


def handbook(root):
    template = (PROJECT/'docs'/GUIDE).read_text(encoding='utf-8')
    path = root/guide_name(root)
    if not path.exists():
        return False, None
    data = path.read_bytes()
    text = data.decode()
    old = 'Among equally applicable engrams, prefer '
    legacy = old in text and 'Usage.jsonl' not in text
    if old not in text:
        # An earlier six-field guide needs just its presentation paragraph replaced.
        lines = text.splitlines(keepends=True)
        matches = [i for i, line in enumerate(lines)
                   if digest(line.rstrip('\r\n').encode()) == DELIVERY_GUIDE]
        if not matches:
            return False, None
        require(len(matches) == 1, 'Review duplicate accounting instructions')
        pos = matches[0]
        current = next(l for l in template.splitlines() if l.startswith('For one working question'))
        ending = lines[pos][len(lines[pos].rstrip('\r\n')):]
        lines[pos] = current + ending
        return False, ''.join(lines).encode()
    start = template.index('For one working question')
    new = template[start:template.index('## Importance', start)].rstrip()
    # Update exact recognized lines only. Similar local instructions are not ours.
    lines = text.splitlines(keepends=True)
    matches = [i for i,line in enumerate(lines) if line.startswith(old)]
    require(len(matches)==1, 'Review custom handbook instructions before connecting')
    pos = matches[0]
    line = lines[pos].rstrip('\r\n')
    require(digest(line.encode()) in KNOWN_GUIDES,'Review custom legacy handbook instructions first')
    ending = lines[pos][len(line):]
    lines[pos] = new.replace('\n', ending or '\n') + ending
    current = next(l for l in template.splitlines() if l.startswith('- `Usage.jsonl` holds '))
    obsolete = current.replace('shared event history.', 'shared retrieval history.')
    for i, original in enumerate(lines):
        if original.rstrip('\r\n') == obsolete:
            lines[i] = current + original[len(obsolete):]
    return legacy, ''.join(lines).encode()


# Recognized accounting paragraphs only. Preserve local language and unrelated guidance.
DELIVERY_GUIDE = '857aab99254e2faec9c2ef9ff420c17032df9b7e5e8c841343bd33046db8a295'
KNOWN_GUIDES = {
    '1f01b43e9b49c409a0bc785b3ed40237582c3fc2e84fd78bec2cef70c4e743b2',
    '2cd52b364b5ea43158c0607bbddb955a0280ea29a00151fc8dfff07e16cf46b2',
    'a86af3586623c9cb16524e06cf3fc50e80b24c36650c352754278613e4d23c0a',
}


def analyze(root):
    reserved = {k.casefold():k for k in (INDEX, LOG, WITNESS, 'Engrams', 'Index.md')}
    for entry in root.iterdir():
        expected = reserved.get(entry.name.casefold(), entry.name)
        require(entry.name==expected, f'Check spelling of reserved path {entry.name}. Expected {expected}')
    rows = idx.rows_from_sources(root,idx.scan(root))
    version, rebuild = verify_index(root,rows)
    old_guide, guide = handbook(root)
    embedded = any(FIELDS & r['metadata'].keys() for r in rows)
    have_log = (root/LOG).exists()
    groups, dates = {}, {}
    for row in rows:
        meta = row['metadata']
        key = usage.identifier(meta['id'])
        events, day = history(meta)
        for event in events:
            groups.setdefault(event,[]).append(key)
        if day:
            dates[key] = day
    if have_log:
        require(not embedded,'Mixed inline counters and ledger. Reconcile both histories before connection')
        records, _ = usage.read(root)
        keys = {r['metadata']['id']:None for r in rows}
        for rec in records.values():
            for field in usage.LISTS:
                usage.known(keys,rec.get(field,()))
        legacy = sum(set(r)==usage.OLD for r in records.values())
        kind = 'mixed' if 0 < legacy < len(records) else 'four-field' if legacy else 'current'
    else:
        require(not (root/WITNESS).exists(), 'Missing ledger with an existing witness')
        require(not (root/guide_name(root)).exists() or 'Usage.jsonl' not in (root/guide_name(root)).read_text(encoding='utf-8'),
                'Missing ledger in a ledger-based memory. Recover it from a verified backup')
        require(embedded or old_guide or version==2, 'Missing ledger of unknown origin. Check backups first')
        kind = 'inline' if embedded else 'legacy-empty-history'
    info = dict(format=kind, schema=version, engrams=len(rows), rebuild_index=rebuild or embedded,
                migrate=not have_log, update_handbook=guide is not None,
                events=len(records) if have_log else len(groups),
                legacy_events=legacy if have_log else len(groups))
    return info,rows,groups,dates,guide


def convert(root, plan):
    info, rows, groups, dates, guide = plan
    if info['migrate']:
        raw = b''.join(usage.encode(dict(timestamp=None,project=None,event=e,engrams=sorted(ids)))
                       for e,ids in sorted(groups.items()))
        with (root/LOG).open('xb') as f:
            f.write(raw)
        if raw:
            with (root/WITNESS).open('xb') as f:
                f.write(encode(dict(bytes=len(raw),sha256=digest(raw),last_used=dates)))
        for row in rows:
            meta = row['metadata']
            if FIELDS & meta.keys():
                strip_fields(root/row['path'],clean(meta))
    if guide is not None:
        (root/guide_name(root)).write_bytes(guide)
    if info['rebuild_index']:
        sources = idx.scan(root)
        actual = idx.rows_from_sources(root,sources)
        expected = [dict(path=r['path'],metadata=clean(r['metadata'])) for r in rows]
        require(encode(expected)==encode(actual), 'Converted metadata or paths differ')
        idx.write_index(root/INDEX,idx.encoded_index(actual),root,sources)
    if info['migrate']:
        events, preserved = usage.read(root)
        require({e:r['engrams'] for e,r in events.items()}=={e:sorted(ids) for e,ids in groups.items()}
                and dates==preserved and all(set(r)==usage.OLD for r in events.values()),
                'Legacy event membership or dates changed')


def verify(root):
    info, rows, *_ = analyze(root)
    require(not needs_work(info),'Unfinished migration')
    require(usage.catalog(root)=={r['metadata']['id']:r['metadata'].get('date') for r in rows},
            'Reopened catalogue differs')
    if rows:
        sample = rows[0]
        require(idx.read_metadata(root/sample['path'])==sample['metadata'],'Lookup failed')
    return info


def needs_work(info):
    return info['rebuild_index'] or info['migrate'] or info['update_handbook']


@contextmanager
def maintenance(directory):
    import fcntl
    fd = os.open(directory,os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(fd,fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield
    finally:
        os.close(fd)


def atomic(path, data):
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        staged = Path(tmp)/path.name
        with staged.open('xb') as f:
            os.fchmod(f.fileno(),stat.S_IMODE(path.stat().st_mode) if path.exists() else 0o600)
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(staged,path)


def paths():
    handoff = PROJECT/'project/handoff'
    require(handoff.resolve()==handoff and handoff.is_dir(),'Unsafe or missing project handoff directory')
    return PROJECT/'ARCHITECTURE.json',handoff/'dec-connect.json'


def target_config(original, root):
    config = usage.parse(original)
    dec = config['work_support']['DEC']
    previous = dec.get('usage_project')
    dec['usage_project'] = usage.identifier(previous) if previous is not None else str(uuid.uuid4())
    current = dec.get('field_index')
    if not current or (PROJECT/current).resolve()!=root/INDEX:
        current = os.path.relpath(root/INDEX,PROJECT)
    dec.update(enabled=True,field_index=current)
    if usage.parse(original)==config:
        return original
    return (json.dumps(config,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode()


def fingerprint(root):
    return digest(encode(tree(root)))


def recover(root):
    """Finalize a verified switch or restore the original tree under the old settings."""
    cfg,pending = paths()
    data = usage.parse(usage.regular(pending).read_bytes())
    require(data['root']==str(root),'A different memory connection is pending. Reconcile it first')
    name = data['work']
    require(re.fullmatch(r'\.ewr-memebase-[0-9a-f]{32}',name),'Invalid recovery location')
    work = (root.parent if data['swap'] else pending.parent)/name
    require(work.resolve()==work and work.is_dir(),'Recovery directory changed')
    require(usage.regular(work/'transition.json').read_bytes()==encode(data),
            'Transition records disagree. Check the original attempt')
    before = work/'original'
    require(not before.is_symlink(),'Unsafe backup path')
    require(digest(usage.regular(work/'ARCHITECTURE.before').read_bytes())==data['config_before'],
            'Configuration backup changed')
    actual = digest(usage.regular(cfg).read_bytes())
    require(actual in (data['config_before'],data['config_after']),'Connection changed externally. Reconcile manually')
    active = fingerprint(root) if root.exists() else None
    if data['swap'] and before.exists() and fingerprint(before)!=data['before']:
        # A concurrent edit crossed the first rename. Put that exact tree back
        # only while the original path is vacant and no new configuration is active.
        if active is None and not os.path.lexists(root) and actual==data['config_before']:
            before.rename(root)
        raise ValueError('Original changed. Inspect the preserved source before retrying')
    if actual==data['config_after'] and active==data['after']:
        require(not data['swap'] or before.exists(),'Missing original backup')
        verify(root)
        state = 'connected'
    else:
        require(actual==data['config_before'],'New settings with divergent memory. Reconcile before continuing')
        if data['swap'] and before.exists():
            if active is not None:
                require(active==data['after'],'Memory changed after switch. Preserve both versions')
                require(not (work/'held').exists(),'Recovery conflict')
                root.rename(work/'held')
            require(not os.path.lexists(root),'Memory path occupied')
            before.rename(root)
        require(fingerprint(root)==data['before'],'Original memory changed. Reconcile before continuing')
        state = 'restored'
    pending.unlink()
    return dict(status=state,work=str(work))


def connect(root, clients):
    cfg,pending = paths()
    require(not os.path.lexists(pending),'Interrupted connection. Use recover on the same memory first')
    require(clients in ('sole','verified'),'Confirm exclusive use or verified compatible clients before connection')
    original = usage.regular(cfg).read_bytes()
    require(not (root/'.git').is_symlink(), 'Linked repository metadata')
    target = target_config(original,root)
    manifest = tree(root)
    plan = analyze(root)
    info = plan[0]
    swap = needs_work(info)
    if not swap and original==target:
        verify(root)
        return dict(status='already-connected',**info)
    require(not swap or not (root/'.git').exists(),'Use a verified separate copy for a repository root')
    work = (root.parent if swap else pending.parent)/('.ewr-memebase-'+uuid.uuid4().hex)
    work.mkdir(mode=0o700)
    try:
        atomic(work/'ARCHITECTURE.before',original)
        before = digest(encode(manifest))
        after = before
        if swap:
            candidate = work/'candidate'
            shutil.copytree(root,candidate,symlinks=True)
            require(tree(candidate)==manifest,'Backup copy differs from original')
            # Bind conversion to the copied sources, including legacy metadata.
            copied = analyze(candidate)
            require(copied==plan, 'Snapshot and original plan differ')
            convert(candidate,copied)
            verify(candidate)
            updated = tree(candidate)
            allowed = {INDEX,LOG,WITNESS,guide_name(root)} | {r['path'] for r in plan[1] if FIELDS & r['metadata'].keys()}
            require({p:h for p,h in updated.items() if p not in allowed} ==
                    {p:h for p,h in manifest.items() if p not in allowed}, 'Unrelated files changed')
            if not info['migrate']:
                require(all(manifest.get(p)==updated.get(p) for p in (LOG,WITNESS)),'Existing ledger changed')
            after = digest(encode(updated))
        transaction = dict(root=str(root),work=work.name,swap=swap,before=before,after=after,
                           config_before=digest(original),config_after=digest(target))
        atomic(work/'transition.json',encode(transaction))
        require(fingerprint(root)==before and usage.regular(cfg).read_bytes()==original,
                'Source or configuration changed while preparing the connection')
        atomic(pending,encode(transaction))
        if swap:
            root.rename(work/'original')
            require(fingerprint(work/'original')==before,'Original changed at switch')
            require(not os.path.lexists(root),'Memory path occupied')
            candidate.rename(root)
        verify(root)
        require(fingerprint(root)==after,'Unexpected data at active path')
        require(usage.regular(cfg).read_bytes()==original,'Project settings changed during connection')
        if original!=target:
            atomic(cfg,target)
        require(usage.regular(cfg).read_bytes()==target,'Cannot verify active project settings')
        pending.unlink()
        return dict(status='connected',source=info,work=str(work),
                    backup=str(work/'original') if swap else None)
    except BaseException as error:
        if os.path.lexists(pending):
            try:
                result = recover(root)
            except Exception as recovery_error:
                raise RuntimeError(f'{error}. Recovery held at {work}: {recovery_error}') from error
            if result['status']=='connected':
                return result
        raise RuntimeError(f'{error}. Original retained. Inspect {work}') from error


def run(memory,action,clients=None):
    memory = Path(memory).expanduser()
    require(not memory.is_symlink(),'Select the actual memory directory, not a link')
    root = memory.resolve()
    require(not (PROJECT/'project/handoff').is_relative_to(root), 'Connection state cannot be stored inside memory')
    require(root!=root.parent and not PROJECT.is_relative_to(root),'Unsafe memory root')
    if action=='inspect':
        require(not os.path.lexists(paths()[1]),'Interrupted connection. Recover the previous attempt first')
        tree(root)
        plan = analyze(root)
        return dict(status='migration-needed' if needs_work(plan[0]) else 'compatible',**plan[0])
    with maintenance(PROJECT):
        with maintenance(root.parent) if root.parent!=PROJECT else nullcontext():
            if action=='recover':
                return recover(root)
            require(action=='connect','Unknown connection action')
            return connect(root,clients)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument('memory',type=Path)
    parser.add_argument('action',choices=['inspect','connect','recover'])
    parser.add_argument('--clients',choices=['sole','verified'],
                        help='Attest a single installation or a tested, paused client set')
    args = parser.parse_args()
    try:
        print(json.dumps(run(args.memory,args.action,args.clients),ensure_ascii=False))
    except ERRORS as error:
        parser.exit(1,f'Memebase connection held: {error}\n')
