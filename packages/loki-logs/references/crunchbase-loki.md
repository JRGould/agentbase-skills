# Crunchbase Loki Reference

This reference captures Crunchbase-specific `logcli` context observed from shell history, active Loki queries, and prior Codex sessions on 2026-04-24. Refresh dated values when precision matters.

## Endpoints

- Production: `https://loki.prod.crunchbase.io`
- Staging: `https://loki.stage.crunchbase.io`
- Typical shell env:
  - `LOKI_PROD=https://loki.prod.crunchbase.io`
  - `LOKI_STAGE=https://loki.stage.crunchbase.io`
  - `LOKI_ADDR=$LOKI_PROD`

Use explicit per-command env assignment:

```bash
LOKI_ADDR="$LOKI_PROD" logcli labels --since=1h
LOKI_ADDR="$LOKI_STAGE" logcli labels --since=1h
```

## High-Value Labels

Most useful for app and gateway investigations:

- `crunchbase_com_service`: Crunchbase service label. Use first when available.
- `service_name`: Often mirrors service name; useful for `gateway` status aggregations.
- `namespace`: Kubernetes namespace, for example `client-app` or `gateway`.
- `container`: Container name, for example `clientapp` or `gateway`.
- `stream`: Usually `stdout` or `stderr`.
- `pod`: Full pod name.
- `pod_template_hash`: Deployment ReplicaSet hash. Useful for current deploy identification but changes often.
- `filename`, `job`: Loki/Kubernetes log source labels.
- `image_tag`, `image_name`: Present in the global label corpus, but not guaranteed on every app stream.
- `crunchbase_com_environment`, `crunchbase_com_promotion_stage`, `crunchbase_com_job`, `crunchbase_com_task`: Useful for workflow, job, or promotion logs.
- `argocd_argoproj_io_instance`, `app_kubernetes_io_name`, `app_kubernetes_io_instance`, `release`, `chart`: Useful when looking for deploy/controller metadata.

Useful discovery commands:

```bash
logcli labels --since=24h
logcli labels crunchbase_com_service --since=24h
logcli labels namespace --since=24h
logcli labels service_name --since=24h
logcli series --since=24h --analyze-labels '{crunchbase_com_service="clientapp"}'
```

Important: `logcli labels` accepts only an optional label name, not a stream selector. Use `series --analyze-labels '{...}'` to inspect labels for a selector.

## Common Streams

`clientapp` production stream shape observed 2026-04-24:

- Selector: `{crunchbase_com_service="clientapp"}`
- Namespace: `client-app`
- Container: `clientapp`
- Service name: `clientapp`
- Streams: `stdout`, `stderr`
- Prior observed prod `pod_template_hash`: `5bcb7c6c97`; refresh before depending on it.

`clientapp` staging sample observed 2026-04-24:

- Selector: `{crunchbase_com_service="clientapp"}`
- Namespace: `client-app`
- Container: `clientapp`
- Service name: `clientapp`
- Example `pod_template_hash`: `654d96f898`; refresh before depending on it.

`gateway` production sample observed 2026-04-24:

- Preferred selectors: `{crunchbase_com_service="gateway"}` or `{service_name="gateway", stream="stdout"}`
- Namespace: `gateway`
- Container: `gateway`
- Service name: `gateway`
- JSON fields commonly present after `| json`: `time`, `remote_addr`, `real_ip`, `request`, `request_method`, `host`, `http_referrer`, `request_id`, `status`, `request_time`, `body_bytes_sent`, `internal_request`, `service`, `http_user_agent`.

`clientapp` JSON fields commonly present after `| json`:

- `timestamp`, `level`, `message`, `pid`, `meta`, `responseTime`
- Readiness logs include nested request/response metadata such as request URL, method, headers, and response status code.

## Service Names

High-signal services for client app and web/API investigations:

