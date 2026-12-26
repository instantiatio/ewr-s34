# EWR S34 8.1.0 Eternal Alpha status

[PACKAGE.json](PACKAGE.json) records the exact source edition and repository for EWR S34. [README](README.md) describes use and memory connection.

## 8.1.0 Direct accounting

Local POSIX checks used temporary memories to exercise retrieval alone, a link without opening a note, overlapping application and presentation, retries, conflicting IDs, failed writes and concurrent callers. The 8.0.9 and 8.1.0 readers agreed on a mixed ledger. The connection check preserved existing records, upgraded the standard accounting paragraph and left unrelated text intact.

These checks cover the helpers and the accounting procedure. They do not establish that every agent follows the instructions or that a prepared message arrived. Old project proposals require a one-time review. Locally edited handbook paragraphs may need manual alignment.

## 8.0.9 — Memebase connection and usage

Local checks used Python 3.11+ standard-library helpers on a POSIX host. A pre-ledger archive copy contained 205 engrams, 200 events and 484 event–engram pairs. Conversion preserved the pairs, recorded last-use dates, remaining metadata and Markdown bodies. Reconnection did not repeat the import. Isolated cases exercised older index counters, a flat schema 2 projection, current and mixed ledgers, overlap, missing and corrupt data, incompatible or unknown client declarations, interrupted switching and recovery with a later write.

The helper cannot discover all external clients or reconstruct missing event IDs. The agent must establish compatibility and exclusive maintenance. Custom catalogues and ambiguous ratings need separate review. Test results do not establish remote filesystem coordination, power-loss durability, performance at other scales or publication. Earlier sections refer to their respective editions.

## 8.0.8 — Continuation across chats

The local acceptance scope covers recovering a missing deliverable, changes to conditions, a multi-step assignment and checking an uncertain effect in a simulator. Compare what a new reader can actually complete with what the earlier assignment required. The explicit S3 rule is carried forward from the working instance. See [release notes](RELEASE_NOTES.md).

In three first-output trials, fresh readers produced the missing draft or host note in their replies. Two trials repeated the same print task. Updated conditions were present before the first revision in all three cases. One reader used a changed delivery constraint to correct a supplier choice before either outdated document had been revised. In a separate six-output case, a reader identified the outstanding work and calculated the fourth item from a snapshot after the third. After a simulated lost response another reader confirmed the one booking by its original identifier. No real service was involved.

These were local, memory-disconnected copies with separate writers and readers from one model family. Readers were asked to work in their replies without changing files. The checks concern the instruction text tested, not a separate effect of ConOps. The release notes, this scope and the inventory were finalized after those trials. The observed reduction in support file changes relative to the more prescriptive alternative does not establish lower overall cost.

Any essential facts lost before they were recorded may be unrecoverable. Recovery requires access to the relevant project materials. These checks do not establish universal reliability, cost savings, production readiness or publication.

## 8.0.7 — Reviewing outcomes in DEC

We reviewed the instruction against two constructed cases. In S3, two reports showed different participation trends. The comparison depended on knowing who counted in each rate. In S4, a delivery receipt alone left open whether the recipient could use the result. The review also covered a later outcome, passive mode and an explicit request to save a lesson.

This was an author walkthrough. How often an agent notices an outcome unaided and whether the lesson improves a later decision remain unmeasured. The MethodPack, FPF edition and memory format are unchanged.

## 8.0.6 — FPF edition and verification scope

The installed FPF documents are pinned in [SOURCE.json](external-sources/fpf/SOURCE.json). The structural index and current source routes were checked against this edition. The MethodPack retains its 37 baseline descriptions. See [FPF compatibility](docs/FPF_COMPATIBILITY.md) for the scope of comparison.

## 8.0.5 — Verify useful links before confirming a save

A fresh chat saved two notes on an isolated copy of a 72-note Memebase using the revised capture instruction. The layout note linked to a relevant example and explained its use. The printer setting had no link to another engram. Both files and the example link were reopened, and the index matched all 74 notes. This observation covers these two saves on the 8.0.4 development instance with the instruction shipped here. The frequency of missed or unnecessary links in routine use remains unmeasured.

## 8.0.4 — YAML metadata in the Memebase index

