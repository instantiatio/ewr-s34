"""Memebase accounting and tie-breaking. Optional Python 3.11+ helper, local POSIX."""
import argparse
import hashlib
import json
import os
import stat
import sys
from contextlib import contextmanager
from datetime import date, datetime
from pathlib import Path

from memebase_index import DATE, TIMESTAMP, is_single_line_text, unique_keys

LISTS = ("engrams", "applied", "presented")
OLD = {"timestamp", "project", "event", "engrams"}
CURRENT = OLD | set(LISTS)
DATA_ERRORS = (OSError, KeyError, TypeError, ValueError, RecursionError, ImportError)


def identifier(value):
    if not is_single_line_text(value) or not value.strip():
        raise ValueError("Expected a nonempty single-line identifier")
    return value


def day(value, zone=None):
    if value is None:
        return None
    if not isinstance(value, str):
        raise ValueError("Invalid date")
    if DATE.fullmatch(value):
        return date.fromisoformat(value)
    if not TIMESTAMP.fullmatch(value) or (not value.endswith("Z") and int(value[-2:]) >= 60):
        raise ValueError("Expected ISO timestamp with UTC offset")
    dt = datetime.fromisoformat(value)
    return (dt.astimezone(zone) if zone else dt).date()


def encode(row):
    return (json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n").encode()


def parse(raw):
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique_keys)


def regular(path):
    if not stat.S_ISREG(path.lstat().st_mode):
        raise ValueError(f"Expected a regular {path.name}")
    return path


@contextmanager
def locked(root, write=False):
    import fcntl
    path = regular(root / "Usage.jsonl")
    flags = (os.O_RDWR | os.O_APPEND if write else os.O_RDONLY) | os.O_NOFOLLOW
    with os.fdopen(os.open(path, flags), "a+b" if write else "rb", buffering=0) as f:
        fcntl.flock(f, fcntl.LOCK_EX if write else fcntl.LOCK_SH)
        if not os.path.samestat(path.lstat(), os.fstat(f.fileno())):
            raise OSError("Ledger replaced during access")
        f.seek(0)
        yield f


def legacy_prefix(root, raw):
    path = root / "Usage.legacy.json"
    try:
        regular(path)
    except FileNotFoundError:
        return 0, {}
    info = parse(path.read_bytes())
    if not isinstance(info, dict) or set(info) != {"bytes", "sha256", "last_used"}:
        raise ValueError("Invalid legacy witness")
    end = info["bytes"]
    if (type(end) is not int or not 0 <= end <= len(raw)
            or (end and raw[end - 1] != 10)):
        raise ValueError("Legacy byte count must end on a complete record within the ledger")
    if hashlib.sha256(raw[:end]).hexdigest() != info["sha256"]:
        raise ValueError("Migrated usage history differs from the verified prefix")
    dates = info["last_used"]
    if not isinstance(dates, dict):
        raise ValueError("Invalid legacy dates")
    for key, value in dates.items():
        identifier(key)
        if not isinstance(value, str) or not DATE.fullmatch(value):
            raise ValueError("Invalid preserved last-use date")
        day(value)
    return end, dates


def validate(row, imported=False):
    if not isinstance(row, dict) or set(row) not in (OLD, CURRENT):
        raise ValueError("Expected four historical or six current fields")
    if imported and set(row) != OLD:
        raise ValueError("Unexpected action data in imported prefix")
    identifier(row["event"])
    if not imported or row["project"] is not None:
        identifier(row["project"])
    stamp = row["timestamp"]
    day(stamp)
    if not imported and (stamp is None or not TIMESTAMP.fullmatch(stamp)):
        raise ValueError("Require timestamp and offset outside the legacy prefix")
    for name in LISTS:
        ids = row.get(name, [])
        if not isinstance(ids, list) or len({identifier(k) for k in ids}) != len(ids):
            raise ValueError(f"Invalid or duplicate IDs in {name}")
    if not any(row.get(name) for name in LISTS):
        raise ValueError("Empty event")


def decode(root, raw):
    if raw and not raw.endswith(b"\n"):
        raise ValueError("Incomplete final line. Reconcile before retrying")
    end, dates = legacy_prefix(root, raw)
    events, imported_ids = {}, set()
    offset = 0
    for line in raw.split(b"\n")[:-1]:
        row = parse(line)
        validate(row, imported=offset < end)
        key = row["event"]
        if key in events:
            raise ValueError(f"Duplicate event: {key}")
        events[key] = row
        if offset < end:
            imported_ids.update(row["engrams"])
        offset += len(line) + 1
    if dates.keys() - imported_ids:
        raise ValueError("Legacy dates refer to missing imported engrams")
    return events, dates


