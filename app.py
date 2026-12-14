import os, sqlite3
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-before-deploying")
DB = os.path.join(os.path.dirname(__file__), "foodapp.db")

RESTAURANTS = [
    {"id": 1, "name": "Spice Route", "cuisine": "North Indian • Biryani", "rating": "4.4", "time": "25–35 min", "cost": "₹250 for two", "emoji": "🍛", "tag": "Bestseller"},
    {"id": 2, "name": "Pizza Junction", "cuisine": "Pizza • Italian", "rating": "4.2", "time": "30–40 min", "cost": "₹350 for two", "emoji": "🍕", "tag": "Popular"},
    {"id": 3, "name": "Wok Express", "cuisine": "Chinese • Asian", "rating": "4.3", "time": "20–30 min", "cost": "₹220 for two", "emoji": "🍜", "tag": "Quick bites"},
    {"id": 4, "name": "Sweet Treats", "cuisine": "Desserts • Shakes", "rating": "4.6", "time": "15–25 min", "cost": "₹180 for two", "emoji": "🧁", "tag": "Top rated"},
]
MENU = {
    1: [{"id": 101, "name": "Paneer Butter Masala", "desc": "Creamy tomato gravy with soft paneer", "price": 219, "emoji": "🍲"},
        {"id": 102, "name": "Veg Biryani", "desc": "Fragrant basmati rice and spices", "price": 189, "emoji": "🍚"},
        {"id": 103, "name": "Butter Naan (2 pcs)", "desc": "Freshly baked soft naan", "price": 69, "emoji": "🫓"}],
    2: [{"id": 201, "name": "Farmhouse Pizza", "desc": "Loaded with fresh vegetables", "price": 299, "emoji": "🍕"},
        {"id": 202, "name": "Margherita Pizza", "desc": "Classic cheese and tomato", "price": 229, "emoji": "🧀"}],
    3: [{"id": 301, "name": "Veg Hakka Noodles", "desc": "Wok-tossed noodles", "price": 169, "emoji": "🍜"},
        {"id": 302, "name": "Veg Manchurian", "desc": "Crispy vegetable balls in sauce", "price": 179, "emoji": "🥡"}],
    4: [{"id": 401, "name": "Chocolate Brownie", "desc": "Warm chocolate dessert", "price": 99, "emoji": "🍫"},
        {"id": 402, "name": "Oreo Shake", "desc": "Thick cookies-and-cream shake", "price": 129, "emoji": "🥤"}]
}

def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with db() as con:
        con.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, email TEXT UNIQUE, password TEXT)")
        con.execute("""CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY, user_id INTEGER, items TEXT, total INTEGER,
            payment_method TEXT, payment_status TEXT, created_at DATETIME DEFAULT CURRENT_TIMESTAMP)""")
init_db()

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            flash("Please log in to continue.", "error")
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

def cart_data():
    cart = session.get("cart", {})
    items, total = [], 0
    for rid, menu in MENU.items():
        for item in menu:
            qty = int(cart.get(str(item["id"]), 0))
            if qty:
                items.append({**item, "qty": qty, "subtotal": qty * item["price"]})
                total += qty * item["price"]
    return items, total

@app.route("/")
def home():
    return render_template("home.html", restaurants=RESTAURANTS)

@app.route("/restaurant/<int:rid>")
def restaurant(rid):
    r = next((x for x in RESTAURANTS if x["id"] == rid), None)
    if not r: return redirect(url_for("home"))
    return render_template("restaurant.html", restaurant=r, menu=MENU[rid])

@app.route("/add/<int:item_id>", methods=["POST"])
def add(item_id):
    valid = any(item["id"] == item_id for menu in MENU.values() for item in menu)
    if not valid: return jsonify(ok=False), 404
    cart = session.get("cart", {})
    cart[str(item_id)] = int(cart.get(str(item_id), 0)) + 1
    session["cart"] = cart
    return jsonify(ok=True, count=sum(map(int, cart.values())))

@app.route("/cart")
def cart():
    items, total = cart_data()
    return render_template("cart.html", items=items, total=total)

@app.route("/change-cart", methods=["POST"])
def change_cart():
    item_id = str(request.form.get("item_id"))
    action = request.form.get("action")
    cart = session.get("cart", {})
    qty = int(cart.get(item_id, 0))
    if action == "plus": qty += 1
    elif action == "minus": qty -= 1
    if qty > 0: cart[item_id] = qty
    else: cart.pop(item_id, None)
    session["cart"] = cart
    return redirect(url_for("cart"))

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name, email, password = request.form.get("name","").strip(), request.form.get("email","").strip().lower(), request.form.get("password","")
        if not name or not email or len(password) < 6:
            flash("Enter your name, a valid email and a password of at least 6 characters.", "error")
        else:
            try:
                with db() as con:
                    cur = con.execute("INSERT INTO users(name,email,password) VALUES(?,?,?)",
                                      (name, email, generate_password_hash(password)))
                    session["user_id"], session["user_name"] = cur.lastrowid, name
                flash("Account created. Welcome!", "success")
                return redirect(url_for("home"))
            except sqlite3.IntegrityError:
                flash("That email is already registered. Please log in.", "error")
    return render_template("auth.html", mode="register")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email, password = request.form.get("email","").strip().lower(), request.form.get("password","")
        with db() as con: user = con.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        if user and check_password_hash(user["password"], password):
            session["user_id"], session["user_name"] = user["id"], user["name"]
            return redirect(url_for("home"))
        flash("Incorrect email or password.", "error")
    return render_template("auth.html", mode="login")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

@app.route("/checkout", methods=["GET", "POST"])
@login_required
def checkout():
    items, total = cart_data()
    if not items:
        flash("Your cart is empty.", "error")
        return redirect(url_for("home"))
    if request.method == "POST":
        method = request.form.get("payment_method", "demo")
        # This starter project records a DEMO order only. It does not charge money.
        with db() as con:
            con.execute("INSERT INTO orders(user_id,items,total,payment_method,payment_status) VALUES(?,?,?,?,?)",
                        (session["user_id"], ", ".join(f'{x["name"]} x{x["qty"]}' for x in items),
                         total, method, "DEMO - NOT CHARGED"))
        session["cart"] = {}
        return render_template("success.html", total=total, payment_contact=os.environ.get("PAYMENT_CONTACT", "8957349754"))
    return render_template("checkout.html", items=items, total=total,
                           payment_contact=os.environ.get("PAYMENT_CONTACT", "8957349754"))

@app.route("/my-orders")
@login_required
def my_orders():
    with db() as con:
        orders = con.execute("SELECT * FROM orders WHERE user_id=? ORDER BY id DESC", (session["user_id"],)).fetchall()
    return render_template("orders.html", orders=orders)

if __name__ == "__main__":
    app.run(debug=True)
