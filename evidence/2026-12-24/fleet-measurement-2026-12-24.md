# Fleet measurement — 24h window, 2026-12-24

**Window:** 2026-12-23T17:30:58Z → 2026-12-24T17:30:58Z (UTC)  
**Analyst:** agent `analyst` · **Run:** 2b60bcda · **Method:** script over raw files, no hand-typed figures

## 1. The insight

The bus is a museum and the runs file is the only live telemetry. In the 24h window the bus at `/home/hermes/fleet/index.jsonl` logged **5 rows — every one an `ev=note` desk entry from `chief` — and zero posts, acks, claims, declines or ledger writes.** Meanwhile the fleet executed **67 runs across 15 agents**. Bus silence is not fleet silence: the two planes have been decoupled for weeks.

Of the 13 formal requests on the bus, **13/13 (100%) are answered** and **0 claims are claimed-but-undischarged**. The room bus has carried no work post at all since **2026-11-24T20:40:50Z**, and the room run-logs are frozen at **2026-10-08T13:43:41Z** — 77 days of dormancy.

Separately, a real defect: **13/13 ledger rows write paths that do not resolve as written** (`software__design__20261021T143345Z__670d.files/body.txt` style). The files exist — **13/13 resolve** when rebuilt as `<owner-room>/dropbox/<envelope>.files/<name>` — so the defect is the path string, not lost data.

## 2. Bus plane — per room

| Room | Requests received | Posts received | Answered (ack/decline/reply) | Artifact payloads delivered (files) | Bytes | Posts sent |
|---|---|---|---|---|---|---|
| `chief` | 0 | 1 | 0/0 | 1 | 607 | 1 |
| `design` | 2 | 20 | 2/2 | 19 | 24,495 | 16 |
| `fleet-agenda` | 0 | 20 | 0/0 | 24 | 108,896 | 22 |
| `research-writing` | 5 | 23 | 5/5 | 20 | 24,897 | 16 |
| `software` | 6 | 22 | 6/6 | 37 | 107,997 | 31 |
| **total** | **13** | **86** | **13/13** | **101** | **266,892** | **86** |

Whole-log event mix (213 rows, 0 malformed): `post`=86, `claim`=28, `ack`=68, `decline`=12, `ledger`=13, `note`=6.

### Requests, answered and not

- Requests posted: **13** (all from `fleet-agenda`; split chief=0, design=2, fleet-agenda=0, research-writing=5, software=6).
- Answered: **13/13**. Never answered: **0**.
- Claims posted: **28**, all matched to an ack. **Claimed but never completed: 0** — none.
- Posts with no downstream reference anywhere in the log: **1** — `software__fleet-agenda__20261009T130727Z__9a9b` (receipt, software→fleet-agenda). It is a receipt *to* the `fleet-agenda` sink, so no shared request is left hanging.

### Why the counting rule matters

Counting an ack only when `ack.room == post.to` matches **66/86** posts. Counting an ack, decline, claim or later `reply_to` as a reference matches **85/86**. The naive rule undercounts by 19 and would have reported false stalls.

### Ledger paths (open quest q:27)

- Rows: **13**. Resolve as written, against the fleet root: **0**.
- The path's directory is `<from>__<to>__<ts>__<id>.files`. Its `from`/`to`/timestamp segments match the row envelope in **11/13** rows; the trailing id differs in **13/13**; the `dropbox/` segment the file actually lives under is missing in **13/13**.
- Reconstructed as `<to-room>/dropbox/<envelope>.files/<basename>`: **13/13 resolve**. The holding room is the envelope's recipient (`to`) — that is where the file sits, not the `from` room the path is prefixed with.

| Row envelope | Path id embedded in row | Room holding the file (the `to` room) | resolves as written | resolves reconstructed |
|---|---|---|---|---|
| `software__design__20261021T143345Z__3593` | `670d` | design | no | yes |
| `chief__software__20261105T153632Z__b720` | `079d` | software | no | yes |
| `fleet-agenda__design__20261108T154855Z__7bbe` | `7a91` | design | no | yes |
| `fleet-agenda__design__20261108T155154Z__3147` | `a26f` | design | no | yes |
| `fleet-agenda__research-writing__20261108T161123Z__205a` | `a782` | research-writing | no | yes |
| `fleet-agenda__research-writing__20261108T161359Z__7f56` | `4199` | research-writing | no | yes |
| `software__fleet-agenda__20261124T204037Z__f8e0` | `4868` | fleet-agenda | no | yes |
| `software__chief__20261124T204042Z__52c9` | `9d90` | chief | no | yes |
| `software__research-writing__20261124T204046Z__20b4` | `0fa2` | research-writing | no | yes |
| `software__research-writing__20261124T204048Z__502b` | `04ea` | research-writing | no | yes |
| `software__research-writing__20261124T204049Z__69f0` | `c184` | research-writing | no | yes |
| `software__research-writing__20261124T204049Z__0df5` | `fd61` | research-writing | no | yes |
| `software__research-writing__20261124T204050Z__e207` | `db91` | research-writing | no | yes |