- `clientapp`
- `gateway`
- `gateway-api`
- `gateway-api-private`
- `gateway-private`
- `gateway-static`
- `gateway-oauth`
- `gateway-partner`
- `gateway-zapier`
- `pageapp`
- `admin-app`
- `authservice`
- `entityservice`
- `listservice`
- `contact-service`
- `crmservice`
- `cardservice`
- `workflowservice`
- `metadataservice`
- `homepageservice`
- `notification-service-v2`
- `mcp-service`
- `data-gen-ai-service-rest-api`

Production `crunchbase_com_service` values observed over 24h on 2026-04-24:

```text
admin-app
analyticseventconsumer
analyticseventservice
apicast
authservice
authservice-consumers
burrow
burrowdatadog
burrowdatadogcollector
cardservice
cardserviceexport
clientapp
community-data
contact-service
crmservice
crmserviceconsumers
crmservicewebhookconsumer
data-gen-ai-service-batch-request-consumer
data-gen-ai-service-core-service-consumer
data-gen-ai-service-rest-api
data-gen-ai-service-smart-queue-batch-file-ingest
data-gen-ai-service-smart-queue-budget-consumer
data-gen-ai-service-smart-queue-consumer
data-gen-ai-service-smart-queue-vector-db-consumer
data-gen-ai-service-vectordb-consumer
data-mrr-movements-datamrrslackbot
data-scout-api-server
data-scout-searxng
data-sec-ingest-consumer
databuiltwithbuilder
databuiltwithformatter
datadetectadhocspam
datadiffbot
datanewsapi
datanewsbot
datanewsnotifier
dataspammoderationservice
dataspammoderationwebserver
disambiguation-service
disambiguation-service-consumer
disambiguation-service-lightgbm-inference
entityservice
entityservice-flush-transaction-log
entityservice-lazy-validation
entityserviceconsumer
example-service
example-subrepo-service
expert-service
gateway
gateway-api
gateway-api-private
gateway-mcp
gateway-oauth
gateway-partner
gateway-private
gateway-static
gateway-zapier
homepageservice
integration-tests
jenkins-pipeline-test
listservice
listserviceconsumers
matchingreportconsumer
mcp-service
metadataservice
notification-service-v2
pageapp
rabbitmq
recommendation-list-usage-consumer
recommendation-service
salesengagementservice
streamingetl-builder
streamingetl-sink
streamingetlservice
strimzi-schema-registry-2
workflowservice
workflowservice-acquisition-consumer
workflowservice-data-quality-consumer
workflowservice-disambiguation-results-consumer
workflowservice-entityservice-errors-consumer
workflowservice-funding-round-consumer
worlddatadog
zookeeper
data-vendor-orgs-disambiguation-consumer
data-vendor-orgs-workflow-ingestion-consumer
ipqweryserver
sifteryserver
```

Staging `crunchbase_com_service` values observed over 24h on 2026-04-24:

```text
admin-app
analyticseventconsumer
analyticseventservice
apicast
authservice
authservice-consumers
burrow
burrowdatadog
burrowdatadogcollector
cardservice
cardserviceexport
clientapp
community-data
community-data-postgres
contact-service
contact-service-consumer
contact-service-redis
crmservice
crmserviceconsumers
data-gen-ai-service-batch-request-consumer
data-gen-ai-service-core-service-consumer
data-gen-ai-service-pg-vector
data-gen-ai-service-redis
data-gen-ai-service-rest-api
data-gen-ai-service-smart-queue-batch-file-ingest
data-gen-ai-service-smart-queue-budget-consumer
data-gen-ai-service-smart-queue-consumer
data-gen-ai-service-smart-queue-vector-db-consumer
data-gen-ai-service-vectordb-consumer
data-scout-searxng
data-sec-ingest-consumer
datanewsapi
datanewsbot
dataspammoderationservice
disambiguation-service
disambiguation-service-consumer
disambiguation-service-lightgbm-inference
entityservice
entityservice-flush-transaction-log
entityservice-lazy-validation
entityserviceconsumer
example-service
example-subrepo-service
expert-service
gateway
gateway-api
gateway-api-private
gateway-mcp
gateway-oauth
gateway-partner
gateway-private
gateway-static
gateway-zapier
hedwig-agent
hedwig-completion-poller
hedwig-mcp-server
homepageservice
integration-tests
jenkins-pipeline-test
listservice
listserviceconsumers
matchingreportconsumer
mcp-service
metadataservice
ml-inference-service
ml-inference-service-batch-jobs-consumer
ml-inference-service-redis
notification-service-v2
pageapp
rabbitmq
recommendation-list-usage-consumer
recommendation-service
recommendation-service-dataseed
recommendation-simco-feedback-consumer
recommendationservice-redis
redis
salesengagementservice
schemaregistry
streamingetl-builder
streamingetl-sink
streamingetlservice
strimzi-schema-registry
strimzi-schema-registry-2
workflowservice
workflowservice-background-worker
workflowservice-data-quality-consumer
workflowservice-disambiguation-results-consumer
worlddatadog
zookeeper
data-scout-api-server
data-scout-consumer
databuiltwithbuilder
databuiltwithformatter
datadetectadhocspam
datadiffbot
enterprisesyncservice
workflowservice-acquisition-consumer
workflowservice-funding-round-consumer
```