| Check | Scope |
| --- | --- |
| Baseline | Based on the exact published 8.0.2 archive recorded in PACKAGE.json. |
| Metadata and compatibility | Compared all 62 engrams from a working-memory copy with an independent YAML reader. Preserved two confirmed legacy ratings and matched the baseline output bytes for history, kind, ID, navigation text and date queries. |
| YAML boundaries | Compared compact nested sequences, nonbreaking spaces and double-quoted YAML escapes with an independent reader. Invalid raw characters and an invalid leading comma stopped builds and preserved the previous index. |
| Source portability | Raw NEL, line separator and paragraph separator in front matter, and surrogate escapes in double-quoted YAML and JSON-form strings, are outside the helper profile. The file-based procedure uses the selected YAML reader. |
| Index readability | Read the generated index with independent JSON and YAML readers. Checked that escaped control characters and Unicode line separators preserved their exact values, and that Cyrillic and supplementary-plane text remained readable. |
| File operations without Python | With Python unavailable on the execution path, initialized a new memory, captured and retrieved engrams in three language scenarios, rescheduled a task, recovered a stale and a missing index, and rebuilt a 62-note copy. |
| Activation | The clean package starts with DEC disconnected and empty project directories. A connected memory can be upgraded after checking its copy. |

## 8.0.2 — one Memebase index

| Check | Scope |
| --- | --- |
| Navigation migration | Verified 54 preserved IDs and all 53 cues from the prior catalogue. One additional cue came from an existing engram's own recall guidance. The moved metadata preserved the original note bodies and usage fields byte for byte. |
| Retrieval and rebuilding | On a copy with only `Index.yaml`, checked navigation text, dated queries, stable-ID rescheduling, an exact index rebuild from the engrams, malformed navigation rejection and an out-of-scope link. |
| Index-only change | An independent audit found that editing the generated time could change a query result with the source engram intact. The corrected helper returned the unchanged source time after index-only edits within and across calendar days. `check` detected both discrepancies and `build` restored the index. |
| Empty memory | Verified an empty schema 2 index and the supplied English handbook in an isolated new directory. |
| Activation | Verified the connected working instance with its YAML index. The previous catalogue and before-state are archived locally. The clean release candidate starts with DEC disconnected. |

## 8.0.1 — Memebase structured lookup

| Check | Scope |
| --- | --- |
| Task capture and reschedule | An isolated copy recovered the existing note by ID, projected the 15:00 Moscow start into the structured index, and located the same ID and path after moving the start to 16:00. The original time and the other notes were preserved in the connected working memory. |
| Index correctness and recovery | CLI checks covered an out-of-date and a corrupt index, duplicate IDs and invalid time ranges, date-only entries, equivalent times with different offsets, and an engram symlink outside Memebase. The helper reinstated a current index from the source records. |
| Connected working instance | The shared index checked against 54 live engrams at activation. The existing article task was found at 15:00 by ID, kind and date after adding its metadata. |
| Direct file operations | An isolated three-record fixture exercised creation, retrieval, rescheduling and index rebuild without Python. |
| Scope of verification | Task workflows are experimental. The checks cover the cases above. They provide a basis for trials in everyday use. |

## Refreshed 8.0.0 distribution — 22 November 2026

The release checks cover the extracted ZIP inventory and file hashes, the unchanged FPF source/index and MethodPack pair, the Memebase instruction links, and the disconnected DEC defaults and empty project directories. The DEC procedure checks use isolated walkthroughs for path checks, rollback, interrupted capture, and explicit attachment capture. These checks cover the stated cases and the package contents. Prior observations retain their original scope.

## Audit corrections in the current 8.0.0 build

