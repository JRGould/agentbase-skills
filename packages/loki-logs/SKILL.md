---
name: loki-logs
description: Use Crunchbase Loki logs through `logcli` for production or staging investigations, using a subagent workflow for log collection and aggregation. Trigger when Codex needs to inspect service logs, discover Loki labels or service names, compare before/after deploy behavior, count gateway status codes, visualize log metrics, find errors by route/request id/referrer, inspect clientapp deploy/runtime logs, or translate a log question into efficient LogQL queries.
---

# Loki Logs

## Workflow

1. Confirm `logcli` exists with `command -v logcli`. If it is missing, state that `logcli` is required before continuing.
2. Choose the Loki endpoint explicitly:
   - Production: `LOKI_ADDR="${LOKI_PROD:-https://loki.prod.crunchbase.io}"`
   - Staging: `LOKI_ADDR="${LOKI_STAGE:-https://loki.stage.crunchbase.io}"`
   - The user's shell usually sets `LOKI_ADDR=$LOKI_PROD`, but do not rely on that when the request says staging.
3. Read `references/crunchbase-loki.md` when you need known labels, service names, field names, or examples. Treat dated label/service lists as a starting point and refresh when exact current values matter.
4. Start narrow: use a short `--since`, a specific selector, `--limit`, and a text filter (`|= "..."`) before broadening.
5. Prefer UTC output with `--timezone=UTC` when reporting exact event times. Convert to the user's requested timezone in the answer.
6. Summarize findings with the exact selector, time window, endpoint, and whether the result came from prod or stage.
7. When the result is a trend, before/after comparison, or multi-series metric, prefer a generated graph plus a small table over an ASCII-only chart.

## Context Management and Delegation

- Run Loki log collection, broad search, and bucketed aggregation in a subagent by default. Treat invocation of this skill as opting into that workflow.
- Keep the main thread responsible for scoping the question, choosing the initial selector/window, reviewing the subagent summary, and producing the final user-facing answer.
- If the environment cannot spawn a subagent, ask before running substantial log work locally. Tiny checks such as `command -v logcli`, reading this skill, or rendering an already-prepared CSV are fine in the main thread.
- Keep the subagent handoff narrow: environment, exact query goal, time window, output files expected, and summary format.
- Instruct the subagent to save raw JSON/CSV/log output to `/tmp` and return only summaries, counts, representative lines, graph artifact paths, anomalies, exact commands, and caveats.
- Always spawn the Loki subagent with a cheaper capable model override. Prefer `gpt-5.4` for bounded log querying, aggregation, and summarization when the main thread is on `gpt-5.5`. If the main thread is already on `gpt-5.4` or cheaper, use the cheapest available model that can still handle the requested log task, such as `gpt-5.4-mini` for simple discovery, counting, and CSV/SVG preparation. If no cheaper capable model override is available, state that limitation before continuing.

## Core Commands

List label names and service values:

```bash
LOKI_ADDR="$LOKI_PROD" logcli labels --since=24h
LOKI_ADDR="$LOKI_PROD" logcli labels crunchbase_com_service --since=24h
LOKI_ADDR="$LOKI_STAGE" logcli labels crunchbase_com_service --since=24h
```

Analyze labels for a stream selector. Use this instead of trying to pass a selector to `logcli labels`, because `labels` does not accept matchers:

```bash
LOKI_ADDR="$LOKI_PROD" logcli series --since=24h --analyze-labels '{crunchbase_com_service="clientapp"}'
```

Fetch recent logs:

```bash
LOKI_ADDR="$LOKI_PROD" logcli query --since=30m --limit=50 --timezone=UTC --output=raw '{crunchbase_com_service="clientapp"} |= "error"'
LOKI_ADDR="$LOKI_STAGE" logcli query --since=30m --limit=50 --timezone=UTC --output=raw '{crunchbase_com_service="clientapp"}'
```

Count gateway statuses for a route or substring:

```bash
LOKI_ADDR="$LOKI_PROD" logcli instant-query --timezone=UTC --now='2026-04-24T17:59:37Z' 'sum by (status) (count_over_time({service_name="gateway", stream="stdout"} |= "/v4/cb/billing/data_api_keys" | json | __error__="" [1h]))'
```

Compare a before/after deployment window by running the same `instant-query` at the end of each window. If a wide range query times out, split it into hourly or 30-minute `instant-query` buckets rather than retrying the same broad query.

## Presenting Graphs

- Use a normal table for one or two buckets. Use a generated graph for 3+ buckets, time trends, before/after comparisons, or multiple status/error series.
- Prefer `scripts/plot_logcli_csv.py` for chat-friendly SVG graphs. It takes a CSV with columns `bucket,series,value` and writes an SVG that can be embedded with a Markdown image tag using an absolute path.
- Annotate significant changes directly on the graph when practical. Use `--annotate "BUCKET=LABEL"` for crossovers, spikes, sharp drops, rare status codes, deploy windows, or other events that explain the shape.
- Keep ASCII bars as a fallback only when the user explicitly wants terminal output or the environment cannot render images.
- Pair every graph with the exact query/window and a concise interpretation. Always add a short "Notable changes" callout in text, even when the SVG is annotated.

Example:

```bash
python3 /Users/jeff/.codex/skills/loki-logs/scripts/plot_logcli_csv.py /tmp/loki-status.csv /tmp/loki-status.svg --kind line --title "Gateway status trend" --annotate "11:00-12:00=200s overtake 403s"
```

## Query Heuristics

- Prefer selectors like `{crunchbase_com_service="clientapp"}`, `{service_name="gateway", stream="stdout"}`, or `{namespace="gateway"}` over `{namespace=~".+"}`.
- Add text filters before JSON parsing when possible: `{service_name="gateway"} |= "/path" | json`.
- Add `| __error__=""` after `| json` for metrics queries so parse failures do not pollute counts.
- Use `--output=raw` for readable log lines and default output when common/excluded labels are useful.
- Use `instant-query` for a single metric value at a point in time. Use `query --step=...` only when you need a graph-like range.
- Keep long windows bounded with `--from` and `--to`; include timezone offsets in user-facing times.
- Check for stuck or expensive local queries with `ps -axo pid,command | rg 'logcli (query|instant-query)'` and stop only the process you started if needed.

## References

- `references/crunchbase-loki.md`: endpoints, common labels, service names observed in prod/stage, known stream shapes, and proven query recipes.
- `scripts/plot_logcli_csv.py`: dependency-free SVG chart generator for bucketed Loki metrics.
