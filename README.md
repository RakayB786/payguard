# PayGuard: a payment reliability lab

[![CI](https://github.com/RakayB786/payguard/actions/workflows/ci.yml/badge.svg)](https://github.com/RakayB786/payguard/actions/workflows/ci.yml)

PayGuard is a mock card payment service that I run, monitor and break on purpose
to practice site reliability engineering end to end. It is built around the kinds
of incidents that happen in real payment systems: services crashing, databases
going down, and databases getting slow while every health check still says "healthy".

All data is made up. No real payments are processed.

## Demo

[![Watch the PayGuard demo](https://img.youtube.com/vi/M9j-qKzJ62Q/hqdefault.jpg)](https://youtu.be/M9j-qKzJ62Q)

▶️ [Watch the 5-minute demo](https://youtu.be/M9j-qKzJ62Q): I take the database down on purpose, then show the health check, dashboard and alert catching it, and the service recovering on its own.

## What it does

A payment request comes in, the service checks the merchant and some basic fraud
rules, saves the result to PostgreSQL, and answers with a card industry style
response code:

| Code | Meaning |
| --- | --- |
| `00` | Approved |
| `03` | Unknown or inactive merchant |
| `13` | Invalid amount |
| `59` | Flagged by fraud check (amount above 10,000) |
| `96` | System error, please retry (database unavailable) |

## Architecture

```mermaid
flowchart LR
    loadgen["Load generator<br/>tools/loadgen.py"] -->|POST /payments| payment

    subgraph compose["Docker Compose"]
        payment["payment<br/>FastAPI service<br/>:8000"]
        db[("db<br/>PostgreSQL")]
        prometheus["prometheus<br/>metrics store<br/>:9090"]
        grafana["grafana<br/>dashboard and alerts<br/>:3000"]
    end

    payment -->|reads merchants, saves transactions| db
    prometheus -->|scrapes /metrics every 5s| payment
    grafana -->|queries metrics| prometheus
```


Four services run together with Docker Compose:

- **payment**: Python and FastAPI service that authorizes payments
- **db**: PostgreSQL, stores merchants and every transaction
- **prometheus**: collects metrics from the payment service every 5 seconds
- **grafana**: dashboard and alerting

A load generator (`tools/loadgen.py`) sends steady fake traffic, so the dashboards
and alerts behave like a real system.

## Reliability features

- **Deep health check:** `/health` runs a real query against the database and returns
  `503` when the database is unreachable, instead of always saying "UP"
- **Metrics:** payment counts by status and response code, payment latency
  histogram, and a `payguard_db_up` dependency metric
- **Dashboard:** payments per minute, approval rate, p95 latency, and a health
  panel that is only green when both the app and the database are up
- **Alerts** (Grafana, exported in `monitoring/payguard-alerts.yaml`):
  - Payment error rate above 5% for 30 seconds. Treats missing data as an alert,
    so it also fires when the whole service is down
  - Payment p95 latency above 500 ms for 1 minute, for slowdowns where nothing fails
- **Automatic restarts:** the payment service uses `restart: unless-stopped`,
  so a crash recovers in seconds without a human
  - **CI pipeline:** GitHub Actions runs 8 automated tests on every push, then builds the Docker image only if they pass

## Incidents

Each incident was simulated on purpose, then written up as a blameless postmortem
with a timeline, detection and recovery times, root cause and action items.

| Incident | What happened | What it led to |
| --- | --- | --- |
| [INC-001](incidents/INC-001-payment-service-down.md) | Payment service down, stayed down until restarted by hand | Automatic restarts, alerting |
| [INC-002](incidents/INC-002-database-down.md) | Database down, but the health check and dashboard reported healthy | Deep health check, error rate alert |
| [INC-003](incidents/INC-003-slow-database.md) | Table lock made every payment slow; nothing failed, every up/down check passed | Latency alert |

## Run it locally

You need Docker Desktop, Git and Python 3.

```bash
git clone https://github.com/RakayB786/payguard.git
cd payguard
docker compose up -d
```

Send some traffic (in a second Terminal tab):

```bash
python3 tools/loadgen.py
```

Try a single payment:

```bash
curl -X POST http://localhost:8000/payments \
  -H "Content-Type: application/json" \
  -d '{"merchant_id": "M1001", "transaction_id": "TEST001", "amount": 42.50}'
```

| What | Where |
| --- | --- |
| Payment service health | http://localhost:8000/health |
| Payment service metrics | http://localhost:8000/metrics |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3000 |

Grafana does not load the dashboard and alerts automatically yet. To set them up:
add a Prometheus data source with the URL `http://prometheus:9090`, then import
`monitoring/payguard-overview.json` as a dashboard. The alert rules are in
`monitoring/payguard-alerts.yaml`.

Stop everything with `docker compose stop`.

## Project structure

```
payguard/
├── services/payment/      Payment service (main.py), Dockerfile, requirements
├── db/init.sql            Creates the merchants and transactions tables
├── monitoring/            Prometheus config, Grafana dashboard and alert exports
├── incidents/             Postmortems (INC-001, INC-002, INC-003)
├── tools/loadgen.py       Load generator for steady test traffic
├── docker-compose.yml     Runs all four services together
└── NOTES.md               Command notes and progress log
```

## Tech stack

Python, FastAPI, PostgreSQL, Docker, Docker Compose, Prometheus, Grafana, Git

## What's next

- Load the Grafana dashboard and alerts automatically on startup
- Open action items: safe payment retries, an audit trail for failed payments,
  a database lock timeout, and a latency SLO
- Later: deploy to the cloud with Terraform and Kubernetes