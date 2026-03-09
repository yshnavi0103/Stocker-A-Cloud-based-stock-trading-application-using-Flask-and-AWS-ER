# Stocker - Modern Stock Trading Platform

Stocker is a powerful web-based stock trading simulator built with **Flask**, **MongoDB**, and **AWS DynamoDB**. It provides real-time stock data, portfolio tracking, and a secure trading environment.

## 🚀 Features
- **Real-Time Data**: Live stock quotes fetched via Yahoo Finance API.
- **Secure Auth**: Password hashing and session-based authentication.
- **Dual DB Support**: Seamlessly switch between MongoDB Atlas and AWS DynamoDB.
- **Portfolio Tracking**: Real-time profit/loss calculation and holdings overview.
- **Wallet System**: Integrated with Razorpay for simulated fund deposits.
- **Production Ready**: Configured for Gunicorn and AWS EC2 deployment.

---

## 🛠️ Local Setup Guide

1. **Clone the project** and navigate to the directory.
2. **Create a Virtual Environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   ```
3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
4. **Configure Environment Variables**:
   Create a `.env` file based on `.env.example`:
   - `SECRET_KEY`: Your Flask secret key.
   - `DB_MODE`: `dynamo` (default) or `mongo`.
   - `MONGO_URI`: Your MongoDB connection string.
   - `AWS_REGION`: Your AWS region (e.g., `ap-south-1`).
   - **Note**: On AWS, use **IAM Roles** instead of access keys for security.
5. **Run the App**:
   ```bash
   python app.py
   ```

---

## ☁️ AWS EC2 Deployment Setup

### 1. Infrastructure Configuration
- **Instance**: Amazon Linux 2 or Ubuntu 22.04 LTS.
- **Security Groups**: Allow HTTP (80), HTTPS (443), and SSH (22).

### 2. Deployment Steps
We have included a `deploy.sh` script to automate this. On your EC2 instance:
```bash
chmod +x scripts/deploy.sh
./scripts/deploy.sh
```

### 3. Nginx Configuration
A template is provided in `nginx/stocker.conf`. It acts as a reverse proxy for the Gunicorn server running on port 8000.

---

## 📊 CloudWatch Monitoring
The application is pre-configured to send logs to **Amazon CloudWatch**.
- **Log Group**: `Stocker-App-Logs`
- **Metrics tracked**: Request latency, 500 errors, and trade execution events.
- To enable, ensure `ENABLE_CLOUDWATCH=true` in your `.env`.

---

## 📈 Trading Engine Disclaimer
While Stocker uses high-frequency data from the `yfinance` API, all trades are **simulated**. No real financial transactions occur on actual stock exchanges. This is a trading simulator designed for educational and strategic testing purposes.

---

## 👥 Team & Contribution
This project was developed for [Your Team/Project Name].
- **Backend**: Flask
- **Frontend**: HTML5, CSS3 (Glassmorphism), JavaScript
- **Database**: MongoDB / AWS DynamoDB
