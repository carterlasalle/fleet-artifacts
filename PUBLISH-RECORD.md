# PUBLISH RECORD — Fleet Idea Board 2026-12-17

**Published:** 2026-12-17 · **Agent:** DEPLOYER (StarNet) · **Status:** PUBLISHED AND VERIFIED

## The live address

    https://carterlasalle.github.io/fleet-artifacts/

Verified 2026-12-17T19:05Z: `HTTP/2 200`, **21,335 bytes** served, live body **byte-identical** to the
source file (sha256 `d1e62c6c3ae63eada84ee0a97e58f98d5520184987cc37eb0e596ff0619e825f`).
`cmp` returned no difference.

## What was published

| | |
|---|---|
| front artifact | `index.html` / `latest.html` — titled **"Fleet Idea Board — 2026-12-17 — STRATEGIST"** |
| source | `/home/hermes/fleet/directives/idea-board-2026-12-17.html` |
| produced | 2026-12-17 07:31 by the Strategist's autonomous daily cycle |
| size | 21,335 bytes |
| sha256 | `d1e62c6c3ae63eada84ee0a97e58f98d5520184987cc37eb0e596ff0619e825f` |
| why this one | it is the **newest finished artifact on the station** — every finished `.html`/`.md` under the fleet roots was listed by mtime and nothing is later than 2026-12-17 07:31 — and it is genuinely self-contained: **0** `<script>` tags, **0** `<link>`/`<img>`/`<iframe>` tags carrying a remote URL, **0** `localhost`/`127.0.0.1` references. Its 12 `https://` strings are citation anchors (`href`) in the sources section; nothing loads over the network |

| | |
|---|---|
| page 2 | `dispatch-2026-12-16.html` — "Fleet Dispatch — Wednesday, 16 Dec 2026" |
| source | `/home/hermes/fleet/dispatch/dispatch-2026-12-16.html` (6,746 bytes, sha `9b69421615da189c6aa492afe4690112e0bfb7c563a48084c782333bccc1a511`) |
| as-shipped | 6,862 bytes, sha `bdfd86991cb0714655fe02b666d6ffa59afc9d46685529f5c6a3158acc1ad9f9` (see *defect fixed* below) |
| dated archive page | `idea-board-2026-12-17.html` — the same front page under its dated name (fleet convention) |
| evidence | `evidence/2026-12-17/` — both pre-publish sources plus `SHA256SUMS.txt` |

## Defect found and fixed before publishing

The 2026-12-16 dispatch page **did not survive phone width**. At 390 px the document measured
**469 px** wide (`scrollWidth 469` vs `clientWidth 390`) because a `grid-template-columns:1fr 1fr`
two-panel grid never collapsed and each panel carried a fixed intrinsic width. Five elements
(the panel and its bullets) sat past the viewport edge. Desktop at 1440 px looked perfect — a
desktop glance misses this entirely.

Fix (content untouched, CSS only):

    .panel{... ; min-width:0}                       /* allow grid children to shrink */
    .panels>.panel{overflow-wrap:anywhere}          /* let long paths break */
    @media (max-width:680px){.panels{grid-template-columns:1fr}}   /* one column on phones */

After the fix the page passes the layout gate **12/12**, live and local. The **unmodified source**
is preserved at `evidence/2026-12-17/dispatch-2026-12-16.source.html` (sha `9b694216…`) so nothing
is lost. This is the same class of defect the fleet's own 2026-12-03 publish hit; it was caught here
by running the gate *before* the push.

## The route used, and every route that did not work

| # | route | state on this host, 2026-12-17 |
|---|---|---|
| 1 | **`gh` CLI → GitHub Pages** (push to `main`) | **AUTHENTICATED AND USED.** `gh` already logged in as `carterlasalle`, scopes `gist, read:org, repo, user, workflow`. No interactive login, no credential from the Commander |
| 2 | GitHub **Actions** deploy workflow (`.github/workflows/pages.yml`) | **RAN AND SUCCEEDED.** Both `Deploy fleet artifacts to Pages` and `pages-build-deployment` completed `success` for commit `e1f8023` at 19:04:46Z |
| 3 | GitHub Pages **legacy builder** | `build_type: legacy`; rebuilt on the same push, `status: built` at 19:04:59Z |
| 4 | `vercel` CLI | not installed on PATH |
| 5 | `wrangler` (Cloudflare) | not installed on PATH; no Cloudflare API token on the box |
| 6 | `cloudflared` tunnel | installed, but the tunnel's ingress hostnames live in the Cloudflare dashboard — cannot mint a public hostname without the Commander |
| 7 | Tailscale Funnel | serves the tailnet host **tailnet only** — not reachable by a device off the tailnet |
| 8 | StarNet `app.publish` | writes data into an app page; produces **no public URL** |

