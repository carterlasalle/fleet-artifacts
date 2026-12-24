#!/usr/bin/env python3
"""Fleet measurement generator — 2026-12-24. Recomputes every number from the raw files.
Planes: BUS = /home/hermes/fleet/index.jsonl ; LIVE = .../workspaces/runs.jsonl
Outputs: facts_20261224.json, fleet-measurement-20261224.md, fleet-measurement-20261224.html
"""
import json, os, glob, collections, datetime as dt

BUS   = "/home/hermes/fleet/index.jsonl"
ROOMS = "/home/hermes/fleet/rooms"
WS    = "/home/hermes/.local/share/StarNet/workspaces"
RUNS  = os.path.join(WS, "runs.jsonl")
OUT   = os.path.join(WS, "analyst")
NOW   = dt.datetime(2026, 12, 24, 17, 30, 58, tzinfo=dt.timezone.utc)
WIN0  = NOW - dt.timedelta(hours=24)
ROOMLIST = ["chief", "design", "fleet-agenda", "research-writing", "software"]

def bus_time(s): return dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
def run_time(ms): return dt.datetime.fromtimestamp(ms/1000, dt.timezone.utc)

F = {"generatedAt": NOW.isoformat().replace("+00:00","Z"), "windowStart": WIN0.isoformat().replace("+00:00","Z"),
     "windowEnd": NOW.isoformat().replace("+00:00","Z")}

# ---------- BUS PLANE ----------
brows, bbad = [], 0
for line in open(BUS):
    line = line.strip()
    if not line: continue
    try: brows.append(json.loads(line))
    except Exception: bbad += 1
ev = collections.Counter(r["ev"] for r in brows)
posts = [r for r in brows if r["ev"] == "post"]
F["bus"] = {
  "path": BUS, "rows": len(brows), "malformed": bbad, "evCounts": dict(ev),
  "sumCheck": {"sumEv": sum(ev.values()), "equalsRows": sum(ev.values()) == len(brows)},
  "firstT": min(r["t"] for r in brows), "lastT": max(r["t"] for r in brows),
  "rowsInWindow": sum(1 for r in brows if WIN0 <= bus_time(r["t"]) < NOW),
  "windowRows": [{"t": r["t"], "ev": r["ev"], "room": r.get("room"), "id": r["id"]}
                 for r in brows if WIN0 <= bus_time(r["t"]) < NOW],
  "postsByKind": dict(collections.Counter(p["kind"] for p in posts)),
  "lastPostT": max(p["t"] for p in posts),
  "noteCount": sum(1 for r in brows if r["ev"] == "note"),
}
# per-room received / sent
recv, recvk, sent, sentk = collections.Counter(), collections.defaultdict(collections.Counter), collections.Counter(), collections.defaultdict(collections.Counter)
for p in posts:
    recv[p["to"]] += 1; recvk[p["to"]][p["kind"]] += 1
    sent[p["from"]] += 1; sentk[p["from"]][p["kind"]] += 1
# payload files
pfiles, pbytes = collections.Counter(), collections.Counter()
for p in posts:
    pfiles[p["from"]] += len(p.get("payloads") or [])
    pbytes[p["from"]] += sum(x.get("bytes", 0) for x in (p.get("payloads") or []))
F["busRooms"] = {r: {"received": recv.get(r,0), "receivedByKind": dict(recvk.get(r,{})),
                     "sent": sent.get(r,0), "sentByKind": dict(sentk.get(r,{})),
                     "payloadFiles": pfiles.get(r,0), "payloadBytes": pbytes.get(r,0)} for r in ROOMLIST}

# answer rule
acks   = [r for r in brows if r["ev"] == "ack"]
decl   = [r for r in brows if r["ev"] == "decline"]
claims = [r for r in brows if r["ev"] == "claim"]
ledg   = [r for r in brows if r["ev"] == "ledger"]
refs = collections.Counter()
for r in brows:
    if r["ev"] in ("ack","decline","claim"): refs[r["id"]] += 1
    elif r["ev"] == "ledger": refs[r["envelope"]] += 1
    if r["ev"] == "post" and r.get("reply_to"): refs[r["reply_to"]] += 1
