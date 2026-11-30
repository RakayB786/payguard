"""
PayGuard load generator
Sends fake payments to the payment service, like real shoppers would.
Press Ctrl + C to stop.
"""

import json
import random
import time
import urllib.request

URL = "http://127.0.0.1:8000/payments"

# Mostly good merchants, some suspended (M1003) and unknown (M9999) ones.
MERCHANTS = ["M1001", "M1002", "M1003", "M1004", "M9999"]
WEIGHTS = [40, 30, 10, 15, 5]

count = 0
while True:
    count += 1
    amount = round(random.uniform(5, 500), 2)
    if random.random() < 0.05:  # about 1 in 20 payments is suspiciously large
        amount = 15000.00

    payment = {
        "merchant_id": random.choices(MERCHANTS, WEIGHTS)[0],
        "transaction_id": f"TXN{count:06d}",
        "amount": amount,
        "currency": "USD",
    }

    try:
        request = urllib.request.Request(
            URL,
            data=json.dumps(payment).encode(),
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(request, timeout=5) as response:
            result = json.load(response)
        print(count, payment["merchant_id"], payment["amount"], result["status"])
    except Exception as error:
        print(count, "ERROR:", error)

    time.sleep(0.5)