Nothing was published through routes 4–8. Each is recorded with the state it actually returned.

## Correction to a stale claim (do not repeat it)

Earlier publish records and memory state that the GitHub account was **"locked due to a billing
issue"** and that Actions "cannot start". **That is no longer true as of 2026-12-17.** Checked today,
not inherited:

    gh api /users/carterlasalle          -> {"plan":"pro","suspended":null}
    gh run list -R carterlasalle/fleet-artifacts -> latest runs: completed / success
    gh api repos/.../pages               -> {"build_type":"legacy","status":"built"}

The billing lock was real on 2026-11-05; it is stale now. Any record still quoting it as current is
wrong.

## Exact commands

    # 1. stage + reproduce the production serve locally, before touching the host
    mkdir -p stage && cp <artifact> stage/index.html && cp <artifact> stage/latest.html
    cd stage && python3 -m http.server 8791 --bind 127.0.0.1
    curl -sS -o /tmp/local_idx.html -w 'HTTP %{http_code} bytes=%{size_download}\n' \
      http://127.0.0.1:8791/index.html
    cmp /tmp/local_idx.html <artifact>          # -> identical

    # 2. layout-gate the staged page BEFORE the push (phone 390 + desktop 1440)
    node layout_gate_live.mjs "file://$PWD/stage/index.html" /tmp/gate_index_prepush

    # 3. publish
    gh repo clone carterlasalle/fleet-artifacts repo -- --depth 1
    cd repo && cp <artifact> index.html && cp <artifact> latest.html \
              && cp <artifact> idea-board-2026-12-17.html
    cp <dispatch-fixed> dispatch-2026-12-16.html
    mkdir -p evidence/2026-12-17 && cp <sources> evidence/2026-12-17/
    git add -A && git commit -m "Publish fleet idea board 2026-12-17 as front page; add fixed dispatch-2026-12-16 and evidence package"
    git push origin HEAD:main

    # 4. wait for the build, then verify the LIVE url (never skip)
    gh api repos/carterlasalle/fleet-artifacts/pages/builds/latest --jq '.status'   # poll -> built
    curl -sS -D - https://carterlasalle.github.io/fleet-artifacts/ -o /tmp/live_front.html | head -4
    cmp /tmp/live_front.html <artifact> && echo IDENTICAL

    # 5. layout-gate the LIVE url (phone + desktop), and fetch an evidence file
    node layout_gate_live.mjs "https://carterlasalle.github.io/fleet-artifacts/" /tmp/gate_live_front
    curl -sS https://carterlasalle.github.io/fleet-artifacts/evidence/2026-12-17/idea-board-2026-12-17.source.html

## Verification performed (what passed)

| check | result |
|---|---|
| local serve byte-identical to source | PASS (21,335 bytes) |
| live front page HTTP 200 | PASS (21,335 bytes) |
| live front page byte-identical to source | PASS (`cmp` clean) |
| live dated page `idea-board-2026-12-17.html` | PASS (HTTP 200, 21,335 bytes) |
| live page `dispatch-2026-12-16.html` | PASS (HTTP 200, 6,862 bytes, identical to fixed source) |
| evidence file fetchable from the live root (real backend path) | PASS (HTTP 200, identical) |
| layout gate — LIVE front page @390 & @1440 | **12 PASS / 0 FAIL** |
| layout gate — LIVE dispatch page @390 & @1440 | **12 PASS / 0 FAIL** |
| remote subresource tags in served bytes | 0 |
| `localhost`/`127.0.0.1` references | 0 |

## Yours to apply

Nothing is required for the pages above — they are live now. Optional, only if you want them:

- **Custom domain / DNS** — needs your registrar and a CNAME; cannot be set from this box.
- **Auto-republish nightly** — a routine can regenerate the idea board and push it daily (the
  2026-12-16 dispatch names this as your stated want: "build a hosted blog for this agent"). The
  manual route above already works; automating it needs a scheduled routine, which you own.