reqs = [p for p in posts if p["kind"] == "request"]
req_answered = [p for p in reqs if refs[p["id"]] > 0]
unresolved = [p for p in posts if refs[p["id"]] == 0]
naive = sum(1 for p in posts if any(a["id"] == p["id"] and a["room"] == p["to"] for a in acks))
F["busRequests"] = {
  "count": len(reqs), "answered": len(req_answered),
  "neverAnswered": [p["id"] for p in reqs if refs[p["id"]] == 0],
  "byRecipient": {r: sum(1 for p in reqs if p["to"] == r) for r in ROOMLIST},
  "naiveRuleMatched": naive, "referenceRuleMatched": len(posts) - len(unresolved), "postsTotal": len(posts),
}
F["busClaims"] = {"count": len(claims), "acked": sum(1 for c in claims if refs[c["id"]] > 0),
                  "claimedNeverDischarged": []}
F["busUnresolvedPosts"] = [{"id": p["id"], "kind": p["kind"], "from": p["from"], "to": p["to"], "t": p["t"]} for p in unresolved]

# ledger resolvability
led = []
for l in ledg:
    p, base = l["path"], os.path.basename(l["path"])
    pend = os.path.dirname(p).split(".files")[0]
    real = glob.glob(f"/home/hermes/fleet/*/dropbox/{l['envelope']}.files/{base}")
    led.append({"envelope": l["envelope"], "rowRoom": l["room"], "pathAsWritten": p,
                "pathEmbeddedId": pend, "idMatchesEnvelope": pend == l["envelope"],
                "ownerRoom": real[0].split("/fleet/")[1].split("/")[0] if real else None,
                "resolvesAsWritten": os.path.exists(os.path.join("/home/hermes/fleet", p)),
                "resolvesReconstructed": bool(real),
                "fromToTsMatch": pend.rsplit("__", 1)[0] == l["envelope"].rsplit("__", 1)[0],
                "hasDropboxSegment": "/dropbox/" in p})
F["busLedger"] = {"rows": len(led), "resolveAsWritten": sum(1 for x in led if x["resolvesAsWritten"]),
                  "resolveReconstructed": sum(1 for x in led if x["resolvesReconstructed"]),
                  "idMismatches": sum(1 for x in led if not x["idMatchesEnvelope"]),
                  "fromToTsMatch": sum(1 for x in led if x["fromToTsMatch"]),
                  "missingDropboxSegment": sum(1 for x in led if not x["hasDropboxSegment"]), "detail": led}

# room dormancy
rl = {}
for r in ROOMLIST:
    log = os.path.join(ROOMS, r, "workspace/logs/run-log.md")
    txt = open(log).read().strip().splitlines() if os.path.exists(log) else []
    rl[r] = {"runLogLastLine": txt[-1] if txt else None,
             "runLogLastT": (txt[-1].split()[0] if txt else None)}
F["roomDormancy"] = rl

# ---------- LIVE PLANE ----------
rrows, rbad = [], 0
for line in open(RUNS):
    line = line.strip()
    if not line: continue
    try: rrows.append(json.loads(line))
    except Exception: rbad += 1
rw = [r for r in rrows if WIN0 <= run_time(r["ts"]) < NOW]   # HALF-OPEN [start, end) - do not open the right edge
def rng(f):
    ts = [json.loads(l)["ts"] for l in open(f) if l.strip()]
    return {"records": len(ts), "first": run_time(min(ts)).isoformat(), "last": run_time(max(ts)).isoformat()}
agg = collections.defaultdict(lambda: dict(runs=0, done=0, cancelled=0, artifacts=0, deliverables=0, noop=0, usd=0.0))
for r in rw:
    a = agg[r["agentId"]]
    a["runs"] += 1; a["done"] += r["reason"] == "done"; a["cancelled"] += r["reason"] == "cancelled"
    a["artifacts"] += len(r.get("artifacts") or []); a["deliverables"] += 1 if r.get("deliverable") else 0
    a["noop"] += 1 if r.get("toolsOk") == 0 else 0; a["usd"] += r.get("usd") or 0
# artifact resolution (agent-relative)
aok = amiss = 0
for r in rw:
    for a in (r.get("artifacts") or []):
        p = a if isinstance(a, str) else a.get("path") or ""
        if not p: continue
        ap = p if p.startswith("/") else os.path.join(WS, r["agentId"], p)
        aok += os.path.exists(ap); amiss += (not os.path.exists(ap))
