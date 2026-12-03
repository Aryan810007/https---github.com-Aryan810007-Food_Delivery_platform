# BiteTrust — Transparent & Reliable Food Delivery Intelligence Platform

A Flask + SQLite college project using server-rendered HTML templates, CSS, JavaScript, SQLAlchemy, Flask-Login, and descriptive analytics (no machine learning).

## Requirements
- Python 3.10+
- VS Code (recommended)
- Internet connection for Google Fonts, Chart.js CDN, and demo restaurant photos. The app itself runs locally.

## Setup (macOS)
```bash
cd food_delivery_intelligence
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python seed.py
python app.py
```
Open http://127.0.0.1:5000

## Demo accounts
- Admin: `admin@example.com` / `Admin@12345`
- Customer: `customer@example.com` / `Customer@12345`

These are local demonstration credentials only. Change them before any deployment. Set a strong secret key through the `SECRET_KEY` environment variable before deployment.

## Features
- Customer registration and login with hashed passwords
- Admin-only analytics dashboard and order status management
- Restaurant search and menu browsing
- Session-based cart, limited to one restaurant per order
- Server-calculated checkout totals and itemized fee breakdown
- Order history, status timeline, and ownership checks
- SQLite persistence
- CSRF protection on HTML forms
- Descriptive analytics: order counts, non-cancelled recorded revenue, completed-order delivery times, and delay/on-time rates

## Pricing rules in this demo
- Tax: 5% of item subtotal (demonstration assumption, not tax advice)
- Platform fee: ₹5
- Delivery fee: ₹30
- Discount: ₹0
- Payment is simulated; no payment gateway is connected.

## Useful commands
```bash
# Run the app
python app.py

# Load or refresh demo restaurants and demo users
python seed.py

# Stop server
# Press Control+C in the terminal
```

Database file: `instance/food_delivery.db`

To reset all local data, stop the app and delete `instance/food_delivery.db`, then run `python seed.py` again. This permanently deletes local demo orders and accounts.

## Important production notes
This is a learning/demo application, not a production-ready food commerce system. Before deployment:
- Set a long random `SECRET_KEY`; do not use the development fallback.
- Change/remove demo credentials and disable debug mode (`FLASK_DEBUG=0`).
- Use HTTPS and set `COOKIE_SECURE=1`.
- Add rate limiting, password reset/email verification, backups, privacy controls, and operational monitoring.
- Integrate a real payment provider only using its official secure flow.
- Define jurisdiction-appropriate tax and fee policies.
- Consider database migrations (e.g. Flask-Migrate) before schema changes.
