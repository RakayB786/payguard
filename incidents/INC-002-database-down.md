# INC-002: Database down

- **Date:** 2026-12-10
- **Severity:** SEV-1 (all payments failing)
- **Status:** Resolved

## Summary
The PostgreSQL database stopped. The payment service stayed running, but every
payment failed with response code 96 (HTTP 503) for about 3 minutes.
The service health check and the "Payment Service UP" dashboard panel kept
reporting healthy during the whole outage.

## Impact
- Duration: about 3 minutes (21:22 to 21:25 ET)
- About 300 payments failed with response code 96 ("System error, please retry")
- Failed payments were not saved in the transactions table, so there is no
  database record of which transactions failed

## Timeline (ET)
| Time | Event |
| --- | --- |
| 21:22 | Database stopped (simulated failure) |
| 21:22 | Load generator shows HTTP 503 on every payment |
| 21:22 | ERROR line appears on "Payments per minute"; APPROVED and DECLINED drop to 0 |
| 21:23 | `/health` returns `{"status":"UP"}`; "Payment Service UP" panel still green |
| 21:23 | Payment logs show `POST /payments 503` while `GET /metrics 200 OK` |
| 21:23 | Root cause found with `docker compose ps -a` (db Exited) |
| 21:24 | Database restarted with `docker compose start db` |
| 21:25 | Database healthy; payments recovered with no restart of the payment service |

## Detection
- Time to detect (MTTD): under 1 minute
- Detected from load generator errors and the "Payments per minute" panel
  during a planned test.
- The health check and the "Payment Service UP" panel both reported healthy.
  A team relying on them would not have noticed the outage.

## Root cause
The database container was stopped. In this lab it was deliberate.
The payment service health check only confirms the process is alive and never
checks the database. The UP panel is based on Prometheus reaching `/metrics`,
which kept working, so it also stayed green.

## Resolution
Restarted the database with `docker compose start db`. The payment service
reconnected on the next request because it opens a new connection for each payment.
- Time to recover (MTTR): about 3 minutes

## What went well
- The service failed gracefully with a clear code 96 instead of crashing
- Recovery was automatic once the database was back
- No stored data was lost, thanks to the pgdata volume
- "Payments per minute" and "Approval rate %" showed the problem clearly

## What didn't go well
- Shallow health check reported UP during a full outage
- "Payment Service UP" panel stayed green the whole time
- Failed payments left no record in the database (audit gap)
- Still no automatic alerting, so detection depended on someone watching

## Action items
- [ ] Make /health check the database too (deep health check)
- [ ] Add an alert on payment error rate, not just service up/down
- [ ] Record failed payments so there is an audit trail
- [ ] Carry over from INC-001: add alerting and automatic restarts