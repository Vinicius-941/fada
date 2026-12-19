UNUSUAL_HOUR_START = 0
UNUSUAL_HOUR_END = 5
CUSTOMER_AMOUNT_MULTIPLIER = 4
MIN_CUSTOMER_HISTORY = 5
BURST_TRANSACTION_COUNT = 5
BURST_WINDOW_MINUTES = 10
RAPID_CITY_CHANGE_MINUTES = 120

RISK_WEIGHTS = {
    "high_amount": 20,
    "unusual_customer_amount": 25,
    "unusual_hour": 10,
    "transaction_burst": 25,
    "rapid_city_change": 15,
    "unusual_category": 10,
}

MODEL = "2.0.0"
CLIENT_BATCH = 1500
WRITE_BATCH = 2000

LABELS = {
    "high_amount": "Above previous month's global IQR limit",
    "unusual_customer_amount": "Amount at least four times prior client average",
    "unusual_hour": "Transaction during unusual hours",
    "transaction_burst": "At least five transactions within ten minutes",
    "rapid_city_change": "City changed within two hours",
    "unusual_category": "Category outside client's prior top three",
}