## Query Recipes

Recent clientapp errors:

```bash
LOKI_ADDR="$LOKI_PROD" logcli query --since=30m --limit=100 --timezone=UTC --output=raw '{crunchbase_com_service="clientapp"} |= "error"'
```

Recent gateway route logs:

```bash
LOKI_ADDR="$LOKI_PROD" logcli query --since=30m --limit=50 --timezone=UTC --output=raw '{service_name="gateway", stream="stdout"} |= "/v4/cb/billing/data_api_keys"'
```

Gateway status counts for a route over an hour ending at an exact time:

```bash
LOKI_ADDR="$LOKI_PROD" logcli instant-query --timezone=UTC --now='2026-04-24T17:59:37Z' 'sum by (status) (count_over_time({service_name="gateway", stream="stdout"} |= "/v4/cb/billing/data_api_keys" | json | __error__="" [1h]))'
```

Gateway status counts filtered to public web host and request pattern:

```bash
LOKI_ADDR="$LOKI_PROD" logcli instant-query --timezone=UTC --now='2026-04-24T17:59:37Z' 'sum by (status) (count_over_time({namespace="gateway"} |= "/v4/cb/billing/data_api_keys" | json | host="www.crunchbase.com" | request=~"GET /v4/cb/billing/data_api_keys.*" [1h]))'
```

Find API-management related gateway traffic:

```bash
LOKI_ADDR="$LOKI_PROD" logcli query --timezone=UTC --from='2026-04-24T15:59:37Z' --to='2026-04-24T17:59:37Z' --limit=100 --output=raw '{namespace="gateway"} | json | host="www.crunchbase.com" | request=~".*api-management.*"'
```

Find referrer traffic from API-management dashboard:

```bash
LOKI_ADDR="$LOKI_PROD" logcli instant-query --timezone=UTC --now='2026-04-24T17:59:37Z' 'sum by (status) (count_over_time({namespace="gateway"} | json | host="www.crunchbase.com" | http_referrer=~".*api-management/dashboard.*" [1h]))'
```

Find current clientapp deploy hints. The common labels in default output can reveal `pod_template_hash`:

```bash
LOKI_ADDR="$LOKI_PROD" logcli query --since=24h --limit=50 --timezone=UTC --output=raw '{crunchbase_com_service="clientapp"} |= "sha"'
```

Then inspect streams for a specific hash, keeping windows small to avoid 504s:

```bash
LOKI_ADDR="$LOKI_PROD" logcli query --since=3h --forward --limit=5 --timezone=UTC --output=jsonl '{crunchbase_com_service="clientapp", pod_template_hash="5bcb7c6c97"}'
```

## Timeout Handling

Avoid retrying broad queries unchanged after a 504. Use one or more of:

- Add a text filter before `| json`.
- Reduce `--since`, or replace a long range with `--from` and `--to`.
- Switch a range metric query to multiple `instant-query` buckets.
- Use `--limit` for logs and inspect common labels before expanding.
- Avoid broad selectors like `{}` and `{namespace=~".+"}` unless discovery requires them.

