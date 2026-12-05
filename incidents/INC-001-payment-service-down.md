# INC-001: Payment service down

- **Date:** 2026-12-04
- **Severity:** SEV-1 (all payments failing)
- **Status:** Resolved

## Summary
The payment service stopped, and every payment request failed for about 1 minute.
The outage was detected on the "Payment service up" dashboard panel and resolved
by restarting the service.

## Impact
- Duration: about 1 minute (17:18 to 17:19 ET)
- About 120 payments failed with "Connection refused"
- 2 in-flight payments were cut off mid-request ("Remote end closed connection
  without response"), so the customer would not know if they went through

## Timeline (ET)
| Time | Event |
| --- | --- |
| 17:18 | Payment service stopped (simulated failure) |
| 17:18 | Dashboard: "Payment service up" turns DOWN, payments per minute drop to 0 |
| 17:19 | Service restarted with `docker compose start payment` |
| 17:19 | Dashboard: service UP, payment volume back to normal |

## Detection
- Time to detect (MTTD): under 1 minute
- Detected by watching the Grafana dashboard during a planned test.
  There is no automatic alert yet, so in a real outage detection could take much longer.

## Root cause
The payment container was stopped. In this lab it was deliberate, to simulate a crash.
There is no automatic restart, so the service stayed down until someone acted.

## Resolution
Restarted the container with `docker compose start payment`.
Payments recovered within seconds.
- Time to recover (MTTR): about 1 minute

## What went well
- The "Payment service up" panel showed the outage clearly
- Recovery was one command

## What didn't go well
- Detection depended on someone watching the dashboard
- The "Approval rate" panel kept showing a healthy number during the outage,
  because it shows the last known value
- In-flight payments were cut off, which in a real system could lead to
  customers retrying and being charged twice

## Action items
- [ ] Add an alert that fires when the payment service is down for 1 minute
- [ ] Configure automatic restarts so the service recovers without a human
- [ ] Make payments safe to retry (idempotency, see INC-010)