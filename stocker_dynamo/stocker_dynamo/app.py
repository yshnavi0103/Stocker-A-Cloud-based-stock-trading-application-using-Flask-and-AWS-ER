"""
app.py – Stocker application entry-point.
"""

from __future__ import annotations
import logging
import os

from flask import Flask, g, session, render_template, redirect, url_for, request, jsonify
from flask_socketio import SocketIO, emit
from dotenv import load_dotenv

load_dotenv()

from config import Config
import threading
import time
import random
from utils.stock_api import get_stock_price

# Blueprints
from routes.auth_routes      import auth_bp
from routes.wallet_routes    import wallet_bp
from routes.trade_routes     import trade_bp
from routes.portfolio_routes import portfolio_bp
from routes.landing_routes   import landing_bp
from routes.admin_routes     import admin_bp

# ── CloudWatch Logging Setup ───────────────────────────────────────────
if os.getenv("ENABLE_CLOUDWATCH") == "true":
    try:
        import boto3
        import watchtower
        # CloudWatch setup - Uses IAM Roles automatically
        cw_region = os.getenv("AWS_REGION", "us-east-1")
        cw_session = boto3.Session(region_name=cw_region)
        cw_handler = watchtower.CloudWatchLogHandler(
            boto3_session=cw_session,
            log_group="Stocker-App-Logs",
            stream_name="Production"
        )
        logging.getLogger().addHandler(cw_handler)
        logging.info("CloudWatch Logging Enabled")
    except Exception as e:
        print(f"CloudWatch setup failed: {e}")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s – %(message)s",
)
logger = logging.getLogger(__name__)

socketio = SocketIO(cors_allowed_origins="*", async_mode='eventlet')

import yfinance as yf

def background_price_updates():
    """Background thread to emit price updates to all clients."""
    # List of symbols to update
    symbols = ["RELIANCE", "TCS", "INFY", "HDFCBANK", "ICICIBANK", "AAPL", "GOOGL", "MSFT", "TSLA", "AMZN"]
    
    # Try to fetch real initial prices to synchronize with the chart
    if not hasattr(background_price_updates, 'last_prices'):
        background_price_updates.last_prices = {}
        try:
            # Batch fetch from yfinance (append .NS for Indian stocks as per chart logic)
            yf_symbols = [s + ".NS" if s in ["RELIANCE", "TCS", "INFY", "HDFCBANK", "ICICIBANK"] else s for s in symbols]
            tickers = yf.Tickers(" ".join(yf_symbols))
            for i, sym in enumerate(symbols):
                try:
                    t = tickers.tickers[yf_symbols[i]]
                    # Use fast_info if available
                    price = getattr(t.fast_info, "last_price", None) or t.info.get("currentPrice")
                    if price:
                        background_price_updates.last_prices[sym] = float(price)
                except:
                    pass
        except Exception as e:
            print(f"Initial price fetch error: {e}")

        # Fallback to defaults if fetch failed for any symbol
        defaults = {
            "RELIANCE": 2800.0, "TCS": 3600.0, "INFY": 1450.0, 
            "HDFCBANK": 1600.0, "ICICIBANK": 1100.0, "AAPL": 175.0, 
            "GOOGL": 175.0, "MSFT": 415.0, "TSLA": 185.0, "AMZN": 185.0
        }
        for sym, price in defaults.items():
            if sym not in background_price_updates.last_prices:
                background_price_updates.last_prices[sym] = price

    while True:
        try:
            updates = {}
            for sym in symbols:
                last_p = background_price_updates.last_prices.get(sym, 100.0)
                # 0.2% max fluctuation per tick to make flickering VERY visible
                change_pct = random.uniform(-0.002, 0.002)
                new_p = last_p * (1 + change_pct)
                background_price_updates.last_prices[sym] = new_p
                
                updates[sym] = {
                    "price": round(new_p, 2),
                    "change": round(change_pct * 100, 2)
                }
            socketio.emit('price_update', updates)
            time.sleep(1.5) # Update slightly faster (1.5s)
        except Exception as e:
            print(f"Background update error: {e}")
            time.sleep(5)

def create_app(config_class=Config) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_class)

    # ── Database setup (defaults to DynamoDB; set DB_MODE=mongo for MongoDB) ──
    if app.config["DB_MODE"] == "mongo":
        from database.mongodb_connection import MongoDB
        _db = MongoDB(app.config["MONGO_URI"], app.config["MONGO_DB_NAME"])
        _db.seed_stocks()
    else:
        from database.dynamodb_connection import DynamoDB
        _db = DynamoDB(
            region=app.config["AWS_REGION"],
            access_key=app.config.get("AWS_ACCESS_KEY_ID"),
            secret_key=app.config.get("AWS_SECRET_ACCESS_KEY"),
            endpoint_url=app.config.get("DYNAMO_ENDPOINT_URL"),
        )

    # ── Inject db into request context ─────────────────────────────────────
    @app.before_request
    def _attach_db():
        g.db      = _db
        g.db_mode = app.config["DB_MODE"]

    # ── Register blueprints ────────────────────────────────────────────────
    app.register_blueprint(auth_bp)
    app.register_blueprint(wallet_bp)
    app.register_blueprint(trade_bp)
    app.register_blueprint(portfolio_bp)
    app.register_blueprint(landing_bp)
    app.register_blueprint(admin_bp)

    socketio.init_app(app)

    # Start the background price thread
    threading.Thread(target=background_price_updates, daemon=True).start()

    # ── Landing / Home route ───────────────────────────────────────────────
    @app.route("/")
    def index():
        if "user_id" in session:
            return redirect(url_for("dashboard"))
        return render_template("index.html")

    @app.route("/dashboard")
    def dashboard():
        if "user_id" not in session:
            return redirect(url_for("auth.login"))

        user_id = session["user_id"]
        # Wallet balance
        if g.db_mode == "mongo":
            user = g.db.users.find_one({"UserID": user_id}, {"_id": 0})
        else:
            resp = g.db.users.get_item(Key={"UserID": user_id})
            user = resp.get("Item", {})

        balance = float(user.get("wallet_balance", 0)) if user else 0.0
        return render_template(
            "dashboard.html",
            username=session.get("username", "Trader"),
            balance=balance,
            razorpay_key=app.config["RAZORPAY_KEY_ID"],
        )

    # ── Error handlers ─────────────────────────────────────────────────────
    @app.errorhandler(404)
    def not_found(e):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(e):
        logger.error("500: %s", e)
        if request.is_json:
            return jsonify({"success": False, "errors": ["Internal server error"]}), 500
        return render_template("errors/500.html"), 500

    logger.info("✅  Stocker app created (DB_MODE=%s).", app.config["DB_MODE"])
    return app


app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    socketio.run(app, host="127.0.0.1", port=port, debug=app.config["DEBUG"])
