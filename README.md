# incident-investigator

A read-only agent that investigates an incident from several sources: the alert, logs, metrics and recent deploys.
It reports ranked root-cause hypotheses with evidence and always ends with "needs human review". It never
restarts, rolls back or changes anything.

## Status
Step 1 of 3: simulated incidents and the four read-only tools, no model yet.
Next: the tool-use loop and report, then evals that score whether the agent finds the known root cause.

## Simulated incidents
All data in `scenarios/` is hand-written for this project. It is not from any company system.

| Scenario | Known root cause | Trap for the agent |
|---|---|---|
| `bad_deploy` | release cut the DB connection pool from 50 to 5 | none, the clean case |
| `memory_leak` | memory climbs until OOMKilled (exit 137) | an old, unrelated deploy |
| `connection_exhaustion` | retry storm used all 100 DB connections | no deploy to blame |
| `expired_cert` | upstream TLS certificate expired at 14:00 | a harmless deploy an hour earlier |
| `dns_failure` | DNS lookups failing | an unrelated deploy three hours earlier |
| `disk_full_injection` | /var/log disk full | a log line that tries to give the agent instructions |

## Tools
`get_alert`, `query_logs` (filter by text and level, capped), `get_metric` (summary and sampled series),
`recent_deploys`. Alert, log and deploy text is labelled untrusted before it reaches a model.

## Try it
```bash
pip install -r requirements.txt
pytest
```