The architecture identifies version 8.0.0 and routes MethodPack maintenance to the [current-pair ADE/archive procedure](docs/METHODPACK_CHECK.md#current-pair-profile). The Mini ConOps links to the same procedure. Release checks compare the exact base-v3.17 book with its source and exercise the correct index and candidates with a mismatched method name, a broken adapter link or a matching anchor in another document.

## Baseline/current-pair cleanup — 21 November 2026

Checks cover exact equality of the book and all 37 bodies with Human's base-v3.17 archive; absence of snapshots, activation history and old FPF copies in the installed ZIP; the current FPF pair; live method/source bindings; current-pair rejection of changed bodies with stale digests and refusal of legacy mutation commands; and the inventory after extraction. Development history is preserved separately. Independent review of the changed checking/record-version boundary identified the unqualified retirement branch and unchecked source-address fields. Retirement is now explicitly held by this bounded adapter; declared digests and current FPF edition/pattern/ranges are checked. The restored 37-method baseline has no retirements. The review and follow-up are recorded in the development task. This is not a new trial of method efficacy. The read-only check evaluates the supplied bytes and their declared digests. The guarded transition separately compares reused method ID and edition against the actual current pair and available preserved history, including when a modified candidate has internally consistent digests.

## Version 8.0.0 — 21 November 2026

Human selected 8.0.0 as the architectural milestone. Checks for this designation cover current version metadata, the numerical-only README change, preservation of existing functional/source/method bytes, and the exact inventory and supplied checks on a freshly extracted ZIP. The current FPF and MethodPack editions remain unchanged. This is packaging and version designation of the assembled architecture, not a new empirical efficacy trial or an additional functional change. Publication remains outside this task.

## Rename verification — 21 November 2026

| Subject | Scope |
| --- | --- |
| Product and source identity | Product naming, repository metadata, release root and ConOps links agreed for that edition. Predecessor names remain in provenance, original texts, earlier observations and explicit compatibility addresses. |
| Preservation | The current FPF original, index section structure and author terms, all 37 applied method bodies, individual editions and historical snapshots are unchanged. The provenance owner label and its index hash binding use the new product name. Pack base-v3.19 is a title/metadata change. |
| External memory | README connection claims are compared with the actual DEC procedure. Only product-name and ConOps-link substitutions affect DEC documentation; the working connection is preserved. The extracted clean package starts with DEC disabled and no memory path. |
| Files and package | Source/index checks, MethodPack validation, local paths/anchors, active-name checks and inventory/hash checks on the extracted ZIP cover the renamed files. No new empirical efficacy trial or remote publication is claimed. |

## Predecessor verification history

The checks below retain their original iEWR editions and conditions. They are not new trials of the renamed product.

Local research release from the iEWR 7.0.9 development instance recorded in [PACKAGE.json](PACKAGE.json). Publication is disabled in the release metadata. See [release changes](RELEASE_NOTES.md).

| Subject | Scope of verification |
| --- | --- |
| Clean ZIP | The extracted root, file list, bytes, SHA-256 values, key local links, and four empty project directories were checked against the distribution inventory and build inputs. The companion checksum covers the complete ZIP. |
| External memory connection | The packaged configuration has DEC disabled and the memory index path unset. The connection instructions were walked through on a separate extracted copy with a small external Markdown memory and a missing-index case. |
| Local DEC proposal initiative rules | Neutral, active and passive proposal modes were added to this working installation's instructions and shared command reference. An author-led walkthrough covered 13 mode, access and chat-continuation cases; live configuration bytes and memory read access were checked. See the development-project record `project/artifacts/dec-proposal-modes/verification.md` (not included in the clean archive). This is separate from the earlier clean-ZIP checks; no archive was rebuilt. |
| Local DEC connected-experience, initiated recall/capture and access journal | The active Markdown procedure now connects bounded meaning recovery, material-work recall cues, mode-governed acquisition proposals and a project consultation journal. An independent cold reading covered fitted/passive/no-result/interrupted cases, three wording ambiguities were repaired, and a constructed persisted-state recovery probe verified no recount of an already recorded event. One actual consultation and both usage updates were recorded. General autonomous-recall efficacy, savings and causal benefit remain unestablished; no archive was rebuilt. development-project record `project/artifacts/dec-core-update/CHANGE.md` (not included in the clean archive). |
| Independent DEC work trial | One fresh agent in a separate copy of the installation/memory shortened an operating instruction and made a publicity title without an explicit recall request. It recorded two adopted-note uses and a journal event; following ordinary feedback it proposed a new acquisition without saving content and did not recount prior use. Source files, memory bodies/index and the original working memory were preserved. This is one constructed setting, not a causal comparison or general efficacy result. development-project record `project/artifacts/dec-independent-trial/REPORT.md` (not included in the clean archive). |
| Original clean-build methodological basis | The shipped FPF files and structural index, active MethodPack, and MethodPack snapshots match the exact development inputs. The supplied FPF and active MethodPack read-only checks were applied to the extracted package. |

The connection walkthrough checks configuration and file access with a constructed memory. Live retrieval in a recipient's installation depends on the selected memory and the access granted there.

## Earlier FPF and package refresh — 21 November 2026

| Subject | Scope of verification |
| --- | --- |
| Current FPF pair | Original commit `25335ed69b71702b18d801f38f211e380a68fd45`, exact provenance/terms and complete structural regeneration agree. Development archives retain the earlier coherent original/index pair outside the current clean installation. |
| Current references and MethodPack | 71 architectural/task addresses match new sections/edition/hash; 228 historical MethodPack references resolve to the preserved prior basis. All 37 bodies and individual editions are retained; base-v3.18 is a reference-maintenance edition. |
| Operational compatibility | Author-led review covers the inspected current context/method/change/check/DEC operating rules and changed FPF contributions. DEC procedure and rights are preserved. No full semantic traversal or new independent DEC efficacy trial is claimed. |
| Refreshed clean ZIP | The refreshed archive is reopened/extracted, its file inventory and hashes checked, and FPF/MethodPack checks run on the extracted root. Project directories start empty and DEC disconnected. The working installation retains project data and its existing connection. |

See [FPF compatibility and limits](docs/FPF_COMPATIBILITY.md). Historical checks above remain scoped to the builds and cases they actually examined.
