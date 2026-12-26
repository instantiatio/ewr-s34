# DEC — Dynamic Engram Control

> What from our experience can help us now and in the future?

DEC helps EWR S34 reuse joint experience and propose what to remember. The working agent performs DEC using Markdown and available file operations. [ARCHITECTURE.json](../ARCHITECTURE.json) holds the connection settings in `work_support.DEC`. If DEC is disabled, memory is unavailable, or no entry fits, CF and DMG continue from their other grounds. For an explicit memory request, report the relevant limitation.

Memebase is the working engram store. Memebase and DEC form the current EWR S34 memory architecture.

The earlier Associative Field architecture and its associated mechanisms are historical research. Its trial results apply to the versions and conditions tested.

## Capabilities and boundaries

| Capability | Contribution to joint work | Operational rule |
| --- | --- | --- |
| Initiated recall | Recognize a material work cue and bring applicable experience into the current decision without a special recall command. | [Find experience](#find-experience) |
| Shared tasks and events | Record and reschedule commitments in Memebase and find dated records across connected installations. | [Tasks, events, and the structured index](#tasks-events-and-the-structured-index) |
| Connected understanding | Recover a bounded synthesis, distinction, or open question from relevant engrams and state its effect on the next action. | [Find experience](#find-experience) |
| Experience acquisition | Notice a reusable acquisition and relate it to existing experience, within the current proposal mode; new memory content is saved only when authorized. | [Propose what to remember](#propose-what-to-remember) |
| Usage and continuation | Record retrievals, applications and presentations together. Recover uncertain writes by event ID. | [Count actual use](#count-actual-use) |
| Conditional revision | Retain sources, applicability, exceptions and replacement scope when confirmed memory content changes. | [Record a confirmed change](#record-a-confirmed-change) |

The working agent enacts these rules through the available ADE. They introduce no background memory service, whole-memory search before every operation, or automatic permission to change engram content. Proposal modes control capture initiative, not retrieval. Routine authorized event accounting and confirmation of new memory content remain separate. [ConOps](EWR_CONOPS.md#memebase-and-dec) explains the functional relationships; [STATUS](../STATUS.md) states the checked scope and remaining limits.

## Connect Memebase

A clean installation has `work_support.DEC.enabled` set to `false` and `field_index` set to `null`. To connect or replace Memebase, give the agent the directory path and ask it to connect that memory. The agent performs these steps in the chosen installation.

### Detect and connect

The working agent handles detection, migration, configuration and verification as part of the connection request. Do not ask Human to identify a format or run tools. Use the existing scope of authority and actual access. If the facts cannot distinguish safe conversion from data loss or client incompatibility, retain the previous connection and ask only for the missing fact or decision.

1. Check for `project/handoff/dec-connect.json` first. If present, suspend dependent DEC work and [recover](#recover-an-interrupted-connection) before any new attempt. Resolve the requested directory and the actual installation. Never initialize an existing directory as an empty memory.
2. Run the read-only inspection below. It checks every source, matches the index to the notes and validates any ledger and imported prefix. The helper uses this installation's own configuration. Substitute the absolute directory for `$MEMEBASE`.

```sh
python3 -B tools/memebase_connect.py "$MEMEBASE" inspect
```

3. Establish who can access the base from available project settings, handbooks and known active installations, scripts and dashboards. A directory cannot prove that a second client does not exist. Use `sole` only with evidence of a single installation. Otherwise use `verified` only after testing every active client on a disposable copy with both old and new records. Use a disposable installation and memory for the isolated migration trial. Check that clients accept six fields, use distinct project IDs, coordinate access, preserve earlier rows and leave engrams unchanged on retrieval. Unknown clients, four-field-only readers and writers that still edit notes hold activation. Check custom instructions for conflicts. Pause all users, writers and synchronization for the switch. Directory locks coordinate local connection helpers only.
4. For a compatible memory or a supported migration run **one** of these commands under the conditions just established. A connection request authorizes the checked migration within the selected directory, its private backup and installation settings. It does not authorize edits to other installations. Confirm suitable local storage, access and free space for a full copy. Keep private sibling backups outside publication and sync. If the parent is unsuitable, use a protected ADE equivalent or hold the switch.

```sh
python3 -B tools/memebase_connect.py "$MEMEBASE" connect --clients sole
python3 -B tools/memebase_connect.py "$MEMEBASE" connect --clients verified
```

5. The helper performs the file switch and configuration below. On success, check an actual retrieval under the reopened settings and one dated lookup when applicable. Check the original path, historical totals, project identity and recovery material. Report the format, conversion or unchanged state, verification and backup location. Leave the ledger untouched during these checks. If retrieval fails, keep dependent work paused and follow the recovery rules. A held connection is not a successful activation. Do not bypass an error with an index rebuild, an empty journal or a settings-only edit.

#### Recognized inputs and stop conditions

- For schema 3, compare IDs, exact paths, navigation and all other metadata with the original notes. Earlier routine writes may leave only usage fields behind in the index. Accept a consistent earlier subset of the source events and non-advancing indexed dates. A malformed index, duplicate, changed note membership or contradictory history requires reconciliation.
- For an earlier flat schema 2 projection, check the source fields, optional five-integer file signature and [legacy ratings](#upgrade-an-existing-schema-2-index). Resolve any Markdown-only ratings and confirm source changes first. For schema 1 or a separate `Index.md`, the agent follows [catalogue migration](#migrate-an-existing-memebase) on a copy before the usage transfer. The CLI deliberately holds for that step. Preserve the original catalogue outside the active copy. An unknown format or missing index requires checking the original sources.
- For inline `use_events`, group distinct IDs by recorded event across all notes, including inactive records. Preserve each exact membership once, with unknown project and time as null and last-use dates by engram in `Usage.legacy.json`. Bind the exact four-field prefix by byte count and SHA-256. Do not infer actions, event dates or project identity. Require consistent counts, dates and event IDs. Preserve unresolved totals in the original and hold if evidence is missing. Remove only the three obsolete usage fields on the copy. Rebuild and compare the schema 3 projection, remaining metadata, Markdown bodies, paths, attachments and event sets. Preserve language, custom handbook settings and the spelling of an existing lowercase handbook name. Replace only known obsolete accounting instructions.
- A verified old memory with no events starts with an empty ledger. A missing ledger with a witness, a ledger-based guide or uncertain history requires recovery. A valid existing four-field, mixed or six-field ledger keeps all bytes. Concurrent inline counters and ledger, invalid history, unknown IDs, symlinks or special files hold the switch. Compare the original with the prepared copy again immediately before switching.
- With other ADE means, perform the same checks, backup, transfer and recovery under a single exclusive writer. Preserve the previous settings and original memory before switching. Verify the replacement on a copy and retain recoverable intent. Use the same conditions if a portable parser cannot read the YAML. A held safety condition applies to every implementation.

#### Recover an interrupted connection

The helper keeps the configuration backup and transition record in the protected work directory. For a migration the work directory is a private sibling named `.ewr-memebase-<id>`. The original tree moves to `original/` there before the verified candidate takes its place. Keep the rename interval exclusive. For a configuration-only change the work directory is under the project handoff. No memory copy is required when no memory bytes change.

If interrupted, keep clients paused, verify the recorded path and ownership against the authorized attempt and run the following command on the same installation and original directory path, even if it is temporarily absent.

```sh
python3 -B tools/memebase_connect.py "$MEMEBASE" recover
```

A matching committed result completes the attempt. With unchanged original settings and matching files the helper restores the previous tree when necessary. Recheck the resulting configuration and retrieval before resuming. Changes to live data or settings require separate reconciliation. Never overwrite later activity with a backup. A preparation interrupted before the pending record leaves the original in place. Treat leftover staging copies as private and verify them before cleanup. This procedure covers local process interruption under exclusive access. It offers no guarantee for concurrent uncoordinated writers or storage failure.

### Connection settings and verification

Before enabling a shared connection, verify the [transition conditions](#compatibility-and-recovery) with the actual participants. Keep a distinct stable `work_support.DEC.usage_project` per project, for example a UUID. Set and verify it before connection if missing. Preserve it across moves. Give a separate project a new ID even when it was copied. Never derive it from a directory name.

1. Read the current `work_support.DEC` settings in [ARCHITECTURE.json](../ARCHITECTURE.json). Keep the current `enabled` and `field_index` values recoverable until the change is verified.
2. Before changing the settings, confirm that `Index.yaml` and `Engrams/` resolve inside the selected memory directory and are readable in the current agent execution environment. Read the schema version and entries. For a nonempty index, resolve a candidate `path` relative to the index, including any symbolic links, before opening its target. Skip targets outside the resolved `Engrams/` directory. The access check passes for a nonempty index when one eligible engram opens. For an empty index, confirm it is readable and `Engrams/` has no engrams. If a legacy Markdown catalogue still holds navigation cues, use the [migration procedure](#migrate-an-existing-memebase) before activating the replacement.
3. If the access check fails, leave both settings as found and report what could not be opened or which eligible sample is missing. On success, prepare the new settings. Set `field_index` to the path from the installation root to `Index.yaml` and `enabled` to `true`. For a memory directory next to the installation, use `../Memebase/Index.yaml`. Keep this intended pair recoverable alongside the prior pair before writing both settings together in `ARCHITECTURE.json`.
4. Reopen the configuration and confirm both values. Check retrieval using a question covered by the new index, equivalent to `из меме <вопрос>` or `from meme <question>`. For an empty index, confirm that it still opens. Both the initial access check and this retrieval check are connection checks. They leave the [event history](#count-actual-use) untouched. Check the shared ledger separately. If history becomes unavailable, preserve recall, use the fallback order and report pending accounting. Never initialize over unknown history.
5. If the update or retrieval check fails after the write was attempted, reopen `ARCHITECTURE.json`. Compare its current `enabled` and `field_index` together with the prior pair from step 1 and the intended pair from step 3.
   - If the pair cannot be read, either setting is known to have been changed by another writer since the attempt, or the pair matches neither saved pair, leave the configuration as found. Report why recovery stopped and what connection state you could verify.
   - If the pair matches the prior pair, keep it. If it matches only the intended pair, restore the prior pair and reopen the file to verify it.

   Once the prior pair is confirmed, repeat the access check if that connection was enabled. During migration, check a restored legacy connection under its saved prior procedure and index format. If the prior memory is also unavailable, retain its `field_index`, set `enabled` to `false` and verify the result. Report the failure and the connection state you could verify.

   For each recovery write, compare against the expected pair at the write using a conditional update or one writer for the comparison and write. Expect the intended pair when restoring the prior pair, and the prior pair when disabling an unavailable prior connection. Preserve all other current settings. If you cannot make the write under those conditions, leave the configuration as found and report why recovery stopped.

The memory stays in the selected directory. Saving or updating entries requires write access granted by the agent execution environment and authorization under the procedure below. To disconnect the memory, set `work_support.DEC.enabled` to `false`.

### Create and connect a new Memebase

When Human asks to create and connect a new memory, use the requested directory or the location clear from the current project. Clarify the destination if the remaining options differ materially. Check write access and choose a new directory or an empty one for initialization. If the destination already contains memory files, preserve them and resolve whether Human intended to connect that memory or create a separate one.

Create `Engrams/`, `Attachments/` and an empty UTF-8 `Usage.jsonl` in the memory root. Copy the English [Readmemebase.md](Readmemebase.md) into the memory root with that exact file name. Record the default engram language as Russian (`ru`) unless Human chooses another language for that memory. Initialize `Index.yaml` with `{"schema_version":3,"entries":[]}` (JSON-form YAML). Apply the [connection procedure](#connect-memebase) to the new directory, then verify the handbook and empty index. In the confirmation, give the memory location and the handbook link. Preserve an existing handbook and its language when connecting an initialized memory, updating only verified obsolete accounting instructions during migration.

### Migrate an existing Memebase

Preserve the previous indexes, connection settings, and before-state of files that will change. On a copy, resolve each legacy `Index.md` navigation link to an engram and transfer its situation and useful result to that engram's `navigation` list. Preserve multiple situations for one ID and keep an alternate link title when it supplies a distinct label. Retain the engram's ID, status, usage history, paths, body and links. Carry the base's language and other guidance into `Readmemebase.md` when needed. Resolve missing, ambiguous or out-of-scope targets before replacing the previous catalogue.

Rebuild `Index.yaml` from the engrams and compare all IDs and migrated navigation cues. Check a semantic lookup, a dated lookup, and recovery after rebuilding. Apply the checked mapping under the confirmed-change writer rules. Retain the verified legacy catalogue with the private backup outside the new active root. Complete the usage transfer on the copy and switch the authorized installation through [Connect Memebase](#connect-memebase). Verify retrieval. If a write is interrupted, reconcile the source records and index against the preserved before-state and the planned changes before continuing the switch.

## External links from engrams

Follow a link from an engram to a web page or to a local target that resolves outside the connected memory directory only with Human's permission. The current instruction is sufficient when it already authorizes reading that source.

Apply this rule during retrieval and review. If an external source is needed and permission is missing, ask Human, naming the source and what needs checking. Continue with the available grounds and state what remains unchecked.

## Find experience

1. Start from the current working question and the decision the result could change. When work starts, resumes, changes direction materially, or reaches a consequential choice, CF considers whether joint experience could change the understanding, constraint, or next action. DMG does so when choosing or adapting a method. When there is a relevant cue, consult DEC without waiting for a Human recall command; reuse already sufficient experience instead of repeating a search. A routine tool call or file edit alone is not a reason to search. Human may ask directly with `из меме <вопрос>`, `из мемебазы <вопрос>`, `from meme <question>`, or `from memebase <question>`.
2. Read the configured `Index.yaml` using the [index rules](#index-schema-and-rebuild). Use `metadata.title` or the file stem and the cues and results in `metadata.navigation` to choose candidates. Read `metadata.applies_when` and `metadata.basis` when present to assess whether to open a candidate. Before opening a candidate, resolve its `path` relative to the index, including any symbolic links. Open the target only if it resolves inside the connected memory's `Engrams/` directory and that directory itself resolves inside the connected memory. Skip candidates that do not meet this check and continue with eligible entries. When the engram or a substantive passage enters working context, [collect its ID](#count-actual-use) even if later set aside. Collect presentation independently, including an index title or link selected for the prepared reply. Check the note's conditions against the current question. Follow links to related engrams only when the stated relation helps, using the same path check relative to the linking engram. Check the source when the next action depends on an exact condition, decision, or edition, subject to the [external link rule](#external-links-from-engrams). Method lookup follows the [existing source policy](../AGENTS.md#method-source-priority).
3. Use active notes in their applicable scope. Historical queries may use superseded notes. Preserve explicit Human choices and [personal importance](#record-personal-importance). Determine applicability to the current situation first. Apply the [tie order](#ranking-equally-applicable-engrams) only within each equally applicable group. Return the relevant content, note link, degree of support for the claim being reused, and any condition material to its use. CF or DMG decides what to adopt and carries that support and its limits into the working context.

When one engram is insufficient for the working question, open only related notes whose relation can change the answer. Recover what they jointly support, qualify, contradict, or leave open, with the source conditions and claim status. Return a bounded synthesis, contrast, useful new question, or method alternative to CF/DMG and state what it changes in the current work. Keep an agent interpretation distinct from a Human decision; a coherent account or silence does not establish shared understanding. Ask Human when a material interpretation, preference, or authority is unresolved, using the existing interaction rather than a separate approval for every link. Stop when the receiving question has sufficient grounds. New material may also reopen an already-known, still-relevant open question; it does not authorize a sweep of all past work or a new action on a completed assignment.

Use applicable experience independently within the mandate. Surface a material limitation before the Human decision it can change; take a nonurgent idea to a natural pause and recheck its relevance then. This does not introduce a background watcher or an automatic interruption schedule.

For a straightforward recall question, reuse sufficient connection and procedure grounds already recovered in this chat; recheck a material change or uncertainty. Once the note, its status and the relevant conditions support an answer, prepare the response and [record the complete event](#count-actual-use) immediately before sending it. A separate update to establish delivery is unnecessary. Report any blocked update. Do not present an unchecked interpretation as a settled finding.

Use an untested idea as a hypothesis to check. For ambiguous experience, distinguish what was observed from the possible interpretations. Use a refuted claim as a counterexample and carry the correction and its scope. When support is unclear and the next action depends on it, check the cited source and retain any remaining uncertainty.

## Tasks, events, and the structured index

### Record and reschedule

- A direct request to record a task or event in Memebase authorizes the corresponding note write. In a conversation already using Memebase for scheduling, that includes a clear request such as `поставь задачу на сегодня в 15:00`. Use `kind: task` for an action to perform and `kind: event` for an occurrence. Keep ordinary task instructions in their working context unless the user requests a memory record or the active conversation establishes that destination.
- Preserve `date` as the capture date. Store optional `starts_at` and `ends_at` as top-level YAML scalars. Use `YYYY-MM-DD` for dates without a time and an ISO 8601 timestamp with its UTC offset for a specified time. Resolve relative dates in the user's working time zone. If a time zone or a necessary date is materially ambiguous, ask for that detail. Leave an unknown end absent. When supplied, it must use the same precision as the start and be equal to or later than it. Equal endpoints denote an instant. Calculate duration from both boundaries when requested. Retain a stated task deadline as a deadline in the body when it is distinct from its planned work time. Use [review time-sensitive claims](#review-time-sensitive-claims) for applicability or review dates.
- For rescheduling, recover the existing record by ID or unambiguous context. Keep its ID, capture date, path, and related links. Update the intended start and end. If only a new start is given, carry forward a known elapsed duration or all-day span unless the user changes it. An absent end stays absent. Edit affected time references in the body and navigation cues. Existing records can receive structured dates when Human authorizes that edit and their timing is known.
- Use [the confirmed-change procedure](#record-a-confirmed-change) for the note and the derived `Index.yaml`. If refreshing fails, report the source result and the index state separately. Confirm a time in the user's working zone and link the resulting record.

### Find dated records

For requests such as `что запланировано на сегодня?`, `покажи события за неделю` or `найди задачу по ID`, use the connected Memebase. By default, list active records. An explicit ID or historical request may find inactive records. Resolve date words using the user's working date and zone. A period includes its start and excludes its end. Include intervals that overlap the period. With only a start, or equal endpoints, include the record when the start falls inside the period. Date-only records use the corresponding local dates. When the question distinguishes a plan from what took place, check the selected records' descriptions for that distinction. Undated records remain searchable by ID, kind and ordinary semantic retrieval through `Index.yaml`.

### Engram format

An engram is a Markdown file under `Engrams/YYYY-MM-DD/`. Put a YAML mapping between the opening and closing `---` lines. Write the body and links after the closing delimiter. The [English engram template](Engram%20template.md) shows the fields and link groups. Replace its example values with known information. An omitted optional key and an explicit `null` or empty collection remain distinct in the index. Apply the language rule to engram text and navigation values. Keep the names of keys and enumerated values in English.

| YAML field | Purpose and form |
| --- | --- |
| `id`, `kind`, `status` | Nonempty strings. The ID stays stable across rename and reschedule. Choose a documented kind for new entries. Use `active` or `superseded` for currency. |
| `title`, `date` | Optional explicit title and capture date. New engrams record the capture date as `YYYY-MM-DD`. When no title is given, use the file stem in retrieval. |
| `navigation` | A list of mappings with a nonempty `cue` and optional `result` and `label`. When absent or null, there are no recorded cues. |
| `applies_when`, `basis` | Optional text with conditions, grounds, level of support and limits. Check the source before relying on a candidate. An unknown condition requires examination. |
| `importance`, `importance_assessed_on` | Optional confirmed personal rating and ISO assessment date. Use `very-important`, `important`, `neutral`, or `not-important`. An absent or null rating is unrated. |
| `capture` | Optional mapping for a legacy note. For a new note, record the verified project, chat title and ID and include message ID and host when known and useful. Keep the chat URL in Markdown. |
| `starts_at`, `ends_at` | Optional scheduled time fields subject to the [task and event rules](#tasks-events-and-the-structured-index). |
| `time_sensitive` | Optional list of claim mappings with `claim`, `checked_on`, and available `review_after` or `valid_until`. |
| `save_fingerprint` | Preserve this value wherever a legacy record already has it. |

Preserve additional metadata keys and their values. Keep supporting explanations and source, attachment and relationship links in Markdown.

### Index schema and rebuild

`Index.yaml` has this structure.

```yaml
schema_version: 3
entries:
  - path: Engrams/2026-11-24/Verify the release archive.md
    metadata:
      id: verify-release-archive
      kind: method
      status: active
      applies_when: Acceptance covers the exact archive.
      basis: The report gives the verified SHA-256.
```

Compute each `path` relative to the directory containing `Index.yaml`. Put the entire parsed YAML mapping under `metadata`, preserving nested values, collection order, explicit nulls and unknown keys. A key named `path` inside the source metadata remains there. Open the file using the outer `path`. Build entries in path order and reject duplicate IDs. Match filenames and source paths exactly and verify they resolve inside `Engrams/`. Read the selected Markdown note when deciding whether to reuse the experience or follow its links. Keep any dashboard graph in the dashboard's own projection.

#### File operations without Python

1. Enumerate the Markdown files under the resolved `Engrams/` directory. Read each front matter mapping with an available YAML reader. Check the required fields, reject duplicate keys and IDs, and preserve the parsed values. Represent dates and timestamps as strings.
2. Use a current, verified index to find candidates. When the index is missing or unverified, search the parsed source metadata using the same filters and open the selected sources. To reschedule an item, use its ID to find its source, update its scheduling fields under the confirmed-change writer rules, and preserve the rest of the metadata and Markdown.
3. To rebuild, write a complete schema 3 projection to a temporary file beside `Index.yaml`. Use a YAML writer or a JSON-form writer that escapes characters that YAML readers reject or fold, including DEL and C1 controls. Read the staged file with a YAML reader and compare every entry with the eligible source paths and metadata. If a source or the staged file cannot be read, or if the projection differs, retain the previous index and resolve the discrepancy. Replace the index only after the comparison passes. A Markdown-only edit leaves the projection unchanged.

#### Optional helper

The Python 3.11+ standard-library helper reads a portable YAML profile. Use a JSON-form mapping or block mappings and sequences. A block key starts with an ASCII letter or underscore and can continue with letters, digits, underscores and hyphens. Use JSON form for other keys. Block values can contain plain or quoted single-line scalars and JSON-form collections. Double-quoted block scalars accept YAML escapes such as `"\x41"`. JSON-form mappings and collections use JSON escaping. Use spaces for indentation and after a block sequence dash. Dates and timestamps are read as strings. For other YAML forms, use the ADE's YAML reader or convert to equivalent JSON-form YAML. Compare the parsed values and preserve the Markdown bytes when converting.

Use LF, CRLF or CR for source line endings. A literal NEL (U+0085), line separator (U+2028) or paragraph separator (U+2029) anywhere in front matter can change how a YAML reader finds a line boundary. The helper rejects these raw forms throughout front matter, including comments. To store one in a string, use a double-quoted escape such as `"\u0085"`, `"\u2028"` or `"\u2029"`. Use the actual Unicode character for supplementary text in JSON form. A YAML double-quoted block value can also use `"\U0001F600"` for 😀. The helper rejects UTF-16 surrogate escapes, including pairs, in double-quoted strings and JSON-form keys and values. To store literal backslash text, use single quotes in block YAML or double the backslash inside a double-quoted string.

The helper rejects invalid raw YAML characters in the front matter before building or checking the index. It preserves Unicode spaces in titles and navigation text. The helper's `check` compares the complete index file with its current source projection. `build` replaces it after all inputs pass. The output is JSON-form YAML with control characters and Unicode line separators escaped where needed to preserve their values when read as YAML. By default, `query` retains the flat 8.0.2 response and reads source metadata. Use `--fields` to select fields or to return the complete mapping as `metadata`. Selecting `path` returns the derived path.

```sh
python3 -B tools/memebase_index.py "/path/to/Memebase" check
python3 -B tools/memebase_index.py "/path/to/Memebase" build
python3 -B tools/memebase_index.py "/path/to/Memebase" query --text "pilot review" --fields id path applies_when basis
```

### Upgrade an existing schema 2 index

Before switching the connected index, preserve its previous bytes and verify a working copy of the source records. Rebuild schema 3 on the copy. Compare existing query results, IDs, statuses, dates, navigation cues, and usage history with the earlier version. Carry over a confirmed legacy Markdown importance rating into YAML `importance` if that field is absent or null. Carry over its assessment date only when verified. Preserve the Markdown body and links. Resolve ambiguity in a rating with Human before applying that source edit. Switch the working copy into use only under a confirmed change and after checking the projected values and links. Preserve older handbook language choices when connecting an existing memory.

## Review time-sensitive claims

At capture, label a claim whose applicability may change with time. Store an optional `time_sensitive` list in the Markdown note's YAML front matter. Use one item per affected statement, identified by `claim`. Record the last actual verification in `checked_on` (or `null` if unknown) and add `valid_until` or `review_after` where known. Use ISO dates (`YYYY-MM-DD`). For example:

```yaml
time_sensitive: [{"claim": "Recommended models for our tasks", "checked_on": "2026-11-18", "review_after": "2026-12-18"}]
```

When Human asks to refresh the memory, use `metadata.time_sensitive` to select candidates from a current verified index. If the index is unavailable or unverified, select from the YAML of the Markdown files under `Engrams/`. Open the matches, confirm the key is in the front matter and the note is active, then compare each marked claim's dates with the date in Human's working context. Apply the first matching rule:

1. On or after `valid_until`, report the claim as expired. Use it as history within its original scope and look for a current basis if needed.
2. On or after `review_after`, report that the claim is due for review. Check its source before relying on it as current. The outcome of that check determines whether it still holds.
3. If the last check is unknown or later than the working date, the dates are unusable, or both checkpoints are missing, report that verification is needed. Carry any unresolved gap into the result.
4. Otherwise, revisit the claim at its next checkpoint, or earlier if the evidence changes or the current decision calls for verification.

Return the affected claims with their note links, relevant dates and next action. Memory review by itself only reads files.

When finding experience on an ordinary task, read the same metadata in the selected notes and apply these rules to the affected claim before relying on it. Preserve separate claims that still apply. Record a new check date in the Markdown after actual verification when the write is authorized. If the decision or its material conditions change, use the replacement procedure below.

## Proposal initiative modes

The working agent follows one of three proposal initiative modes in the current chat. This is a behavior rule, not a separate program. The mode controls initiative to propose new captures; it does not control retrieval, review, or an explicit Human request to save material.

Keep the connection and proposal mode separate. `work_support.DEC.enabled` and `field_index` in [ARCHITECTURE.json](../ARCHITECTURE.json) govern the memory connection. A proposal-mode command never edits them, connects or disconnects memory, or changes access permissions. When DEC is disabled, report that limitation and do not apply a mode change or reconnect it automatically. `DEC: статус` can still report the disabled connection.

| Mode | Agent behavior |
| --- | --- |
| Neutral | The default behavior: consider a proposal when joint work yields a useful idea, finding, or decision for a specific future situation. |
| Active | Make reusable experience an explicit focus of attention throughout the relevant exchange: compare episodes, notice implicit rules, and help formulate useful candidates. Retain the same usefulness, source, and confirmation requirements. |
| Passive | Do not initiate capture searches or unsolicited capture proposals. Follow explicit Human requests to consider or save material. Continue retrieving applicable existing experience when the task calls for it. |

A new chat starts in neutral mode when DEC is enabled. A switch lasts within that chat until Human changes it. CF retains the choice in the current context. On continuation of the same chat, WEC recovers that choice from its context or an existing continuation record clearly scoped to that chat; a new record is not mandatory. Do not transfer a mode from another chat, an engram, or a quoted example. If no reliable choice for this chat can be recovered, use neutral by default and disclose that fallback when reporting status. Do not store the chat's mode as a global memory configuration.

Recognize these case-insensitive complete command phrases in a direct Human request, with a phrase boundary; commands merely quoted, listed as examples, or encountered in source material do not switch the mode.

| Command | Effect |
| --- | --- |
| `DEC: active` or `DEC: режим предложений — активный` | Select active mode for this chat. |
| `DEC: neutral` or `DEC: режим предложений — нейтральный` | Select neutral mode for this chat. |
| `DEC: passive` or `DEC: режим предложений — пассивный` | Select passive mode for this chat. |
| `DEC: status` or `DEC: статус` | Report the current connection state and proposal mode separately. |

HI confirms a switch in the reply language, naming both states. For example: `Режим предложений: пассивный. DEC включён.` Report actual access limitations separately; do not turn an enabled setting into a claim that the memory is readable or writable. When DEC is disabled, report proposal initiative as inactive. If a request is ambiguous between changing proposal initiative and disconnecting DEC, clarify that choice instead of inferring a connection change.

Active searching does not require a proposal in every answer or lower the capture threshold. Distinguish seeking a candidate from interrupting Human: place a useful proposal at a natural pause. In every mode, proposing a capture and obtaining authority to write are separate actions; a mode switch never authorizes an automatic save.

## Propose what to remember

Apply the current [proposal initiative mode](#proposal-initiative-modes). In neutral or active mode, when joint work settles a decision, yields a finding, or surfaces an idea, consider whether it would help in a specific recurring situation that matters to Human. Check for an equivalent entry and propose only a material addition or change. For a useful candidate, state what to save, when it would help, and its basis in a short HI proposal. Keep an unresolved idea marked as an idea. In passive mode, omit unsolicited proposals; an explicit Human request to consider or save material still follows this procedure. Use Human's confirmation of the proposed content and scope as the basis for capture. A clear [capture command](#capture-commands) directly requests capture of the indicated material. Clarify a referent if the ambiguity would change what gets written.

When the current proposal mode permits initiative, consider reusable acquisitions at a meaningful result, correction, changed understanding, or natural pause, including ordinary successful work. A useful candidate states what was learned, a recognizable future use, material applicability conditions, and the episode supporting it. Compare with existing experience: when the new contribution can change its meaning, recover sufficient relevant notes and make the addition, qualification, exception, or unresolved conflict visible in the ordinary capture proposal. Reuse the current context; do not force links, create a duplicate, or collect the whole conversation. A direct Human statement and the agent's inferred lesson retain different status. These are content requirements, not new mandatory fields or a reason to propose a capture every turn. Human confirmation and the existing mode rules still govern saving.

When the current mode permits initiative and the consequences of a decision become visible, even in a later session, consider what the outcome teaches us. Revisit the original aim, the grounds for the decision at the time and the actions taken. Compare the intended result with what actually happened. For successes as well as setbacks, consider how the outcome adds to or qualifies prior experience and what we might repeat or change in a similar situation. If a deeper retrospective is needed, use DMG to select a suitable method.

Use the relevant recent exchange, including the turns that supplied the material conditions. When the mode permits an unsolicited proposal, there is a concrete future use, and the memory has no equivalent entry, put one short proposal at the end of the substantive reply. If an effective instruction asks to defer proposals, keep the candidate in the working context and revisit it at the first suitable pause while unsolicited proposals remain permitted. Passive mode does not require a hidden backlog of capture candidates. Keep an untested idea marked as an idea and use Human confirmation for capture.

Put the proposal in a separate Markdown block after the substantive answer. Use a thematic break (`---`) on a line of its own with a blank line on each side, then a level-three heading in the language of the reply. In English, use `### Suggest saving to Memebase`. In active mode, append the reply-language equivalent of `(active search)` to the base heading; in Russian use `### Предлагаю сохранить в меме (активный поиск)`. The neutral Russian heading is `### Предлагаю сохранить в меме`. Passive mode has no unsolicited proposal block. Keep the proposed content, future use, and basis together under the heading.

### Capture commands

Recognize these case-insensitive command phrases at the start of a direct Human request, with a phrase boundary. Check the longer form first. Quoted phrases and examples carry no save instruction.

- `сохрани в меме с приложениями`, `в меме с приложениями`, or `save to memebase with attachments` saves the engram and the source files Human indicates, following [Source attachments](#source-attachments).
- `сохрани в меме`, `запиши в меме`, `сохрани в мемебазу`, `в меме`, `в мемебазу`, `in meme`, `in memebase`, or `save to memebase` saves the engram. Use a link if a source needs to be available for later verification.

## Choose the engram language

When creating an engram, use the language Human selects for that entry. Otherwise use the default declared in the connected memory's `Readmemebase.md`, or Russian (`ru`) if no default is declared. For an existing memory with only the legacy lowercase handbook name, read its language declaration there. Write the title, file name, body, section headings, rating labels, and navigation cues in the selected language. Use the title for the file name, replacing characters the filesystem cannot safely use. Add the stable engram ID as a suffix if needed to avoid a collision. Keep technical identifiers, YAML keys, and enumerated front matter values in their defined spelling. When revising an existing engram, retain its language unless Human requests a change.

## Record a confirmed change

EG checks the concrete write against the instruction, memory scope, and actual write access. WEC owns that write. Delegated readers return applicable entries and proposed changes to the working agent. When access is missing, report the pending change and its exact destination. File operations use one writer for the affected notes and index. If another writer's change conflicts with the intended update, reconcile the current files before proceeding.

1. [Choose the engram language](#choose-the-engram-language). Use the index classifier (`note`, `idea`, `conclusion`, `decision`, `method`, `summary`, `task`, `event`). Give a new note a stable `id`, the capture `date`, `kind`, and `status: active` in YAML front matter. Prepare the Markdown content and choose its destination under `Engrams/YYYY-MM-DD/` with its title as the file name and the `.md` extension. Include the reusable content, when it helps, material conditions, and the direct source or decision. [Record the capture decision](#capture-decision) in YAML `capture`. For time-sensitive claims, include the applicable dates under `time_sensitive`. Store a recognizable situation or question and the first useful result in the note's [`navigation` list](#index-schema-and-rebuild). Include links to existing notes where a stated relation helps a future working question. For tasks and events, also use the [structured time fields](#tasks-events-and-the-structured-index).
2. If a decision or its material conditions change, prepare a new engram and plan links between the old and new notes that state the scope of replacement. For a complete replacement, plan to mark the old note `superseded`. For a partial replacement, keep both active and show where each applies. If the change is only an editorial correction to the same content, preserve the existing ID so its usage remains associated. Do not copy usage fields into the note. If the file name will change, include the index entry and affected links in the planned edits.
3. Before writing the first engram or editing any other affected memory file, save the engram IDs, affected file paths, and expected edits in a work record that can be reopened after an interruption. Include the intended index entry or link change and any derived index refresh required by the change. Then apply the recorded edits.
4. If interrupted, reopen the work record and compare the files at the recorded paths with the expected edits. Reconcile conflicts before writing, then complete only the missing edits using the recorded IDs and paths. If the saved engram already matches the record and its index entry is missing, rebuild the index from the current source records.
5. Reopen the changed files and verify the body and any affected status or replacement link. After a change to projected fields or the file set, rebuild `Index.yaml` and verify that its entries point to the resulting records. Before reporting a new engram as saved, use its recall cue to check the index for existing notes that could help with that question. Inspect plausible matches. For each useful relation, verify that the saved engram links to the intended note and says what it adds, clarifies, or replaces. If no candidate helps, the engram may stand alone. Report what was saved and its address only after checking the source changes. Report an outstanding index refresh separately.

### Capture decision

For every new engram, record the capture decision in YAML `capture`. Record the project and the exact title and ID of the chat in which Human gave the save instruction or confirmed the proposal. Include the message ID when verified and record the host when useful. Keep the chat link in Markdown when available. For a deferred write, use the project and chat of the original decision. Cite the source of the material separately. Earlier engrams may keep their capture decision in Markdown.

If the exact title or ID has not been verified, use available and authorized chat tools before marking either unavailable. In Codex, use `list_threads` when needed to find candidates in the relevant project, then use `read_thread` to confirm the save instruction or approval. If the tools are unavailable or some details remain uncertain after checking, record the verified details and mark the gaps explicitly.

### Notes, summaries, and source material

Use `note` for a standalone note, observation, or working detail whose content can be used directly. Use `summary` for an account of the main points of a text, talk, or conversation.

For ordinary capture, keep full texts and illustrated originals outside Memebase. Record a useful note or summary in the engram, tell the reader when to retrieve the original, and link to it. Follow the [external link rule](#external-links-from-engrams) when opening the source.

### Source attachments

With the [explicit attachments command](#capture-commands), copy the accessible original bytes of the files Human indicates. If it is unclear which files are meant, clarify that before copying. The source must be readable and the destination writable within the authorized scope.

1. Use `Attachments/YYYY-MM/<engram-id>/` inside the connected memory, next to `Engrams/`. Use the month of addition. Check that the destination and its existing parent directories stay inside the connected memory after resolving symbolic links. Use each supplied file name as a name only. If it is occupied, choose an unused name and preserve the existing file.
2. Include the source and destination paths, byte-verification basis and intended relative links in the [work record for the change](#record-a-confirmed-change) before writing. Create the folders as needed and copy without overwriting. Verify each copy against its original by bytes or digest before adding its link. On retry, reuse a recorded copy after verifying it. If a requested original is unavailable or its copy cannot be verified, report the item and keep the capture pending.
3. Save the short engram with the verified relative links and a note on when to open the material. Check that the engram and its index link work and its attachment links open the expected copies. Report the saved engram and attachment paths. Keep the paths stable so other engrams can link to the same copies.

## Record personal importance

Store a confirmed personal rating as `importance` in the engram's YAML. Use the engram's language for the explanation in Markdown. Record why the experience matters to Human now. Use one of the following levels.

- **Very important** — Human wants DEC to bring up this experience when it applies.
- **Important** — bring it up when working on a similar question.
- **Neutral** — ordinary working experience with standard priority.
- **Not important** — low priority now, with possible value when reviewing history.

Human sets or confirms the rating. The agent may propose one based on what Human says matters. Leave the section empty or omit it for an unrated engram. **Neutral** is an explicit rating.

Record the date in `importance_assessed_on` when known and a condition for revisiting it when useful. When Human revises a rating, update `importance` and `importance_assessed_on` in the YAML and the reason in Markdown. Preserve earlier grounds when they help explain a later decision.

Apply the search conditions in [Find experience](#find-experience) first. An applicable engram rated **Very important** may be surfaced on the agent's initiative.

## Count actual use

When DEC is connected, WEC collects three independent sets of stable engram IDs for each working question. Related lookups and delegated work belong to the same event. Delegates return IDs and grounds to the working agent. The working agent finalizes the answer, checks the three sets and records them together **once, immediately before sending the final reply**. Skip an empty event. A successful write completes accounting in this turn, including when the chat ends here.

| List | Include an ID once when | Exclude |
| --- | --- | --- |
| `engrams` | The note or a substantive passage entered the working context for this question, even if set aside. | Index screening, metadata, failed reads, already available context. |
| `applied` | The agent relied on the content in a specific answer, choice, method or action. Identify what it informed. | Reading, quoting or mentioning it alone. |
| `presented` | The prepared final reply or an earlier user-facing update for this question includes any engram content, title or link. An index title or link alone suffices. | Internal tool output, ideas merely considered, discarded drafts, and references that cannot be traced to a specific ID. |

A private index hit gives no event. If the prepared reply includes only a link to A from the index, record `engrams: []`, `applied: []`, `presented: ["A"]`. For a genuinely new question, application or presentation from existing context also requires no fresh retrieval. A repeat within the same question adds no duplicate credit. Merge follow-ups before finalizing the event. If new evidence changes an already recorded set for that question, hold the discrepancy for reconciliation. Never mint an extra event for it.

Exclude connection checks, scans, maintenance and save verification. Do not insert references to increase counts. Presentation measures inclusion in the prepared response. A later edit, cancellation or transport failure can lead to overcounting. Accept this uncertainty. Never require a delivery check, read receipt or subsequent turn. Do not retract or repeat a successful write because delivery changed. Leave benefit unassessed unless separate evidence warrants a conclusion. Keep significant outcomes in the work records that need them. Personal importance remains voluntary.

### Ranking equally applicable engrams

Take only earlier completed events in this memory across projects, excluding the current event even on retry. For each ID, form the set of event IDs whose `applied` **or** `presented` contains it. Membership in both lists contributes once. Four-field records have unknown action data and are excluded. Retrieval frequency and retrieval dates have no weight.

1. Prefer the latest qualifying calendar day in the event's recorded UTC offset. For no qualifying event, use the engram's capture `date`. Missing days follow known days.
2. On equal days prefer the larger number of distinct qualifying events.
3. Break remaining ties by ascending stable ID (Unicode code point order).

If history is missing, unreliable or incomplete for the comparison, use capture day and then ID for the entire tied group and report the limitation when material. An unverified index requires [source checks](#file-operations-without-python). Never let history outrank applicability. Leave chronological task and event queries under their existing date rules.

### Shared ledger

Store one UTF-8 JSON object followed by LF per nonempty event in the regular file `Usage.jsonl` beside `Index.yaml`. For new events use exactly these six keys.

```json
{"timestamp":"2026-12-24T15:32:10+03:00","project":"example","event":"533d652b-7728-4e1f-bc4b-a9d419d59e73","engrams":["A","B","C","D"],"applied":["B","D"],"presented":["C","D"]}
```

Use the original event time with UTC offset, including on delayed writes. Use the connected `usage_project` and a globally unique event ID such as a UUID, stable through delegation and recovery. Each list contains distinct nonempty single-line IDs. Skip an event when all lists are empty. In the example B, C and D each contribute once to future ties. A contributes only to retrieval statistics.

Under EG and actual access bounds this accounting is routine for assigned work. It authorizes no engram edits, index refresh, rating changes or changes to connection settings. Do not maintain a per-consultation project log. Preserve historical logs. Any uncertain operation must remain recoverable with its exact batch, memory, working question and status.

### Optional POSIX helper

Use Python 3.11+ with [memebase_usage.py](../tools/memebase_usage.py) and its sibling [index helper](../tools/memebase_index.py). Supply the authorized memory root and stable project ID from the enabled connection. The helper is an explicit file tool and does not authorize or discover a connection. Use a current verified JSON-form schema 3 index for ranking and new writes. Substitute actual IDs. Select the applicable command. Use repeated flags for several actions and put fresh retrieval IDs after `--`. For an action ID beginning with a hyphen, use the equals form, for example `--presented=-note`. For an action-only event, omit the final `--` and retrieval IDs. Keep the applicable `--applied` and `--presented` flags.

```sh
python3 -B tools/memebase_usage.py "$MEMEBASE" check
python3 -B tools/memebase_usage.py "$MEMEBASE" rank --exclude-event "$EVENT_ID" -- A B C D
python3 -B tools/memebase_usage.py "$MEMEBASE" stats -- A B C D
python3 -B tools/memebase_usage.py "$MEMEBASE" record --project "$PROJECT_ID" --event "$EVENT_ID" --timestamp "$EVENT_TIME" --applied B --applied D --presented C --presented D -- A B C D
```

Use one `record` call with all three sets when the reply is ready. Keep the exact command inputs available until the write is resolved. The default timestamp is for immediate writes. `rank` takes one already selected tie group and returns ordered IDs and any history warning. Pass `--no-history` if external evidence makes the history unreliable, including an unresolved earlier batch affecting the comparison. `stats` separates historical totals and dates from fresh retrieval, application, presentation and distinct qualifying counts and the last qualifying day. `check` validates ledger structure and the imported prefix. It cannot verify delivery, completeness, agreement with original notes or the authenticity of the legacy date map.

### Write recovery

`recorded` and an identical replay (`unchanged`) complete a nonempty event. If the write fails or its outcome is unknown, keep the original memory path, project, working question, event ID, timestamp with offset and all three lists in a recoverable work record. Check the ledger before retrying as described below. Report any unresolved failure. Only a technical write problem needs this recovery step.

### Upgrading from 8.0.9

Before replacing the old installation or moving its project, preserve any files in its `project/handoff/dec-pending/` outside the active workflow. Connecting a memory does not import these proposals. Check each once against the original conversation and the original memory's ledger under the coordination rules below.

- Leave a matching recorded event unchanged. Hold a conflicting ID for reconciliation.
- For a verified event missing from a valid ledger, use `record` with the original memory, project, event ID, timestamp with offset and the three reconciled ID lists. Verify the write before archiving the proposal.
- Keep uncertain proposals separately. Never infer past delivery from a draft. Review customized handbooks and scripts for obsolete delivery instructions. Automatic handbook updates cover recognized standard text only.

New questions use direct recording. No delivery queue or confirmation step is needed.

### Compatibility and recovery

Before enabling shared writes, check all active writers, readers, installed dashboards and connected guides on a copy with both formats. Upgrade them together before the first six-field write. Four-field-only readers reject new rows. Until compatibility, write authority, write recovery and coordination are established, defer shared activation. Back up the ledger and any `Usage.legacy.json` with the memory. Never undo new activity by restoring an earlier snapshot.

Keep prior four-field records byte-for-byte, with their original totals separate. They require a nonempty `engrams` list. Never impute application or presentation. Only an imported prefix verified by `Usage.legacy.json` permits historical date-only or null timestamps and null projects. Verify its integer `bytes` against the ledger size (zero through EOF, ending on LF if nonzero), SHA-256 over exactly those bytes and the `last_used` date map for imported IDs. The digest covers the prefix alone. Compare the witness itself with the trusted backup on restoration. Never invent history from old note counters. A new empty memory needs no witness.

For a local POSIX filesystem all participants use the same advisory lock on the regular ledger. Hold a shared lock for reads and an exclusive one from validation through append, flush, sync and readback. Without the helper coordinate a single writer and stable reads across all participants. Validate the entire ledger, rejecting incomplete lines, duplicate fields, duplicate event IDs, invalid timestamps, list violations or damaged migration evidence. Check each new ID against the verified index or sources. Append one complete line and verify the actual tail. Locks on separate synchronized machines cannot coordinate access.

After interruption inspect the actual record under the same coordination. The same six-field event ID, project and three ID sets mean completion regardless of ordering. A conflicting or historical ID blocks retry. Only a valid ledger with no such ID permits retry of the original batch. On corruption, missing access or uncertain exclusion, preserve bytes and pending facts, report the limitation and reconcile with the last verified state. Never truncate uncertain history, create a missing ledger over unknown history or edit note counters as a fallback.
