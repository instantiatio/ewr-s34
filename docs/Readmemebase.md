# Memebase Quick Guide

**Memebase** stands for **MEM**ory **E**ngram **Base**. **S3S4Memory** is a historical name. Here, *meme* refers to a **MEM**ory **E**ngram.

**Memebase and DEC provide external memory for EWR S34.** Memebase stores selected experience from work. DEC (Dynamic Engram Control) retrieves applicable experience, connects related records, and proposes what could be worth keeping. The agent saves new material when you ask it to or confirm a proposal.

**An engram** records a useful finding or way of working, its conditions of applicability, and its source. A cue about when to recall it helps DEC find it in a relevant situation.

The earlier Associative Field architecture is part of the research history. Its observations apply to the versions and conditions tested.

**Default engram language.** Russian (`ru`).

**File names.** The file name follows the engram's title in its own language. Its `id` is stable across title changes.

## Getting started

| Action | Short forms | Full request |
| --- | --- | --- |
| Create or connect a Memebase | `Connect Memebase` | `Create and connect a new Memebase in the folder I specified.` |
| Save experience | `save to Memebase`, `in meme`, `in memebase` | `Save to Memebase this finding and the conditions under which it applies.` |
| Save experience with source files | `save to Memebase with attachments` | `Save to Memebase with attachments. Include this finding and the Markdown file I attached.` |
| Recall experience | `from meme`, `from memebase` | `From Memebase, find what we learned about checking a hypothesis before development and tell me when it applies.` |
| Record or move a task | `Schedule in Memebase`, `Move the task in Memebase` | `Schedule a task in Memebase to think about the article tomorrow at 15:00 Moscow time.` Or `Move the article task to 16:00 Moscow time.` |
| Find scheduled records | `Show tomorrow’s Memebase tasks` | `Show the tasks and events in Memebase for tomorrow in Moscow time.` |

The task workflows introduced in version 8.0.1 are experimental.

## Connecting an older memory

Give the agent the directory and ask to connect it. The agent checks the format and the installations that share it. A supported migration preserves the original and verifies a converted copy before switching. Keep the backup private. Incomplete history or incompatible clients require resolution before switching.

## What Memebase stores

- `Engrams/` holds Markdown engrams with YAML metadata.
- `Usage.jsonl` holds shared event history. Keep it with the memory in all transfers and backups. If present, keep the immutable `Usage.legacy.json` alongside it. It verifies the imported prefix and preserves last-use dates that cannot be attributed to individual events.
- `Attachments/` holds copies of source files attached by explicit request.
- `Index.yaml` connects DEC to the base and contains paths and cues for finding engrams by situation, ID, kind, or date range. Each entry copies the complete YAML metadata and adds the path to the original Markdown file.

## How to use an engram

Engrams live in folders named for their capture dates in `YYYY-MM-DD` format.

Start with the current question and refine it as the decision changes. Open an engram if its finding could affect the next step. Check whether its conditions match the current situation. Open its source when the next step depends on precise wording, an edition, or a material condition. Links to websites or files outside Memebase require your permission. A request that already includes reading the source provides that permission.

The **Related engrams** section explains when another record may help with the current question. The DEC procedure for the connected EWR S34 installation governs searches and writes. Its address is in `work_support.DEC.procedure` in `ARCHITECTURE.json`.

For one working question the agent records one nonempty event in `Usage.jsonl` immediately before sending the prepared answer. It counts retrieval, application and presentation separately. An engram is presented when the prepared answer includes its content, title or link, even from the index alone. Earlier user-facing updates count too. Internal matches and discarded drafts do not count as presentations. A late edit or delivery failure may leave a recorded presentation that never reached you. No receipt or follow-up is required. Accounting leaves notes and the index unchanged.

When notes apply equally, DEC prefers the most recent prior application or presentation across projects, using the capture day when neither has been recorded. Break ties by more qualifying events, then by ID. Applying and presenting the same engram in one event counts once. Retrieval alone and historical four-field events do not affect this order. A presentation does not establish that you opened or used the engram.

Before the first six-field write, check the connected DEC instructions, all writers and any dashboard on a copy. Older readers may reject the new records. Follow DEC for locking, retries, recovery and date fallback.

## Importance

An engram can have a personal rating in YAML and a Markdown section explaining why it matters to you now.

- **Very important** — DEC may raise it when it applies.
- **Important** — recall it when a similar question comes up.
- **Neutral** — ordinary working experience with standard priority.
- **Not important** — low priority now, with possible value when reviewing history.

You set or confirm the rating. The agent may propose one based on what you say matters. Omit the section or leave it empty for an unrated engram. **Neutral** is an explicit rating. Add an assessment date and a condition for revisiting it when useful. Keep earlier grounds if they help explain a later decision. Check applicability first when recalling experience.

The agent records a confirmed rating in YAML as `importance: very-important`, `important`, `neutral`, or `not-important` for indexing. The rating and its reason in the section use the language of the engram.

## DEC commands and proposal modes

Proposal mode controls when DEC looks for new experience to suggest saving in this chat. The connected memory and retrieval remain available according to the installation's DEC settings.

| Mode | When DEC proposes a capture |
| --- | --- |
| Neutral | The default in a new chat with DEC enabled. `Suggest saving to Memebase` |
| Active | DEC explicitly looks for useful experience while applying the same capture criteria. `Suggest saving to Memebase (active search)` |
| Passive | DEC processes explicit requests to consider or save material. |

| Action | Command |
| --- | --- |
| Select active proposal mode | `DEC: active` |
| Select neutral proposal mode | `DEC: neutral` |
| Select passive proposal mode | `DEC: passive` |
| Check connection and proposal mode | `DEC: status` |

The agent recognizes complete command phrases, case-insensitively, in your direct request. You can also describe what you want in your preferred language. Quoted commands and examples are instructional text. A mode change lasts for the current chat. The agent confirms the mode and connection separately. If DEC is disabled, it reports that state. You can request retrieval or approve a capture directly in any mode when DEC is connected.

## Capture decision

Each new engram records the project and the exact chat title and ID in YAML `capture`. Include the message ID when verified and keep the chat link in Markdown when available. A deferred save points to the original decision. The source of the experience is recorded separately.

In Codex, the agent can use `list_threads` to find the chat and `read_thread` to verify the request or confirmation. If it can verify only part of the record, it preserves the confirmed details and identifies the missing ones.

## Engram types

| `kind` | Content | How to use it |
| --- | --- | --- |
| `note` | A note, observation, or working detail | Use it when the same situation comes up |
| `idea` | An idea, hypothesis, or open question | Continue the discussion or test it |
| `conclusion` | A finding from discussion, analysis, or verification | Check its grounds and conditions before relying on it |
| `decision` | An agreed decision | Follow it within its scope |
| `method` | A way of doing work | Reuse or adapt it to a new task |
| `summary` | An overview of a text, talk, or conversation | Orient yourself and locate the relevant source passage |
| `task` | An action to take | Find the task and its scheduled time |
| `event` | An occurrence or interval | Find when it is scheduled or when it occurred |

Ordinary capture preserves the engram and links to source material when needed. An explicit attachments request copies the selected files to `Attachments/YYYY-MM/<id>/` when attachments are supported. The link-access rules in this guide also apply to attached files.

The `status` field indicates currency. `active` means the record is available for work within its scope. `superseded` retains a replaced record for historical use. For a partial replacement, the relation identifies the affected scope. Read the engram for its grounds and level of support.
