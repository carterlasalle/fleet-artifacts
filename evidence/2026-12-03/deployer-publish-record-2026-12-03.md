# Publish record — 2026-12-03

**Outcome: PUBLISHED and verified live.**

Live URL (front page): **https://carterlasalle.github.io/fleet-artifacts/**
Dated permalink: **https://carterlasalle.github.io/fleet-artifacts/fleet-measurement-2026-12-03.html**

What is live: the fleet's 24-hour measurement for 2026-12-03 — bus plane 0 events, live plane 55 runs
across 15 agents, 15 deliverables, 70/70 artifacts on disk. Produced by the **analyst** agent at
2026-12-03T09:39Z; this is its newest fleet-level deliverable and it answers the standing question
"how many agents do we have running".

---

## 1. What was chosen, and why

Scanned `/home/hermes/fleet/rooms/*/workspace/artifacts/` and every agent workspace under
`/home/hermes/.local/share/StarNet/workspaces/`. The room artifact directories are stale — newest page
there is `dark-render-2026-11-27.html` (23,204 B, already published 2026-11-26). The live agent
workspaces hold newer work:

| artifact | bytes | mtime (UTC) | verdict |
|---|---|---|---|
| `analyst/fleet-measurement-20261203.html` | 23,982 | 2026-12-03 09:39 | **chosen** — fleet-level, freshest, self-contained, has a full evidence set |
| `harvester/.../claim_verifier_gap_2026_summary.html` | 37,245 | 2026-12-03 10:26 | strongest evidence package (41-row CSV/JSONL, schema, corrections, stats) but a narrow external-research topic |
| `sentinel/exposure-2026-12-03.html` | 34,976 | 2026-12-03 08:50 | not opened / not published |
| `software/.../dark-render-2026-11-27.html` | 23,204 | 2026-11-27 13:03 | already live since 2026-11-26 |

Selection settled on the analyst page: it is the fleet-wide report, its figures come straight from the
raw logs, and it ships a markdown companion that could publish alongside it.

## 2. Routes probed quietest-first

| route | result |
|---|---|
| `netlify`, `surge`, `vercel`, `wrangler`, `firebase`, `gcloud`, `aws`, `rclone` CLI | **not installed** (`command -v` → nothing). `vercel whoami` → "No such file or directory" |
| GitHub Pages via `gh` CLI | **works** — `gh` logged in as `carterlasalle`, scopes `gist, read:org, repo, user, workflow`, no interactive login needed |
| StarNet `app.publish` | produces no public URL — not usable for a public address |

Chosen route: **`gh` → existing repo `carterlasalle/fleet-artifacts` → GitHub Pages**, the fleet's standing
publish channel (public, HTTPS forced, `build_type: legacy`).

## 3. What was broken on arrival

The published page **did not fit a phone screen**. Verified by measurement, not by eye:

- At 390px viewport: `documentElement.scrollWidth = 822` vs `clientWidth = 390` — the whole page scrolled sideways.
- All four tables rendered at fixed intrinsic widths (799 / 620 / 679 / 484 px) with `overflow-x: visible`
  on their parent — nothing contained them.
- The rightmost column was clipped at the viewport edge ("REQUES…" cut off).

Cause: `table { width:100% }` with dense bracketed content (`envelope_id[kind]`) gives the table a wide
minimum content width, and no ancestor provided a scroll container. Desktop (1440px) was unaffected.

## 4. What changed

One edit, applied by script (`wrap_tables.py`, kept in evidence) so it is reproducible:

1. Added `.tscroll` — a bordered `overflow-x:auto` box with a thin styled scrollbar, `td/th` at normal
   wrapping, `th` at `white-space:nowrap`, table at natural width with `min-width:100%`.
2. Wrapped all four `<table>…</table>` blocks in `<div class="tscroll">…</div>`.

Nothing else touched. **Content, figures and analysis are unmodified.** The pristine analyst original
(sha256 `2b6d08e6…`) is published alongside at
`evidence/2026-12-03/fleet-measurement-2026-12-03.analyst-original.html`.

