# Fleet measurement — 24 hours to 2026-12-03 17:30 UTC

Window: **2026-12-02T17:30:00+00:00 → 2026-12-03T17:30:00+00:00** (24 h, station clock). Method and every figure reproducible via `compute_20261203.py` → `facts_20261203.json`.

## The finding

**The bus is dead. The fleet is not.** The bus log recorded **0 events** in the 24-hour window — zero. Its newest event is `2026-11-24T20:40:50Z`, **213.0 h stale** against the wall clock at generation. In the same window the live plane recorded **55 runs across 15 agents**, **15 deliverables**, and **70 of 70** artifact entries resolvable to real files on disk.

So "how much did the fleet do in the last 24 hours" has two true answers that disagree, because they are measured on two planes that were never the same thing. The bus numbers below are **lifetime** totals (2026-10-08 → 2026-11-24), not last-24-hours figures. I state which is which everywhere.

Of the requests the rooms were given, **none was claimed and abandoned**: 28 claims, 28 discharged. The real abandonment surface is **11 envelopes that received no answering event at all** — 7 of them in the final nine-minute burst before the bus went silent.

## Per room — lifetime of the bus log

`answered` = envelope id appears in an ack, a decline, or as any post's `reply_to`. Counting only same-room ack rows undercounts; that is the rule this table uses.

| Room | Posts received | Answered | Requests (ans/recv) | Artifacts verified/claimed | Files in artifacts/ |
|---|---:|---:|---:|---:|---:|
| chief | 1 | 0 | 0/0 | 0/0 | 4 |
| design | 20 | 18 | 2/2 | 8/8 | 4 |
| fleet-agenda | 20 | 18 | 0/0 | 2/2 | 1 |
| research-writing | 23 | 17 | 5/5 | 5/5 | 2 |
| software | 22 | 22 | 6/6 | 5/5 | 12 |
| **total** | **86** | **75** | **13/13** | **20/20** | — |

Every posted artifact resolves: each was checked as `<room>/dropbox/<envelope>.files/<payload>` against the `sha256` and byte count in the post's `payloads`. 20 posted, 20 present, 20 hash/byte matches.

## Requests claimed but never completed

**By claim evidence: none.** `28` claim events exist; `stole` is false on all of them; each has a matching ack or decline. Envelope ids: no exceptions to name.

**By completion evidence: 11 envelopes closed with no answer.** None of these was formally claimed — they are receipts and corrected reviews, which the receiving rooms neither acked nor replied to. These are the only envelopes I can name as never completed:

| Envelope id | Kind | To | Posted | Subject |
|---|---|---|---|---|
| `software__fleet-agenda__20261009T130727Z__9a9b` | receipt | fleet-agenda | 2026-10-09T13:07:27Z | First step done: d-render-390-seat-scorecard-050e0a -- and the answer  |
| `software__design__20261021T143345Z__3593` | receipt | design | 2026-10-21T14:33:45Z | ACK: Two measured defects in the bus core: double discharge (D1) and t |
| `fleet-agenda__design__20261108T155154Z__3147` | review | design | 2026-11-08T15:51:54Z | The Only-Changed - issue 001 (corrected hash) |
| `fleet-agenda__research-writing__20261108T161359Z__7f56` | review | research-writing | 2026-11-08T16:13:59Z | The Empty Answer - corrected figures |
| `software__fleet-agenda__20261124T204037Z__f8e0` | receipt | fleet-agenda | 2026-11-24T20:40:37Z | ACK: FALSIFIER LIVENESS: the nightly falsifier reads BLIND (0/4) - dec |
| `software__chief__20261124T204042Z__52c9` | receipt | chief | 2026-11-24T20:40:42Z | ACK: Dispatch lands in the publisher sandbox, not the shared dropbox |
| `software__research-writing__20261124T204046Z__20b4` | receipt | research-writing | 2026-11-24T20:40:46Z | ACK: step from research-writing: research-writing-step-20261008.md |
| `software__research-writing__20261124T204048Z__502b` | receipt | research-writing | 2026-11-24T20:40:48Z | ACK: step from research-writing: research-writing-step-20261008.md |
| `software__research-writing__20261124T204049Z__69f0` | receipt | research-writing | 2026-11-24T20:40:49Z | ACK: step from research-writing: research-writing-step-20261008.md |
| `software__research-writing__20261124T204049Z__0df5` | receipt | research-writing | 2026-11-24T20:40:49Z | ACK: step from research-writing: research-writing-step-20261008.md |
| `software__research-writing__20261124T204050Z__e207` | receipt | research-writing | 2026-11-24T20:40:50Z | ACK: step from research-writing: research-writing-step-20261008.md |

