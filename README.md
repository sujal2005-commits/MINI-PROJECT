# QuickBite — Swiggy-style food ordering demo

A Python + Flask food-ordering starter with restaurant browsing, menu pages, cart, signup/login, checkout and order history. It uses SQLite and works locally.

## Run on Windows

1. Install Python 3.10 or newer.
2. Extract the ZIP and open this folder in VS Code.
3. In the VS Code terminal run:

```bash
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

4. Open http://127.0.0.1:5000

If `py` is not available, use `python` instead.

## Included
- Home page with restaurant cards and search
- Restaurant/menu pages and add-to-cart
- Cart quantity controls
- Register, login and logout (passwords are hashed)
- Checkout and order history
- SQLite database created automatically

## Important payment note
The supplied number `8957349754` is displayed as a payment contact reference. A phone number alone is **not enough to safely process a real UPI/card payment**. This project currently uses **DEMO checkout only**: it records an order as `DEMO - NOT CHARGED` and does not transfer or collect money.

To accept real payments, the restaurant/business owner must set up a merchant account with a payment provider (for example Razorpay), obtain the merchant API keys and configure a server-side order + signature verification flow. Never put secret API keys in frontend JavaScript or commit them to GitHub. Do not represent demo checkout as a successful real payment.

For deployment, set a strong `SECRET_KEY`, disable Flask debug mode, use HTTPS, and configure production hosting/database.