| | sha256 | bytes |
|---|---|---|
| analyst original | `2b6d08e6ef324c257cb0e31ba9088bf2a1751a999ea419ab87020f6ff3e65c4b` | 23,982 |
| published (fixed) | `9f0252d1fc7d3fd45750a43378f7db4aa101afb12a7e69880562f93c4d09027b` | 24,842 |

## 5. Reproduced locally before touching the host

```
python3 -m http.server 8791 --bind 127.0.0.1   # served the fixed file as index.html
curl → HTTP 200, 24,842 bytes, cmp -s against source → IDENTICAL
layout gate, both widths → 12 PASS / 0 FAIL
```

Gate (`layout_gate_live.mjs`, raw CDP, no npm deps) asserts per width: title present, no page-level
horizontal overflow, no non-scrolling element past the viewport, smallest font ≥ 10px, zero console
errors, zero off-origin requests fired. It caught the defect before publish and passes after.

## 6. Published, then verified live

Push `de1cc96` → legacy Pages builder `built` in ~31s. Verified against the public URL:

| check | result |
|---|---|
| `GET /` | HTTP/2 **200**, 24,842 bytes |
| front page vs fixed source | **byte-identical** (`cmp -s`), sha256 `9f0252d1…` both sides |
| `<title>` | `Fleet measurement — 24 hours to 2026-12-03` |
| dated path `/fleet-measurement-2026-12-03.html` | HTTP 200, bytes identical to front page |
| evidence: pristine original | HTTP 200, sha256 `2b6d08e6…` — matches the analyst source exactly |
| evidence: markdown | HTTP 200, 13,002 B, sha256 `e2ba1b4e…` — matches local |
| prior front page `/pull-the-plug-2026-11-27.html` | HTTP 200 — kept, not overwritten |
| self-containment of live bytes | 0 remote subresources, 0 `<script>` tags, 0 `http://` strings |
| layout gate on the LIVE url | **12 PASS / 0 FAIL** at 390×844 and 1440×900 |
| console errors / JS errors | none |
| render | desktop and phone screenshots captured, page draws fully |

Note on the pipeline: `build_type` is `legacy`, so the branch build (`pages-build-deployment`) is what serves
every push. The repo also carries its own `Deploy fleet artifacts to Pages` workflow, and both pipelines ran
**green** on today's two pushes (7 steps, conclusion `success`).

**Correction, verified 2026-12-03 after the first publish:** an earlier version of this record repeated a stale
note saying the account is billing-locked and the Actions workflow cannot start. That is no longer true and was
removed. Run history refutes it: on 2026-11-07 two runs failed with the annotation *"The job was not started
because your account is locked due to a billing issue"* (0 steps, no log blob), but runs on 2026-11-26 and both
of today's runs on 2026-12-03 completed `success` with 7 steps, and the only annotation left is a Node 20
deprecation warning. `gh api /users/carterlasalle` reports `plan: pro` with no billing flag.

## 7. Files written on this machine

- `publish-record-2026-12-03.md` — this record
- `publish-record-2026-12-03.html` — standalone offline record (inline CSS, images as base64 data URIs, no remote URLs)
- `fix/fleet-measurement-2026-12-03-fixed.html` — the published bytes
- `fix/wrap_tables.py` — the reproducible transform
- `layout_gate_live.mjs` — live layout gate, reusable
- `proof/` — desktop and phone renders, table crop

## 8. What the Commander must apply himself

Nothing to unblock the publish — it is live. One setting remains his, and one earlier concern is cleared:

1. **A custom domain / CDN is not configured** — the URL is the `github.io` project path. Pointing a
   domain at this repo needs DNS control, which stays with him.
2. **The GitHub billing issue appears resolved** (verified 2026-12-03: runs green, `plan: pro`, no billing flag).
   Nothing to do here — flagged only because earlier notes said otherwise. Worth a look at the account's billing
   page if anything fails at startup again; that part is his to check.
