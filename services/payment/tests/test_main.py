"""
Automated tests for the PayGuard payment service.
They run without a real database, so they work on any machine and in GitHub Actions.
"""

import os

# Point the service at a database address where nothing is listening,
# so every database call fails fast. Must be set before importing main.
os.environ["DATABASE_URL"] = "postgresql://payguard:payguard@127.0.0.1:1/payguard"

from fastapi.testclient import TestClient

import main

client = TestClient(main.app)


# --- A fake database connection, so we can test the payment rules alone ---

class FakeResult:
    def __init__(self, row):
        self.row = row

    def fetchone(self):
        return self.row


class FakeConnection:
    """Pretends to be the database. merchants maps merchant_id to its status."""

    def __init__(self, merchants):
        self.merchants = merchants

    def execute(self, query, params=None):
        merchant_id = params[0]
        status = self.merchants.get(merchant_id)
        return FakeResult((status,) if status else None)


MERCHANTS = {"M1001": "ACTIVE", "M1003": "SUSPENDED"}


def make_payment(merchant_id="M1001", amount=100.00):
    return main.PaymentRequest(
        merchant_id=merchant_id, transaction_id="TEST001", amount=amount
    )


# --- Payment rules ---

def test_approves_normal_payment():
    result = main.decide(FakeConnection(MERCHANTS), make_payment())
    assert result["status"] == "APPROVED"
    assert result["response_code"] == "00"


def test_declines_unknown_merchant():
    result = main.decide(FakeConnection(MERCHANTS), make_payment(merchant_id="M9999"))
    assert result["status"] == "DECLINED"
    assert result["response_code"] == "03"


def test_declines_suspended_merchant():
    result = main.decide(FakeConnection(MERCHANTS), make_payment(merchant_id="M1003"))
    assert result["response_code"] == "03"


def test_declines_invalid_amount():
    result = main.decide(FakeConnection(MERCHANTS), make_payment(amount=0))
    assert result["response_code"] == "13"


def test_declines_amount_over_fraud_limit():
    result = main.decide(FakeConnection(MERCHANTS), make_payment(amount=15000.00))
    assert result["response_code"] == "59"


# --- Behavior when the database is down (INC-002 regression tests) ---

def test_health_reports_down_when_database_unreachable():
    response = client.get("/health")
    assert response.status_code == 503
    assert response.json()["checks"]["database"] == "DOWN"


def test_payment_returns_code_96_when_database_unreachable():
    response = client.post(
        "/payments",
        json={"merchant_id": "M1001", "transaction_id": "TEST002", "amount": 50.00},
    )
    assert response.status_code == 503
    assert response.json()["response_code"] == "96"


def test_metrics_include_database_status():
    response = client.get("/metrics")
    assert response.status_code == 200
    assert "payguard_db_up 0.0" in response.text