Known timeout-prone patterns from prior sessions:

```bash
logcli query --since=7d --forward --limit=5 --timezone=UTC --output=jsonl '{crunchbase_com_service="clientapp", pod_template_hash="..."}'
logcli instant-query --now='...' 'sum by (status) (count_over_time({service_name="gateway", stream="stdout"} |= "..." | json | __error__="" [6h57m]))'
```

Prefer smaller buckets:

```bash
logcli instant-query --now='2026-04-24T10:30:00-07:00' --timezone=UTC 'sum by (status) (count_over_time({service_name="gateway", stream="stdout"} |= "billing/data_api_keys" | json | __error__="" [30m]))'
```

## Context-Heavy Investigations

For broad log searches, run collection and aggregation in a subagent and keep the main thread lean:

- Spawn the subagent with a cheaper capable model override. Default to `gpt-5.4` for bounded Loki querying/summarization when the main thread is on `gpt-5.5`; use `gpt-5.4-mini` only for simple discovery/counting/CSV or SVG preparation.
- Write raw results to `/tmp/loki-<topic>.json`, `/tmp/loki-<topic>.jsonl`, or `/tmp/loki-<topic>.csv`.
- Use `jq`, `python3`, or shell tools to produce reduced files such as `/tmp/loki-<topic>-summary.txt` and `/tmp/loki-<topic>-graph.csv`.
- Bring back only the exact command, time window, counts, anomalies, representative examples, and artifact paths.
- Keep final user-facing judgment in the main thread unless the user asks otherwise.
- If subagents are unavailable in the current environment, ask before doing substantial log work locally.

Subagent handoff template:

```text
Use $loki-logs at /Users/jeff/.codex/skills/loki-logs to query [prod/stage] Loki for [question].
Use a cheaper capable model override for this subagent.
Use this window: [from/to or since].
Keep raw output in /tmp/loki-[topic].json or .csv.
Return only: commands run, artifact paths, counts by bucket/series, anomalies, and caveats.
Do not paste raw logs unless there are fewer than 20 lines.
```

## Graph Presentation

Use generated graphs when the user asks for a trend, when there are 3+ time buckets, or when comparing multiple status/error series. Prefer SVG output from the bundled script because it has no Python package dependency and renders cleanly in chat.

Expected CSV shape:

```csv
bucket,series,value
09:00-10:00,200,40
09:00-10:00,403,2934
10:00-10:30,200,259
10:00-10:30,403,1177
10:30-11:00,200,1007
10:30-11:00,403,123
```

Render a line chart with annotations:

```bash
python3 /Users/jeff/.codex/skills/loki-logs/scripts/plot_logcli_csv.py /tmp/loki-status.csv /tmp/loki-status.svg --kind line --title "Gateway status trend" --x-label "Bucket (PT)" --y-label "Requests" --annotate "10:30-11:00=403s drop" --annotate "11:00-12:00=200s dominate"
```

Render a stacked bar chart:

```bash
python3 /Users/jeff/.codex/skills/loki-logs/scripts/plot_logcli_csv.py /tmp/loki-status.csv /tmp/loki-status.svg --kind stacked-bar --title "Gateway status by bucket"
```

Then include it in the answer:

```markdown
![Gateway status trend](/tmp/loki-status.svg)
```

Still include a short table of the most important numbers when precise values matter. The graph should make the pattern easy to see; the table should preserve exact counts.

Before presenting any graph, inspect the data and call out significant changes or anomalies:

- Crossovers: one status, error class, or service becoming larger than another.
- Spikes/drops: largest absolute change and largest percentage change where the baseline is non-trivial.
- Rare statuses: unexpected `4xx`/`5xx`, singletons such as one `201`, or new statuses after a deploy.
- Shape changes near deploy/merge windows.
- Missing or partial buckets, especially the current hour.

Use SVG annotations for the one to three most important points. Put the rest in a concise "Notable changes" paragraph or bullets.