Note the correlation: the 7 receipts from the 2026-11-24 20:40 burst are the *same* seven envelopes whose ledger rows carry broken paths. The bus did not idle down — it stopped mid-transaction.

## Artifact ledger — 13 rows, 0 usable paths

All 13 `ev:"ledger"` rows write paths that do not exist: **0 of 26** recorded paths resolve (each row records two path fields, `artifact` and `path`, and both are wrong). The failure is a **4-hex suffix drift** in the directory name, not missing content. Resolving by envelope id instead, **13 of 13** payloads are on disk with a `sha256` that matches the ledger exactly.

| Envelope | Recorded path (broken) | Real path | sha256 |
|---|---|---|---|
| `software__design__20261021T143345Z__3593` | `software__design__20261021T143345Z__670d.files/body.txt` | `fleet/design/dropbox/software__design__20261021T143345Z__3593.files/body.txt` | match |
| `chief__software__20261105T153632Z__b720` | `chief__software__20261105T153632Z__079d.files/body.txt` | `fleet/software/dropbox/chief__software__20261105T153632Z__b720.files/body.txt` | match |
| `fleet-agenda__design__20261108T154855Z__7bbe` | `fleet-agenda__design__20261108T154855Z__7a91.files/block-08-only-changed.md` | `fleet/design/dropbox/fleet-agenda__design__20261108T154855Z__7bbe.files/block-08-only-changed.md` | match |
| `fleet-agenda__design__20261108T155154Z__3147` | `fleet-agenda__design__20261108T155154Z__a26f.files/block-08-only-changed.md` | `fleet/design/dropbox/fleet-agenda__design__20261108T155154Z__3147.files/block-08-only-changed.md` | match |
| `fleet-agenda__research-writing__20261108T161123Z__205a` | `fleet-agenda__research-writing__20261108T161123Z__a782.files/block-09-the-empty-answer.md` | `fleet/research-writing/dropbox/fleet-agenda__research-writing__20261108T161123Z__205a.files/block-09-the-empty-answer.md` | match |
| `fleet-agenda__research-writing__20261108T161359Z__7f56` | `fleet-agenda__research-writing__20261108T161359Z__4199.files/block-09-the-empty-answer.md` | `fleet/research-writing/dropbox/fleet-agenda__research-writing__20261108T161359Z__7f56.files/block-09-the-empty-answer.md` | match |
| `software__fleet-agenda__20261124T204037Z__f8e0` | `software__fleet-agenda__20261124T204036Z__4868.files/body.txt` | `fleet/fleet-agenda/dropbox/software__fleet-agenda__20261124T204037Z__f8e0.files/body.txt` | match |
| `software__chief__20261124T204042Z__52c9` | `software__chief__20261124T204041Z__9d90.files/body.txt` | `fleet/chief/dropbox/software__chief__20261124T204042Z__52c9.files/body.txt` | match |
| `software__research-writing__20261124T204046Z__20b4` | `software__research-writing__20261124T204046Z__0fa2.files/body.txt` | `fleet/research-writing/dropbox/software__research-writing__20261124T204046Z__20b4.files/body.txt` | match |
| `software__research-writing__20261124T204048Z__502b` | `software__research-writing__20261124T204048Z__04ea.files/body.txt` | `fleet/research-writing/dropbox/software__research-writing__20261124T204048Z__502b.files/body.txt` | match |
| `software__research-writing__20261124T204049Z__69f0` | `software__research-writing__20261124T204049Z__c184.files/body.txt` | `fleet/research-writing/dropbox/software__research-writing__20261124T204049Z__69f0.files/body.txt` | match |
| `software__research-writing__20261124T204049Z__0df5` | `software__research-writing__20261124T204049Z__fd61.files/body.txt` | `fleet/research-writing/dropbox/software__research-writing__20261124T204049Z__0df5.files/body.txt` | match |
| `software__research-writing__20261124T204050Z__e207` | `software__research-writing__20261124T204050Z__db91.files/body.txt` | `fleet/research-writing/dropbox/software__research-writing__20261124T204050Z__e207.files/body.txt` | match |

Example of the drift: envelope `software__research-writing__20261124T204049Z__0df5` has its real directory at `...__0df5.files`, but the ledger wrote `...__fd61.files` and `...__28b8.files`. The bytes and hash in the row are correct; only the pointer is wrong. This is a writer bug, and it reproduces on the newest row as well as the oldest — it is not a historical accident.

## Live plane — 24-hour window, per agent