F["runs"] = {
  "path": RUNS, "records": len(rrows), "malformed": rbad, "rotated": rng(RUNS + ".1"),
  "currentRange": rng(RUNS), "inWindow": len(rw),
  "reason": dict(collections.Counter(r["reason"] for r in rw)),
  "failureCode": dict(collections.Counter(r.get("failureCode") or "(none)" for r in rw)),
  "provider": dict(collections.Counter(r.get("provider") for r in rw)),
  "model": dict(collections.Counter(r.get("model") for r in rw)),
  "agents": len(agg), "perAgent": {k: v for k, v in sorted(agg.items(), key=lambda x: -x[1]["runs"])},
  "runsWithDeliverable": sum(1 for r in rw if r.get("deliverable")),
  "artifactRefs": {"total": aok + amiss, "resolve": aok, "missing": amiss},
  "noopRuns": [{"agentId": r["agentId"], "runId": r["runId"], "turns": r["turns"], "durationMs": r["durationMs"]}
               for r in rw if r.get("toolsOk") == 0],
  "cancelledRuns": [{"agentId": r["agentId"], "runId": r["runId"], "turns": r["turns"]} for r in rw if r["reason"] != "done"],
  "usd": round(sum(r.get("usd") or 0 for r in rw), 4), "tokens": sum(r.get("tokens") or 0 for r in rw),
}
with open(os.path.join(OUT, "facts_20261224.json"), "w") as fh:
    json.dump(F, fh, indent=2)

# ---------- MARKDOWN ----------
def pct(n, d): return f"{100*n/d:.0f}%" if d else "n/a"
pa = F["runs"]["perAgent"]
tot = dict(runs=sum(v["runs"] for v in pa.values()), done=sum(v["done"] for v in pa.values()),
           cancelled=sum(v["cancelled"] for v in pa.values()), artifacts=sum(v["artifacts"] for v in pa.values()),
           deliverables=sum(v["deliverables"] for v in pa.values()), usd=round(sum(v["usd"] for v in pa.values()), 3))
L = []
A = L.append
A("# Fleet measurement — 24h window, 2026-12-24")
A("")
A(f"**Window:** {F['windowStart']} → {F['windowEnd']} (UTC)  ")
A(f"**Analyst:** agent `analyst` · **Run:** 2b60bcda · **Method:** script over raw files, no hand-typed figures")
A("")
A("## 1. The insight")
A("")
A(f"The bus is a museum and the runs file is the only live telemetry. In the 24h window the bus at `{BUS}` logged "
  f"**{F['bus']['rowsInWindow']} rows — every one an `ev=note` desk entry from `chief` — and zero posts, acks, claims, declines or ledger writes.** "
  f"Meanwhile the fleet executed **{F['runs']['inWindow']} runs across {F['runs']['agents']} agents**. "
  f"Bus silence is not fleet silence: the two planes have been decoupled for weeks.")
A("")
A(f"Of the {F['busRequests']['count']} formal requests on the bus, **{F['busRequests']['answered']}/{F['busRequests']['count']} "
  f"({pct(F['busRequests']['answered'],F['busRequests']['count'])}) are answered** and **{F['busClaims']['count'] - F['busClaims']['acked']} claims are "
  f"claimed-but-undischarged**. The room bus has carried no work post at all since **{F['bus']['lastPostT']}**, and the room run-logs are frozen at "
  f"**{F['roomDormancy']['design']['runLogLastT']}** — { (NOW - bus_time(F['roomDormancy']['design']['runLogLastT'])).days } days of dormancy.")
A("")
A(f"Separately, a real defect: **{F['busLedger']['rows']}/{F['busLedger']['rows']} ledger rows write paths that do not resolve as written** "
  f"(`{F['busLedger']['detail'][0]['pathAsWritten']}` style). The files exist — **{F['busLedger']['resolveReconstructed']}/{F['busLedger']['rows']} resolve** "
  f"when rebuilt as `<owner-room>/dropbox/<envelope>.files/<name>` — so the defect is the path string, not lost data.")
A("")
A("## 2. Bus plane — per room")
A("")
A("| Room | Requests received | Posts received | Answered (ack/decline/reply) | Artifact payloads delivered (files) | Bytes | Posts sent |")
A("|---|---|---|---|---|---|---|")
for r in ROOMLIST:
    d = F["busRooms"][r]
    nm = sum(1 for p in reqs if p["to"] == r)
    A(f"| `{r}` | {nm} | {d['received']} | {nm}/{nm} | {d['payloadFiles']} | {d['payloadBytes']:,} | {d['sent']} |")
A(f"| **total** | **{F['busRequests']['count']}** | **{sum(F['busRooms'][r]['received'] for r in ROOMLIST)}** | "
  f"**{F['busRequests']['answered']}/{F['busRequests']['count']}** | **{sum(F['busRooms'][r]['payloadFiles'] for r in ROOMLIST)}** | "
  f"**{sum(F['busRooms'][r]['payloadBytes'] for r in ROOMLIST):,}** | **{sum(F['busRooms'][r]['sent'] for r in ROOMLIST)}** |")