def read(root):
    with locked(root) as f:
        return decode(root, f.read())


def empty_stats():
    return dict(legacy_count=0, legacy_last_used=None, retrieved=0, applied=0,
                presented=0, qualifying_count=0, last_qualified=None)


def summary(history, exclude_event=None):
    """Count only distinct (event, note) pairs. Dates use the recorded offset."""
    events, dates = history
    result = {}
    for key, row in events.items():
        if key == exclude_event:
            continue
        if "applied" not in row:
            for note in row["engrams"]:
                item = result.setdefault(note, empty_stats())
                item["legacy_count"] += 1
                item["legacy_last_used"] = max(item["legacy_last_used"] or "",
                                               row["timestamp"][:10] if row["timestamp"] else "",
                                               dates.get(note, "")) or None
            continue
        for name, field in zip(LISTS, ("retrieved", "applied", "presented")):
            for note in row[name]:
                result.setdefault(note, empty_stats())[field] += 1
        for note in set(row["applied"]).union(row["presented"]):
            item = result[note]
            item["qualifying_count"] += 1
            item["last_qualified"] = max(item["last_qualified"] or "", row["timestamp"][:10])
    return result


def catalog(root):
    index = parse(regular(root / "Index.yaml").read_bytes())
    if (not isinstance(index, dict) or index.get("schema_version") != 3
            or not isinstance(index.get("entries"), list)):
        raise ValueError("Expected JSON-form schema 3 index")
    result = {}
    for entry in index["entries"]:
        meta = entry["metadata"]
        note = identifier(meta["id"])
        if note in result:
            raise ValueError(f"Duplicate index ID: {note}")
        captured = meta.get("date")
        if captured is not None and (not isinstance(captured, str) or not DATE.fullmatch(captured)):
            raise ValueError(f"Invalid capture date for {note}")
        day(captured)
        result[note] = captured
    return result


def known(index, ids):
    missing = set(ids) - index.keys()
    if missing:
        raise ValueError(f"Unknown engram IDs: {sorted(missing)}")


def rank(root, ids, exclude_event=None, *, no_history=False):
    """Order ONE preselected, equally applicable group. No automatic retrieval."""
    index = catalog(root)
    candidates = {identifier(k) for k in ids}
    known(index, candidates)
    warning = None
    stats = {}
    if no_history:
        warning = "History excluded for the whole group. Using capture dates and IDs."
    else:
        try:
            stats = summary(read(root), exclude_event)
        except DATA_ERRORS as error:
            warning = f"History unavailable, using capture dates and IDs for the whole group: {error}"

    def order(note):
        item = stats.get(note, empty_stats())
        when = item["last_qualified"] or index[note]
        return (-(day(when).toordinal() if when else 0), -item["qualifying_count"], note)

    return {"ids": sorted(candidates, key=order), "warning": warning}


def batch(project, event, ids=(), timestamp=None, *, applied=(), presented=()):
    row = dict(project=project, event=event,
               timestamp=datetime.now().astimezone().isoformat() if timestamp is None else timestamp)
    for name, values in zip(LISTS, (ids, applied, presented)):
        if isinstance(values, str):
            raise ValueError(f"Expected a collection for {name}")
        row[name] = sorted({identifier(i) for i in values})
    if not any(row[name] for name in LISTS):
        return None
    validate(row)
    return row


def append(root, row):
    if row is None:
        return False
    validate(row)
    if set(row) != CURRENT:
        raise ValueError("New writes require all three lists")
    with locked(root, write=True) as f:
        events, _ = decode(root, f.read())
        old = events.get(row["event"])
        if old is not None:
            if (set(old) == CURRENT and old["project"] == row["project"]
                    and all(set(old[k]) == set(row[k]) for k in LISTS)):
                # A previous caller may have lost the sync response.
                os.fsync(f.fileno())
                return False
            raise ValueError("Conflicting event ID. Reconcile the original batch")
        known(catalog(root), set().union(*(row[k] for k in LISTS)))
        payload = encode(row)
        end = f.tell()
        if f.write(payload) != len(payload):
            raise OSError("Short append. Check tail before retrying")
        os.fsync(f.fileno())
        f.seek(end)
        if f.read() != payload or not os.path.samestat((root / "Usage.jsonl").lstat(), os.fstat(f.fileno())):
            raise OSError("Append uncertain. Reconcile by event ID")
    return True