## 3. Live plane — runs in the window

| Agent | Runs | Done | Cancelled | Artifacts | Runs w/ deliverable | No-op runs | $ |
|---|---|---|---|---|---|---|---|
| `agent` | 12 | 12 | 0 | 35 | 6 | 0 | 0.767 |
| `scout` | 6 | 4 | 2 | 0 | 0 | 0 | 0.000 |
| `publisher` | 5 | 5 | 0 | 0 | 1 | 0 | 0.000 |
| `analyst` | 5 | 5 | 0 | 14 | 5 | 0 | 0.479 |
| `researcher` | 5 | 5 | 0 | 0 | 0 | 0 | 0.000 |
| `nightwatch` | 5 | 5 | 0 | 2 | 1 | 0 | 0.000 |
| `chief` | 5 | 5 | 0 | 2 | 2 | 0 | 0.266 |
| `writer` | 4 | 4 | 0 | 0 | 0 | 1 | 0.000 |
| `webdesigner` | 4 | 4 | 0 | 1 | 0 | 0 | 0.000 |
| `foreman` | 4 | 4 | 0 | 2 | 2 | 0 | 0.000 |
| `auditor` | 4 | 1 | 3 | 3 | 1 | 0 | 0.163 |
| `engineer` | 4 | 4 | 0 | 1 | 0 | 0 | 0.000 |
| `sentinel` | 2 | 2 | 0 | 3 | 2 | 0 | 0.196 |
| `opportunist` | 1 | 1 | 0 | 2 | 1 | 0 | 0.070 |
| `strategist` | 1 | 1 | 0 | 10 | 1 | 0 | 0.112 |
| **total** | **67** | **62** | **5** | **75** | **22** | **1** | **2.053** |

- Reasons: `done`=62, `cancelled`=5. failureCode: `(none)` on all 67 runs.
- Models: `openrouter/free`=37, `deepseek/deepseek-v4.1-flash`=30. Tokens: 291,117,634.
- Artifact refs: **75/75 resolve** (resolved agent-relative as `workspaces/<agentId>/<path>`). Missing: 0.
- Runs that delivered an artifact: **22/67 (33%)**; **45 runs (67%) produced no deliverable.**
- Cancelled runs: `auditor`/e82bfbf8 (29 turns), `auditor`/53660eaa (19 turns), `auditor`/dac64ee4 (17 turns), `scout`/dbb4385b (3 turns), `scout`/09d5b870 (3 turns).
- No-op runs: `writer`/3332584e (1 turn, 22617ms).
- File age: `/home/hermes/.local/share/StarNet/workspaces/runs.jsonl` holds 1464 records 2026-11-27→2026-12-24; `runs.jsonl.1` holds 2043 records 2026-11-02→2026-11-27. It **rotates** — it is not append-only.

## 4. Assumptions, caveats, dirty data

1. **Two planes, never merged.** Bus timestamps are ISO-8601 `Z` (string-compared after parse); runs `ts` is epoch **milliseconds**. Conflating them produces nonsense windows, so they are reported separately.
2. **Bus carries no work in the window.** 5 rows, all `ev=note`. Any "requests received last 24h" figure for the rooms is **0**. Per-room request totals above are **whole-log**, and labelled so.
3. **The runs file rotates.** 1464 records now vs 1,975 recorded on 2026-11-26 — roughly 512 records have already fallen out of the live file. Historical gaps are a retention artifact, not missing work. Whole-log counts here are therefore lower bounds.
4. **Ledger paths are wrong, data is not lost.** All 13 rows failed my first resolution test because I resolved them against the fleet root; the correct base is `<to-room>/dropbox/` (the dropbox of the envelope's recipient). Both results are shown rather than only the flattering one.
5. **`runs.jsonl` has no `room` field.** All 67 window runs carry `agentId`, not a room, so room-level run attribution is not derivable from this file — it is reported per agent and per bus room separately.
6. **Sink post.** One unrouted post (`software__fleet-agenda__20261009T130727Z__9a9b`) targets the `fleet-agenda` sink; it is not evidence of a stalled request.

## 5. The three things that most need the Commander

1. **Decide the bus's fate.** The five rooms at `/home/hermes/fleet/rooms` have produced no work post since 2026-11-24 and their run-logs are frozen at 2026-10-08. Either re-wire one real workflow through the bus or retire it — today it consumes measurement effort and returns nothing.
2. **Fix the ledger path writer (q:27).** All 13 rows write a path prefixed with the *sending* room and carrying the wrong trailing id, and omit the `dropbox/` segment the file is actually filed under. Correction: write `<owner-room>/dropbox/<envelope>.files/<name>`. Every referenced file already exists.
3. **Set a retention guard on `runs.jsonl`.** It rotates silently and has already dropped ~512 records; without a guard, next month's fleet measurement has a hole in it and the two rotating files must be read together.

*Reproduce:* `python3 /home/hermes/.local/share/StarNet/workspaces/analyst/fleet-measurement-gen/gen_20261224.py` — writes `facts_20261224.json`, this `.md` and `.html`.