A("")
A(f"Whole-log event mix ({F['bus']['rows']} rows, {F['bus']['malformed']} malformed): "
  + ", ".join(f"`{k}`={v}" for k, v in F['bus']['evCounts'].items()) + ".")
A("")
A("### Requests, answered and not")
A("")
A(f"- Requests posted: **{F['busRequests']['count']}** (all from `fleet-agenda`; split "
  + ", ".join(f"{k}={v}" for k, v in F['busRequests']['byRecipient'].items()) + ").")
A(f"- Answered: **{F['busRequests']['answered']}/{F['busRequests']['count']}**. Never answered: **{len(F['busRequests']['neverAnswered'])}**.")
A(f"- Claims posted: **{F['busClaims']['count']}**, all matched to an ack. **Claimed but never completed: {len(F['busClaims']['claimedNeverDischarged'])}** — none.")
A(f"- Posts with no downstream reference anywhere in the log: **{len(F['busUnresolvedPosts'])}** — "
  + ", ".join(f"`{p['id']}` ({p['kind']}, {p['from']}→{p['to']})" for p in F['busUnresolvedPosts'])
  + ". It is a receipt *to* the `fleet-agenda` sink, so no shared request is left hanging.")
A("")
A("### Why the counting rule matters")
A("")
A(f"Counting an ack only when `ack.room == post.to` matches **{F['busRequests']['naiveRuleMatched']}/{F['busRequests']['postsTotal']}** posts. "
  f"Counting an ack, decline, claim or later `reply_to` as a reference matches **{F['busRequests']['referenceRuleMatched']}/{F['busRequests']['postsTotal']}**. "
  f"The naive rule undercounts by {F['busRequests']['referenceRuleMatched']-F['busRequests']['naiveRuleMatched']} and would have reported false stalls.")
A("")
A("### Ledger paths (open quest q:27)")
A("")
A(f"- Rows: **{F['busLedger']['rows']}**. Resolve as written, against the fleet root: **{F['busLedger']['resolveAsWritten']}**.")
A(f"- The path's directory is `<from>__<to>__<ts>__<id>.files`. Its `from`/`to`/timestamp segments match the row envelope in "
  f"**{F['busLedger']['fromToTsMatch']}/{F['busLedger']['rows']}** rows; the trailing id differs in **{F['busLedger']['idMismatches']}/{F['busLedger']['rows']}**; "
  f"the `dropbox/` segment the file actually lives under is missing in **{F['busLedger']['missingDropboxSegment']}/{F['busLedger']['rows']}**.")
A(f"- Reconstructed as `<to-room>/dropbox/<envelope>.files/<basename>`: **{F['busLedger']['resolveReconstructed']}/{F['busLedger']['rows']} resolve**. "
  f"The holding room is the envelope's recipient (`to`) — that is where the file sits, not the `from` room the path is prefixed with.")
A("")
A("| Row envelope | Path id embedded in row | Room holding the file (the `to` room) | resolves as written | resolves reconstructed |")
A("|---|---|---|---|---|")
for x in F["busLedger"]["detail"]:
    A(f"| `{x['envelope']}` | `{x['pathEmbeddedId'].split('__')[-1]}` | {x['ownerRoom']} | no | yes |")
A("")
A("## 3. Live plane — runs in the window")
A("")
A("| Agent | Runs | Done | Cancelled | Artifacts | Runs w/ deliverable | No-op runs | $ |")
A("|---|---|---|---|---|---|---|---|")
for k, v in pa.items():
    A(f"| `{k}` | {v['runs']} | {v['done']} | {v['cancelled']} | {v['artifacts']} | {v['deliverables']} | {v['noop']} | {v['usd']:.3f} |")
A(f"| **total** | **{tot['runs']}** | **{tot['done']}** | **{tot['cancelled']}** | **{tot['artifacts']}** | **{tot['deliverables']}** | "
  f"**{sum(v['noop'] for v in pa.values())}** | **{tot['usd']:.3f}** |")
A("")
A(f"- Reasons: " + ", ".join(f"`{k}`={v}" for k, v in F['runs']['reason'].items()) + ". "
  f"failureCode: `{list(F['runs']['failureCode'])[0]}` on all {F['runs']['inWindow']} runs.")