def record(root, project, event, ids=(), timestamp=None, *, applied=(), presented=()):
    return append(root, batch(project, event, ids, timestamp, applied=applied, presented=presented))


def pending_path(project, event):
    base = Path(__file__).resolve().parents[1] / "project" / "handoff" / "dec-pending"
    if base.resolve() != base:
        raise ValueError("Unexpected pending directory symlink")
    name = hashlib.sha256(encode([identifier(project), identifier(event)])).hexdigest()
    return base / (name + ".json")


def stage(root, row):
    """Keep the entire proposed event outside memory until delivery is verified."""
    if row is None:
        return None
    validate(row)
    if set(row) != CURRENT or not row["presented"]:
        raise ValueError("Stage requires a proposed presentation")
    path = pending_path(row["project"], row["event"])
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    data = encode({"memory": str(root.resolve(strict=True)), "proposed": row})
    with os.fdopen(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "wb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    if path.read_bytes() != data:
        raise OSError("Uncertain pending write")
    return path


def confirm(root, project, event, delivered):
    """Caller supplies IDs actually observed in chat, after checking the message."""
    path = pending_path(project, event)
    raw = regular(path).read_bytes()
    item = parse(raw)
    row = item["proposed"]
    validate(row)
    if (item["memory"] != str(root.resolve(strict=True)) or row["project"] != project
            or row["event"] != event or set(row) != CURRENT or not row["presented"]):
        raise ValueError("Pending batch does not match memory, project and event")
    if set(delivered) != set(row["presented"]):
        raise ValueError("Delivery differs. Reconcile all lists against the actual message")
    changed = append(root, row)
    # A lost response before cleanup is safe: the same event replays unchanged.
    if regular(path).read_bytes() != raw:
        raise ValueError("Pending record changed during confirmation")
    path.unlink()
    return changed


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("memebase", type=Path)
    commands = parser.add_subparsers(dest="action", required=True)
    for name in ("record", "stage", "confirm"):
        cmd = commands.add_parser(name, allow_abbrev=False)
        cmd.add_argument("--project", required=True)
        cmd.add_argument("--event", required=True)
        if name == "confirm":
            cmd.add_argument("--delivered", action="append", required=True, metavar="ID")
        else:
            cmd.add_argument("--timestamp")
            cmd.add_argument("--applied", action="append", default=[], metavar="ID")
            cmd.add_argument("--presented", action="append", default=[], metavar="ID")
            cmd.add_argument("ids", nargs="*", help="freshly retrieved IDs")
    commands.add_parser("check")
    commands.add_parser("stats").add_argument("ids", nargs="*")
    tie = commands.add_parser("rank", help="order a single equally applicable group")
    tie.add_argument("--exclude-event")
    tie.add_argument("--no-history", action="store_true", help="ignore known unreliable history")
    tie.add_argument("ids", nargs="+")
    args = parser.parse_args()
    try:
        root = args.memebase.resolve(strict=True)
        if args.action in ("record", "stage"):
            row = batch(args.project, args.event, args.ids, args.timestamp,
                        applied=args.applied, presented=args.presented)
            if args.action == "stage":
                print(stage(root, row) or "unchanged")
                return
            result = "recorded" if append(root, row) else "unchanged"
        elif args.action == "confirm":
            result = "recorded" if confirm(root, args.project, args.event, args.delivered) else "unchanged"
        elif args.action == "rank":
            result = rank(root, args.ids, args.exclude_event, no_history=args.no_history)
        else:
            history = read(root)
            data = summary(history)
            if args.action == "check":
                result = {"events": len(history[0]), "engrams": len(data),
                          "legacy_events": sum(set(row) == OLD for row in history[0].values())}
                for key in ("legacy_count", "retrieved", "applied", "presented", "qualifying_count"):
                    result[key] = sum(v[key] for v in data.values())
            else:
                result = {k: data.get(k, empty_stats()) for k in args.ids or sorted(data)}
        print(result if isinstance(result, str) else json.dumps(result, ensure_ascii=False))
    except DATA_ERRORS as error:
        parser.exit(1, f"Memebase usage: {error}\n")


if __name__ == "__main__":
    main()
