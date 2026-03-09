import os
from datetime import timedelta

class Config:
    """Application configuration loaded from environment variables."""

    # ── Flask ──────────────────────────────────────────────────────────────
    SECRET_KEY = os.environ.get("SECRET_KEY", "stocker-dev-secret-key-change-in-prod")
    DEBUG = os.environ.get("FLASK_DEBUG", "True").lower() == "true"
    SESSION_PERMANENT = True
    PERMANENT_SESSION_LIFETIME = timedelta(hours=24)

    # ── MongoDB Atlas ───────────────────────────────────────────────────────
    MONGO_URI = os.environ.get(
        "MONGO_URI",
        "mongodb+srv://<username>:<password>@<cluster>.mongodb.net/stocker_db?retryWrites=true&w=majority"
    )
    MONGO_DB_NAME = "stocker_db"

    # ── AWS / DynamoDB ──────────────────────────────────────────────────────
    AWS_REGION = os.environ.get("AWS_REGION", "ap-south-1")
    AWS_ACCESS_KEY_ID = os.environ.get("AWS_ACCESS_KEY_ID", None)
    AWS_SECRET_ACCESS_KEY = os.environ.get("AWS_SECRET_ACCESS_KEY", None)
    DYNAMO_ENDPOINT_URL = os.environ.get("DYNAMO_ENDPOINT_URL", None)   # None = real AWS

    # ── Razorpay ────────────────────────────────────────────────────────────
    RAZORPAY_KEY_ID = os.environ.get("RAZORPAY_KEY_ID", "rzp_test_XXXXXXXXXXXXXXXX")
    RAZORPAY_KEY_SECRET = os.environ.get("RAZORPAY_KEY_SECRET", "XXXXXXXXXXXXXXXXXXXXXXXX")

    # ── Stock API ───────────────────────────────────────────────────────────
    # Finnhub free-tier key  |  register at https://finnhub.io/
    FINNHUB_API_KEY = os.environ.get("FINNHUB_API_KEY", "")
    # Alpha Vantage fallback  |  register at https://www.alphavantage.co/
    ALPHA_VANTAGE_API_KEY = os.environ.get("ALPHA_VANTAGE_API_KEY", "demo")

    # ── Database Mode ───────────────────────────────────────────────────────
    # "mongo"   → MongoDB Atlas  (Phase 1 – development)
    # "dynamo"  → AWS DynamoDB   (Phase 2 – production)
    DB_MODE = os.environ.get("DB_MODE", "dynamo")

    # ── Wallet defaults ─────────────────────────────────────────────────────
    INITIAL_WALLET_BALANCE = float(os.environ.get("INITIAL_WALLET_BALANCE", 10000))
