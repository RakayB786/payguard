# INC-003: Slow database (table lock)

- **Date:** 2026-12-15
- **Severity:** SEV-2 (payments slow, none failing)
- **Status:** Resolved

## Summary
A repeating transaction locked the `merchants` table for 3 seconds at a time.
Every payment needs to read that table, so each one waited in line for the lock.
Payments kept succeeding, but p95 latency rose from about 45 ms to about 4.8 seconds
and throughput dropped by about 75%. The health check, the health panel and the
error rate alert all reported healthy for the whole incident.

## Impact
- Duration: about 17 minutes (11:21 to 11:38 ET), longer than planned because the
  test loop did not stop on Ctrl + C
- p95 latency: about 45 ms before, about 4.8 s during (Prometheus histogram estimate)
- Payments per minute: about 60 before, about 15 during
- No payments failed and no data was lost

## Timeline (ET)
| Time | Event |
| --- | --- |
| 11:21 | Lock loop started on `merchants` (simulated batch job holding a lock) |
| 11:22 | p95 latency spike noticed on the dashboard; payments per minute drop |
| 11:22 | `/health` returns 200 OK, `"database":"UP"`; health panel green |
| 11:23 | Ctrl + C pressed, but the `while true` loop kept running |
| 11:24 | `/health` still 200 OK; approval rate normal; error rate alert Normal |
| ~11:36 | Latency alert created; it fired, but the threshold had been saved as 0 |
| 11:38 | Lock loop killed by closing its Terminal tab |
| 11:40 | Second test started with a loop that stops on Ctrl + C |
| 11:46 | Second loop stopped with a single Ctrl + C |
| ~11:47 | Latency back to normal |
| 11:49 | `pg_stat_activity` shows no lock queries left (0 rows) |
| 11:52 | Alert detail page shows threshold "Is above 0", so it fires on any traffic |
| ~11:55 | Threshold corrected to 500 ms; alert returns to Normal |
| 12:01 | Verification test: lock loop started |
| 12:02 | Latency alert Firing; error rate alert stays Normal |
| 12:03 | Loop stopped with Ctrl + C; latency alert back to Normal |

## Detection
- During the incident: detected by a person watching the latency panel, about 1 minute in
- After the fix: the latency alert fired within about 1 to 2 minutes (verified at 12:01 to 12:02)
- Health check, health panel and error rate alert never fired. This incident type is
  invisible to up/down and error checks; only latency shows it.

## Root cause
A long-running transaction held an `ACCESS EXCLUSIVE` lock on the `merchants` table.
Payment requests read that table to check the merchant, so they queued behind the lock.
The deep health check runs `SELECT 1`, which does not touch `merchants`, so it kept passing.
In this lab the lock was deliberate.

Contributing factors:
- No alert on latency, only on errors
- The fault injection loop (`while true`) had no reliable way to stop
- The first version of the latency alert was saved with a threshold of 0

## Resolution
Stopped the transaction that was holding the lock. Payments recovered on their own,
with no restart needed. Confirmed with `pg_stat_activity` that no lock queries remained.
- Time to recover once the lock was released: about 1 minute

## What went well
- No payments failed; the service waited instead of erroring
- The latency panel made the problem obvious within a minute
- `pg_stat_activity` quickly showed whether the lock was still active
- Each alert did its own job: latency fired, error rate stayed quiet

## What didn't go well
- Every up/down signal said "healthy" while customers waited 100x longer than normal
- The test loop could not be stopped with Ctrl + C, which stretched a planned
  2-minute test to 17 minutes
- The alert was trusted from its red color before its threshold was checked;
  the misconfiguration was found only by opening the rule

## Lessons
- Watch latency, not just availability and errors
- Fault injection tools need a reliable kill switch before they are run
- Verify an alert's actual settings and test it both ways (fires and clears)

## Action items
- [x] Add an alert on p95 latency above 500 ms for 1 minute
- [x] Use a fault injection loop that stops on Ctrl + C
- [x] Correct the alert threshold and verify it with a real test
- [ ] Set a database `lock_timeout` so payments fail fast instead of waiting indefinitely
- [ ] Add a dashboard panel for database locks and long-running queries
- [ ] Define a latency SLO (for example, 99% of payments under 300 ms)