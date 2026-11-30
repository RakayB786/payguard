"""
PayGuard Payment Service
Receives a payment request and answers APPROVED or DECLINED.
All data is made up. No real payments are processed.
"""

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="PayGuard Payment Service")

# Fake list of merchants. Later this will move into a real database.
MERCHANTS = {
    "M1001": {"name": "ABC Electronics", "status": "ACTIVE"},
    "M1002": {"name": "XYZ Retail", "status": "ACTIVE"},
    "M1003": {"name": "Global Store", "status": "SUSPENDED"},
    "M1004": {"name": "Charlotte Coffee", "status": "ACTIVE"},
}

# Simple fraud rule: any payment above this amount is declined for review.
FRAUD_LIMIT = 10000.00


# What a payment request must look like.
class PaymentRequest(BaseModel):
    merchant_id: str
    transaction_id: str
    amount: float
    currency: str = "USD"


# Health check: lets us (and later, monitoring tools) ask "are you alive?"
@app.get("/health")
def health():
    return {"status": "UP", "service": "payment"}


# The main endpoint: receives a payment and decides approve or decline.
@app.post("/payments")
def process_payment(payment: PaymentRequest):
    merchant = MERCHANTS.get(payment.merchant_id)

    if merchant is None:
        return decline(payment, "03", "Unknown merchant")
    if merchant["status"] != "ACTIVE":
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


# Builds a decline response, so we don't repeat the same code four times.
def decline(payment, code, reason):
    return {
        "transaction_id": payment.transaction_id,
        "status": "DECLINED",
        "response_code": code,
        "message": reason,
    }