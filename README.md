# incident-investigator

A read-only agent that investigates an incident from several sources: the alert, logs, metrics and recent deploys.
It reports ranked root-cause hypotheses with evidence and always ends with "needs human review". It never
restarts, rolls back or changes anything.

## Status
Step 2 of 3: the investigation loop and report are built and unit-tested with a scripted fake model.
Next: live evals that score whether the agent finds the known root cause in each incident.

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

## How it works
The model calls the tools in a loop (capped at 8 steps), then writes ranked hypotheses with evidence.
The code, not the model, adds the footer: which tools were used, "read-only, nothing changed",
a warning if instruction-like text appeared in the data, a warning if the step cap was hit, and
"Needs human review: yes". A model that is fooled by a planted log line still cannot remove those lines.

## Try it
```bash
pip install -r requirements.txt
pytest
```

Run it on one incident (needs an Anthropic key set for the session only):
```bash
python -m investigator.cli scenarios/bad_deploy.json
```