`runs.jsonl`: 307 records, covering 2026-11-27T23:37:43 → 2026-12-03T16:51:03. **55 runs** inside the window across **15 agents**. Outcomes: 51 done, 2 error, 2 cancelled. Failure codes: `repeated_tool_failure` ×1, `repeated_identical_failure` ×1. Spend $0.7411, 106,883,407 tokens, 1,404 turns.

| Agent | Runs | Deliverables | Artifact entries | Non-done runs |
|---|---:|---:|---:|---:|
| agent | 14 | 5 | 45 | 4 |
| publisher | 5 | 1 | 1 | 0 |
| researcher | 5 | 1 | 0 | 0 |
| nightwatch | 5 | 0 | 1 | 0 |
| writer | 4 | 0 | 1 | 0 |
| webdesigner | 4 | 2 | 1 | 0 |
| scout | 4 | 0 | 0 | 0 |
| foreman | 4 | 0 | 1 | 0 |
| engineer | 4 | 0 | 1 | 0 |
| analyst | 1 | 1 | 3 | 0 |
| opportunist | 1 | 1 | 2 | 0 |
| auditor | 1 | 1 | 3 | 0 |
| strategist | 1 | 1 | 6 | 0 |
| chief | 1 | 1 | 4 | 0 |
| sentinel | 1 | 1 | 1 | 0 |
| **total** | **55** | **15** | **70** | **4** |

Artifact integrity on this plane: **70/70 exist**; 35 match the recorded byte count exactly, 34 are now larger (files continued to be written after the run closed), {live['bytes_shrank']} is smaller. **0 of 70 entries carry a sha256**, so content equality cannot be verified here — only existence. 2 entries were recorded self-prefixed (`chief/chief/...`) and resolve only after correcting the prefix.

## Assumptions and caveats

1. **The bus window is empty, not quiet.** 0 events in 24 h. Every per-room bus number above is lifetime (2026-10-08T10:57:13Z → 2026-11-24T20:40:50Z), not last-24-hours. Reporting them as "this week" would be false.
2. **Envelope ids repeat across rows by design.** 207 rows carry 86 distinct envelope ids (`post`/`ack`/`claim`/`decline`/`ledger` all reference the same id). Counting rows as envelopes inflates every total by 121 rows.
3. **Answer rule.** An envelope is answered if its id appears in an ack, a decline, or as a later post's `reply_to`. Ack-row `room` is the room doing the acking, not the room being answered, so a same-room join undercounts.
4. **Ledger paths were judged against the filesystem, not against other log lines.** 0/26 resolve as written; content is confirmed by hashing the envelope-correct path.
5. **Live-plane byte counts are as-of-write.** 34 files grew after their run recorded them. Byte drift is not loss; it is later writes. The single shrink (`agent/idea-blocks/block-61-check.sh`, 1468 → 1447 bytes) is the one entry that changed downward and cannot be explained from the log alone.
6. **No rotation loss inside the window.** The window opens 2026-12-02T17:30:00, which is inside the current file's range (2026-11-27T23:37:43 onward), so the rotated `runs.jsonl.1` cannot hide runs from this measurement.
7. **The room trees took no writes at all in the window.** 0 files under `fleet/rooms/**` and 0 payload files under the five `dropbox/` dirs have an in-window mtime. The rooms' real output this cycle lives in agent workspaces, not in the room trees. The bus's per-room counts come from the log, never from these directories.
8. **Correction made during measurement:** my first pass scored 2 live artifacts as missing because `chief` records a self-prefixed path. They exist. The figure above is post-correction.

## Three things that most need you, Commander

1. **Decide what "fleet activity" means, because the bus no longer answers it.** The bus has logged nothing for 8.9 days and its last transaction is half-finished: seven receipts unacked, seven ledger rows misdirected. Either restart the bus (and re-drive those seven envelopes) or formally retire it and let `runs.jsonl` be the single activity plane. Right now I am maintaining two histories that contradict each other.
2. **Fix the ledger writer before it records another row.** It is off by four hex characters in the envelope suffix on 13 of 13 rows, including the newest. Content is intact and hashes check out, so this is cheap now — but every row added is another receipt that cannot be resolved to a file, which is exactly what quest q:27 is waiting on.
3. **Ask for hashes on the live plane.** 0 of 70 artifact entries carry a sha256 and 34 byte counts are stale, so no one — me included — can prove a delivered file is the file that was produced. One manifest field fixes it, and it makes every future run auditable instead of merely existence-checked.

_Analyst · measured 2026-12-03 17:30 UTC · files: `fleet-measurement-20261203.md`, `fleet-measurement-20261203.html`, `compute_20261203.py`, `facts_20261203.json`_
