"""
PayGuard Payment Service
Receives a payment request and answers APPROVED or DECLINED.
Merchants are read from PostgreSQL, and every payment is saved there.
All data is made up. No real payments are processed.
"""

import os

import psycopg
from fastapi import FastAPI, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

app = FastAPI(title="PayGuard Payment Service")

# The database address. Docker Compose passes it in as DATABASE_URL.
DATABASE_URL = os.environ.get(
    "DATABASE_URL", "postgresql://payguard:payguard@localhost:5432/payguard"
)

# Simple fraud rule: any payment above this amount is declined for review.
FRAUD_LIMIT = 10000.00

# --- Metrics: numbers the service keeps counting for monitoring ---

# Counts every payment, split by result (APPROVED/DECLINED/ERROR) and response code.
PAYMENTS = Counter(
    "payguard_payments_total",
    "Number of payments processed",
    ["status", "response_code"],
)

# Measures how long each payment takes to process.
PAYMENT_DURATION = Histogram(
    "payguard_payment_duration_seconds",
    "Time taken to process a payment, in seconds",
)


# What a payment request must look like.
class PaymentRequest(BaseModel):
    merchant_id: str
    transaction_id: str
    amount: float
    currency: str = "USD"


# Opens a connection to the database. Gives up after 3 seconds if it can't connect.
def get_connection():
    return psycopg.connect(DATABASE_URL, connect_timeout=3)


# Health check: lets us (and monitoring tools) ask "are you alive?"
@app.get("/health")
def health():
    return {"status": "UP", "service": "payment"}


# Metrics page: Prometheus reads the counters from here.
@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


# The main endpoint: receives a payment, decides, saves it, and records metrics.
@app.post("/payments")
def process_payment(payment: PaymentRequest):
    with PAYMENT_DURATION.time():
        try:
            with get_connection() as conn:
                result = decide(conn, payment)
                save_transaction(conn, payment, result)
        except psycopg.Error:
            # The database is unreachable or failed. Tell the caller clearly.
            result = {
                "transaction_id": payment.transaction_id,
                "status": "ERROR",
                "response_code": "96",
                "message": "System error, please retry",
            }
            PAYMENTS.labels(status="ERROR", response_code="96").inc()
            return JSONResponse(status_code=503, content=result)

    PAYMENTS.labels(
        status=result["status"], response_code=result["response_code"]
    ).inc()
    return result


# The approval rules. Merchants now come from the database.
def decide(conn, payment):
    row = conn.execute(
        "SELECT status FROM merchants WHERE merchant_id = %s",
        (payment.merchant_id,),
    ).fetchone()

    if row is None:
        return decline(payment, "03", "Unknown merchant")
    if row[0] != "ACTIVE":
        return decline(payment, "03", "Merchant is not active")
    if payment.amount <= 0:
        return decline(payment, "13", "Invalid amount")
    if payment.amount > FRAUD_LIMIT:
        return decline(payment, "59", "Flagged by fraud check")

    return {
        "transaction_id": payment.transaction_id,
        "status": "APPROVED",
        "response_code": "00",
        "message": "Approved",
    }


# Saves the payment and its result in the transactions table.
def save_transaction(conn, payment, result):
    conn.execute(
        """
        INSERT INTO transactions
            (transaction_id, merchant_id, amount, currency, status, response_code)
        VALUES (%s, %s, %s, %s, %s, %s)
        """,
        (
            payment.transaction_id,
            payment.merchant_id,
            payment.amount,
            payment.currency,
            result["status"],
            result["response_code"],
        ),
    )


# Builds a decline response, so we don't repeat the same code four times.
def decline(payment, code, reason):
    return {
        "transaction_id": payment.transaction_id,
        "status": "DECLINED",
        "response_code": code,
        "message": reason,
    }