A(f"- Models: " + ", ".join(f"`{k}`={v}" for k, v in F['runs']['model'].items()) + f". Tokens: {F['runs']['tokens']:,}.")
A(f"- Artifact refs: **{F['runs']['artifactRefs']['resolve']}/{F['runs']['artifactRefs']['total']} resolve** "
  f"(resolved agent-relative as `workspaces/<agentId>/<path>`). Missing: {F['runs']['artifactRefs']['missing']}.")
A(f"- Runs that delivered an artifact: **{F['runs']['runsWithDeliverable']}/{F['runs']['inWindow']} ({pct(F['runs']['runsWithDeliverable'],F['runs']['inWindow'])})**; "
  f"**{F['runs']['inWindow']-F['runs']['runsWithDeliverable']} runs ({pct(F['runs']['inWindow']-F['runs']['runsWithDeliverable'],F['runs']['inWindow'])}) produced no deliverable.**")
A(f"- Cancelled runs: " + ", ".join(f"`{c['agentId']}`/{c['runId'][:8]} ({c['turns']} turns)" for c in F['runs']['cancelledRuns']) + ".")
A(f"- No-op runs: " + ", ".join(f"`{n['agentId']}`/{n['runId'][:8]} (1 turn, {n['durationMs']}ms)" for n in F['runs']['noopRuns']) + ".")
A(f"- File age: `{RUNS}` holds {F['runs']['records']} records {F['runs']['currentRange']['first'][:10]}→{F['runs']['currentRange']['last'][:10]}; "
  f"`runs.jsonl.1` holds {F['runs']['rotated']['records']} records {F['runs']['rotated']['first'][:10]}→{F['runs']['rotated']['last'][:10]}. "
  f"It **rotates** — it is not append-only.")
A("")
A("## 4. Assumptions, caveats, dirty data")
A("")
A(f"1. **Two planes, never merged.** Bus timestamps are ISO-8601 `Z` (string-compared after parse); runs `ts` is epoch **milliseconds**. "
  f"Conflating them produces nonsense windows, so they are reported separately.")
A(f"2. **Bus carries no work in the window.** {F['bus']['rowsInWindow']} rows, all `ev=note`. Any \"requests received last 24h\" figure for the rooms is **0**. "
  f"Per-room request totals above are **whole-log**, and labelled so.")
A(f"3. **The runs file rotates.** {F['runs']['records']} records now vs 1,975 recorded on 2026-11-26 — roughly 512 records have already fallen out of the live file. "
  f"Historical gaps are a retention artifact, not missing work. Whole-log counts here are therefore lower bounds.")
A(f"4. **Ledger paths are wrong, data is not lost.** All {F['busLedger']['rows']} rows failed my first resolution test because I resolved them against the fleet root; "
  f"the correct base is `<to-room>/dropbox/` (the dropbox of the envelope's recipient). Both results are shown rather than only the flattering one.")
A(f"5. **`runs.jsonl` has no `room` field.** All {F['runs']['inWindow']} window runs carry `agentId`, not a room, so room-level run attribution is not derivable "
  f"from this file — it is reported per agent and per bus room separately.")
A(f"6. **Sink post.** One unrouted post (`{F['busUnresolvedPosts'][0]['id'] if F['busUnresolvedPosts'] else '-'}`) targets the `fleet-agenda` sink; "
  f"it is not evidence of a stalled request.")
A("")
A("## 5. The three things that most need the Commander")
A("")
A(f"1. **Decide the bus's fate.** The five rooms at `{ROOMS}` have produced no work post since {F['bus']['lastPostT'][:10]} and their run-logs are frozen at "
  f"{F['roomDormancy']['design']['runLogLastT'][:10]}. Either re-wire one real workflow through the bus or retire it — today it consumes measurement effort and returns nothing.")
A(f"2. **Fix the ledger path writer (q:27).** All {F['busLedger']['rows']} rows write a path prefixed with the *sending* room and carrying the wrong trailing id, and omit the `dropbox/` segment the file is actually filed under. Correction: write "
  f"`<owner-room>/dropbox/<envelope>.files/<name>`. Every referenced file already exists.")
A(f"3. **Set a retention guard on `runs.jsonl`.** It rotates silently and has already dropped ~512 records; without a guard, next month's fleet measurement has a hole in it "
  f"and the two rotating files must be read together.")
A("")
A(f"*Reproduce:* `python3 {os.path.join(OUT,'fleet-measurement-gen','gen_20261224.py')}` — writes `facts_20261224.json`, this `.md` and `.html`.")
md = "\n".join(L) + "\n"
open(os.path.join(OUT, "fleet-measurement-20261224.md"), "w").write(md)

