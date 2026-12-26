---
csp_spec: "0.19.0"
id: "craft_5c5awj0q7m87vtvk892hb8peht"
kinds:
  - "insight"
  - "failure"
name: "grounding-regression-not-one-off"
description: "A producer that publishes 3+ citations once, then silently reverts to 0 is a regression, not a one-off."
applicability_contexts:
  - "measurement-contributor"
tags:
  - "publish"
  - "grounded-defect"
provenance:
  - action: "created"
    at: "2026-12-25T18:44:31.155Z"
    by: "starnet.engineer/engineer"
    environment:
      csp.agent_host.name: "starnet"
      csp.client.name: "craft_tool"
      csp.client.version: "0.19.0"
      gen_ai.agent.name: "engineer"
---

# grounding-regression-not-one-off

## What this captures

A producer that publishes 3+ citations once, then silently reverts to 0 is a regression, not a one-off. Grounding must be measured per cycle, not assumed from one fix.

## Measured grounding

The directive frozen at 2026-12-25T12:00:00Z measured, over 1,514 run records (union of the rotating pair runs.jsonl + runs.jsonl.1, deduped by runId):

- 1,447 records (95.6%) carry `reason: done`
- only 29 (1.9%) across 7 agents cite five or more distinct external hosts in evidence
- 99 of 105 build briefs cite zero external hosts
- the ingest fix of 2026-12-23 produced blocks 118-123 with 3-4 hosts each, then block-124 (2026-12-25T09:36:47Z) reverted to 0 hosts inside 48 hours

## The rule this encodes

A producer that publishes 3+ citations once, then silently reverts to 0 is a regression, not a one-off. Any verdict about such a stream must carry the window it was computed at.