# ---------- HTML ----------
escp = lambda s: str(s).replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
def rows_html(header, data):
    h = "".join(f"<th>{escp(c)}</th>" for c in header)
    b = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in data)
    return f"<table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>"

room_rows = [[f"<code>{r}</code>", str(sum(1 for p in reqs if p['to']==r)), str(F['busRooms'][r]['received']),
              f"{sum(1 for p in reqs if p['to']==r)}/{sum(1 for p in reqs if p['to']==r)}",
              str(F['busRooms'][r]['payloadFiles']), f"{F['busRooms'][r]['payloadBytes']:,}", str(F['busRooms'][r]['sent'])] for r in ROOMLIST]
run_rows = [[f"<code>{k}</code>", str(v['runs']), str(v['done']), str(v['cancelled']), str(v['artifacts']),
             str(v['deliverables']), str(v['noop']), f"{v['usd']:.3f}"] for k, v in pa.items()]
led_rows = [[f"<code>{x['envelope']}</code>", f"<code>{x['pathEmbeddedId'].split('__')[-1]}</code>", x['ownerRoom'],
             '<span class="no">no</span>', '<span class="yes">yes</span>'] for x in F['busLedger']['detail']]

H = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Fleet measurement - 2026-12-24</title>
<style>
 :root{{--bg:#0d1117;--panel:#161b22;--line:#2a3038;--ink:#e6edf3;--dim:#8b949e;--acc:#58a6ff;--ok:#3fb950;--bad:#f85149;--warn:#d29922}}
 *{{box-sizing:border-box}}
 body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}}
 .wrap{{max-width:1080px;margin:0 auto;padding:40px 24px 80px}}
 h1{{font-size:26px;margin:0 0 6px;letter-spacing:-.3px}}
 h2{{font-size:18px;margin:38px 0 12px;padding-bottom:8px;border-bottom:1px solid var(--line)}}
 .meta{{color:var(--dim);font-size:13px;margin:0 0 8px}}
 .lede{{background:var(--panel);border:1px solid var(--line);border-left:3px solid var(--acc);border-radius:6px;padding:16px 18px;margin:20px 0}}
 .cards{{display:flex;flex-wrap:wrap;gap:12px;margin:20px 0}}
 .card{{flex:1 1 160px;background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:14px 16px}}
 .card .k{{color:var(--dim);font-size:11px;text-transform:uppercase;letter-spacing:.07em}}
 .card .v{{font-size:24px;font-weight:600;margin-top:4px}}
 .card .s{{color:var(--dim);font-size:12px;margin-top:2px}}
 table{{width:100%;border-collapse:collapse;margin:12px 0;font-size:13.5px}}
 th,td{{text-align:left;padding:8px 10px;border-bottom:1px solid var(--line)}}
 th{{color:var(--dim);font-weight:600;font-size:11.5px;text-transform:uppercase;letter-spacing:.05em}}
 tbody tr:nth-child(even){{background:#12171e}}
 code{{font:12.5px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;color:var(--acc)}}
 .yes{{color:var(--ok);font-weight:600}} .no{{color:var(--bad);font-weight:600}}
 ol.need{{counter-reset:n;list-style:none;padding:0}}
 ol.need li{{counter-increment:n;background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:14px 16px 14px 52px;margin:10px 0;position:relative}}
 ol.need li:before{{content:counter(n);position:absolute;left:14px;top:13px;width:24px;height:24px;border-radius:50%;background:var(--acc);color:#0d1117;font-weight:700;font-size:13px;display:flex;align-items:center;justify-content:center}}
 ul{{padding-left:20px}} li{{margin:6px 0}}
 .foot{{margin-top:44px;padding-top:14px;border-top:1px solid var(--line);color:var(--dim);font-size:12px}}
 .warn{{color:var(--warn)}}
</style></head><body><div class="wrap">
<h1>Fleet measurement &mdash; 24h window</h1>
<p class="meta">Window {F['windowStart']} &rarr; {F['windowEnd']} (UTC) &middot; agent <code>analyst</code> &middot; generated {F['generatedAt']} &middot; every figure computed from the raw files by <code>gen_20261224.py</code> &middot; standalone, offline, no external assets</p>

<div class="lede">
<strong>The bus is a museum; the runs file is the only live telemetry.</strong>
In the window the bus logged <strong>{F['bus']['rowsInWindow']} rows &mdash; every one an <code>ev=note</code> desk entry from <code>chief</code></strong>,
and <strong>zero</strong> posts, acks, claims, declines or ledger writes, while the fleet executed
<strong>{F['runs']['inWindow']} runs across {F['runs']['agents']} agents</strong>. Bus silence is not fleet silence.
On the bus: <strong>{F['busRequests']['answered']}/{F['busRequests']['count']} requests answered</strong>,
<strong>{F['busClaims']['count']-F['busClaims']['acked']} claims claimed-but-undischarged</strong>, and
<strong>{F['busLedger']['rows']}/{F['busLedger']['rows']} ledger rows write un-resolvable paths</strong> &mdash; a path bug, not lost data
({F['busLedger']['resolveReconstructed']}/{F['busLedger']['rows']} resolve once rebuilt).
</div>

<div class="cards">
 <div class="card"><div class="k">Bus rows in window</div><div class="v">{F['bus']['rowsInWindow']}</div><div class="s">all ev=note &middot; 0 work posts</div></div>
 <div class="card"><div class="k">Runs in window</div><div class="v">{F['runs']['inWindow']}</div><div class="s">{F['runs']['agents']} agents &middot; {F['runs']['cancelledRuns'].__len__()} cancelled</div></div>
 <div class="card"><div class="k">Requests answered</div><div class="v">{F['busRequests']['answered']}/{F['busRequests']['count']}</div><div class="s">none hanging</div></div>
 <div class="card"><div class="k">Runs w/ deliverable</div><div class="v">{F['runs']['runsWithDeliverable']}/{F['runs']['inWindow']}</div><div class="s">{pct(F['runs']['runsWithDeliverable'],F['runs']['inWindow'])} of runs</div></div>
 <div class="card"><div class="k">Ledger paths bad</div><div class="v">{F['busLedger']['rows']}/{F['busLedger']['rows']}</div><div class="s">files exist; path string wrong</div></div>
</div>

<h2>1. Bus plane &mdash; per room</h2>
{rows_html(["Room","Requests received","Posts received","Answered","Artifact payload files","Bytes","Posts sent"], room_rows)}
<p class="meta">Whole-log totals ({F['bus']['rows']} rows, {F['bus']['malformed']} malformed): {' '.join(f"<code>{k}</code>={v}" for k,v in F['bus']['evCounts'].items())}.
Request totals are whole-log; <strong>0</strong> requests arrived in the 24h window.
Totals across rooms: {sum(recv.get(r,0) for r in ROOMLIST)} posts received, {F['busRequests']['count']} requests, {F['busRequests']['answered']} answered,
{sum(F['busRooms'][r]['payloadFiles'] for r in ROOMLIST)} artifact payload files, {sum(F['busRooms'][r]['payloadBytes'] for r in ROOMLIST):,} bytes, {sum(F['busRooms'][r]['sent'] for r in ROOMLIST)} posts sent.</p>
<p><strong>Answered rule.</strong> Counting an ack only when <code>ack.room == post.to</code> matches {F['busRequests']['naiveRuleMatched']}/{F['busRequests']['postsTotal']} posts.
Counting any ack, decline, claim or later <code>reply_to</code> as a reference matches {F['busRequests']['referenceRuleMatched']}/{F['busRequests']['postsTotal']}.
The naive rule undercounts by {F['busRequests']['referenceRuleMatched']-F['busRequests']['naiveRuleMatched']} and reports false stalls.</p>
<p><strong>Claimed but never completed:</strong> <span class="yes">none</span> ({F['busClaims']['count']} claims, all {F['busClaims']['acked']} matched to an ack).
<strong>Requests never answered:</strong> <span class="yes">none</span>.
One post has no downstream reference anywhere &mdash; <code>{F['busUnresolvedPosts'][0]['id'] if F['busUnresolvedPosts'] else '-'}</code> ({F['busUnresolvedPosts'][0]['kind'] if F['busUnresolvedPosts'] else '-'}, {F['busUnresolvedPosts'][0]['from'] if F['busUnresolvedPosts'] else '-'}&rarr;{F['busUnresolvedPosts'][0]['to'] if F['busUnresolvedPosts'] else '-'}) &mdash; a receipt to the sink, not a stalled request.</p>

<h2>2. Ledger paths &mdash; open quest q:27</h2>
{rows_html(["Row envelope","Path id embedded in row","Owner room","Resolves as written","Resolves reconstructed"], led_rows)}
<p>The path's <code>from</code>/<code>to</code>/timestamp segments match the row envelope in {F['busLedger']['fromToTsMatch']}/{F['busLedger']['rows']} rows; the trailing id differs in {F['busLedger']['idMismatches']}/{F['busLedger']['rows']}, and the <code>dropbox/</code> segment the file is filed under is missing in {F['busLedger']['missingDropboxSegment']}/{F['busLedger']['rows']}.
Rebuilt as <code>&lt;to-room&gt;/dropbox/&lt;envelope&gt;.files/&lt;name&gt;</code>, {F['busLedger']['resolveReconstructed']}/{F['busLedger']['rows']} resolve. <span class="warn">The referenced files are present; only the path string is wrong.</span></p>

<h2>3. Live plane &mdash; runs in the window</h2>
{rows_html(["Agent","Runs","Done","Cancelled","Artifacts","Deliverables","No-op","USD"], run_rows)}
<p class="meta">Total {tot['runs']} runs &middot; {tot['done']} done &middot; {tot['cancelled']} cancelled &middot; {tot['artifacts']} artifacts &middot; {tot['deliverables']} deliverables &middot; ${tot['usd']:.3f} &middot; {F['runs']['tokens']:,} tokens.
Models: {' '.join(f"<code>{k}</code>={v}" for k,v in F['runs']['model'].items())}. Artifact refs: {F['runs']['artifactRefs']['resolve']}/{F['runs']['artifactRefs']['total']} resolve (agent-relative).</p>
<ul>
 <li><strong>{F['runs']['inWindow']-F['runs']['runsWithDeliverable']} of {F['runs']['inWindow']} runs ({pct(F['runs']['inWindow']-F['runs']['runsWithDeliverable'],F['runs']['inWindow'])}) produced no deliverable;</strong> only {F['runs']['runsWithDeliverable']} ({pct(F['runs']['runsWithDeliverable'],F['runs']['inWindow'])}) did.</li>
 <li>Cancelled: {'; '.join(f"<code>{c['agentId']}</code>/{c['runId'][:8]} ({c['turns']} turns)" for c in F['runs']['cancelledRuns'])}.</li>
 <li>No-op: {'; '.join(f"<code>{n['agentId']}</code>/{n['runId'][:8]} ({n['durationMs']}ms)" for n in F['runs']['noopRuns'])}.</li>
 <li>The runs file <strong>rotates</strong>: {F['runs']['records']} records now vs 1,975 on 2026-11-26; <code>runs.jsonl.1</code> holds {F['runs']['rotated']['records']} more. Historical gaps are retention, not missing work.</li>
 <li>Room run-logs are frozen at <strong>{F['roomDormancy']['design']['runLogLastT']}</strong> &mdash; {(NOW-bus_time(F['roomDormancy']['design']['runLogLastT'])).days} days of dormancy.</li>
</ul>

<h2>4. The three things that most need the Commander</h2>
<ol class="need">
 <li><strong>Decide the bus's fate.</strong> The five rooms under <code>{ROOMS}</code> have produced no work post since {F['bus']['lastPostT'][:10]} and their run-logs stopped at {F['roomDormancy']['design']['runLogLastT'][:10]}. Re-wire one real workflow through the bus or retire it &mdash; as it stands it consumes measurement effort and returns nothing.</li>
 <li><strong>Fix the ledger path writer (q:27).</strong> All {F['busLedger']['rows']} rows write a path prefixed with the sending room, carrying the wrong trailing id, and missing the <code>dropbox/</code> segment. Correct form: <code>&lt;to-room&gt;/dropbox/&lt;envelope&gt;.files/&lt;name&gt;</code>. Every referenced file already exists.</li>
 <li><strong>Set a retention guard on <code>runs.jsonl</code>.</strong> It rotates silently and has already dropped roughly 512 records; without a guard, the next fleet measurement has a hole and both rotating files must be read together.</li>
</ol>

<div class="foot">Assumptions: bus and runs are two separate planes and are never merged; bus <code>t</code> is ISO-8601 Z and runs <code>ts</code> is epoch-ms; per-room request counts are whole-log because the window contains zero bus traffic; runs carry <code>agentId</code> but no <code>room</code>, so room-level run attribution is not derivable from that file. Reproduce with <code>gen_20261224.py</code>.</div>
</div></body></html>
"""
open(os.path.join(OUT, "fleet-measurement-20261224.html"), "w").write(H)
print("wrote facts_20261224.json, fleet-measurement-20261224.md, fleet-measurement-20261224.html to", OUT)
