
import os
import re
import sqlite3
from functools import wraps

from flask import (
    Flask,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

from products_data import PRODUCTS

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_PATH = os.path.join(BASE_DIR, "database.db")

app = Flask(__name__)
app.secret_key = os.environ.get(
    "SECRET_KEY",
    "tayade-eshop-dev-secret-key-change-me"
)


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON;")
    return g.db


@app.teardown_appcontext
def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            category TEXT NOT NULL,
            description TEXT NOT NULL,
            image_path TEXT NOT NULL
        );
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL DEFAULT 1,
            total_price REAL NOT NULL,
            customer_name TEXT NOT NULL,
            phone TEXT NOT NULL,
            address TEXT NOT NULL,
            city TEXT NOT NULL,
            pincode TEXT NOT NULL,
            order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status TEXT NOT NULL DEFAULT 'Confirmed',
            FOREIGN KEY (user_id) REFERENCES Users (id),
            FOREIGN KEY (product_id) REFERENCES Products (id)
        );
    """)

    existing_count = cursor.execute(
        "SELECT COUNT(*) FROM Products"
    ).fetchone()[0]

    if existing_count == 0:
        for item in PRODUCTS:
            cursor.execute("""
                INSERT INTO Products
                (id, name, price, category, description, image_path)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                item["id"],
                item["name"],
                item["price"],
                item["category"],
                item["description"],
                item["image_path"],
            ))

    conn.commit()
    conn.close()


@app.template_filter("format_inr")
def format_inr(amount):
    try:
        value = int(round(float(amount)))
    except (TypeError, ValueError):
        return "₹0"

    s = str(abs(value))

    if len(s) <= 3:
        formatted = s
    else:
        last_three = s[-3:]
        rest = s[:-3]
        groups = []

        while len(rest) > 2:
            groups.append(rest[-2:])
            rest = rest[:-2]

        if rest:
            groups.append(rest)

        formatted = ",".join(reversed(groups)) + "," + last_three

    return f"-₹{formatted}" if value < 0 else f"₹{formatted}"


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("login", next=request.path))
        return view(*args, **kwargs)

    return wrapped_view


def is_safe_redirect_url(target):
    return bool(target) and target.startswith("/") and not target.startswith("//")


@app.route("/")
def index():
    search_query = request.args.get("q", "").strip()
    db = get_db()

    if search_query:
        products = db.execute(
            "SELECT * FROM Products WHERE name LIKE ? ORDER BY id ASC",
            (f"%{search_query}%",),
        ).fetchall()
    else:
        products = db.execute(
            "SELECT * FROM Products ORDER BY id ASC"
        ).fetchall()

    return render_template(
        "index.html",
        products=products,
        search_query=search_query
    )


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if "user_id" in session:
        return redirect(url_for("index"))

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        error = None

        if not full_name or len(full_name) < 2:
            error = "Please enter your full name (at least 2 characters)."
        elif not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
            error = "Please enter a valid email address."
        elif len(password) < 6:
            error = "Password must be at least 6 characters long."
        elif password != confirm_password:
            error = "Passwords do not match."

        db = get_db()

        if error is None:
            existing_user = db.execute(
                "SELECT id FROM Users WHERE email = ?",
                (email,)
            ).fetchone()

            if existing_user is not None:
                error = "An account with this email already exists. Please log in."

        if error is None:
            password_hash = generate_password_hash(password)

            db.execute(
                "INSERT INTO Users (full_name, email, password_hash) VALUES (?, ?, ?)",
                (full_name, email, password_hash),
            )
            db.commit()

            flash("Account created successfully! Please log in.", "success")
            return redirect(url_for("login"))

        flash(error, "danger")

        return render_template(
            "signup.html",
            full_name=full_name,
            email=email
        )

    return render_template("signup.html", full_name="", email="")


@app.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("index"))

    next_url = request.args.get("next", "") or request.form.get("next", "")

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        db = get_db()

        user = db.execute(
            "SELECT * FROM Users WHERE email = ?",
            (email,)
        ).fetchone()

        if user is None or not check_password_hash(user["password_hash"], password):
            flash("Invalid email or password. Please try again.", "danger")
            return render_template(
                "login.html",
                email=email,
                next_url=next_url
            )

        session.clear()
        session["user_id"] = user["id"]
        session["user_name"] = user["full_name"]
        session["user_email"] = user["email"]

        flash(f"Welcome back, {user['full_name']}!", "success")

        if is_safe_redirect_url(next_url):
            return redirect(next_url)

        return redirect(url_for("index"))

    return render_template("login.html", email="", next_url=next_url)


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out securely.", "info")
    return redirect(url_for("index"))


@app.route("/product/<int:product_id>")
def product_details(product_id):
    db = get_db()

    product = db.execute(
        "SELECT * FROM Products WHERE id = ?",
        (product_id,)
    ).fetchone()

    if product is None:
        flash("Product not found.", "warning")
        return redirect(url_for("index"))

    form_data = {
        "customer_name": session.get("user_name", ""),
        "phone": "",
        "address": "",
        "city": "",
        "pincode": "",
        "quantity": 1,
    }

    return render_template(
        "product_details.html",
        product=product,
        form_data=form_data
    )


@app.route("/place-order/<int:product_id>", methods=["POST"])
@login_required
def place_order(product_id):
    db = get_db()

    product = db.execute(
        "SELECT * FROM Products WHERE id = ?",
        (product_id,)
    ).fetchone()

    if product is None:
        flash("Product not found.", "warning")
        return redirect(url_for("index"))

    customer_name = request.form.get("customer_name", "").strip()
    phone = request.form.get("phone", "").strip()
    address = request.form.get("address", "").strip()
    city = request.form.get("city", "").strip()
    pincode = request.form.get("pincode", "").strip()
    raw_quantity = request.form.get("quantity", "1").strip()

    error = None

    try:
        quantity = int(raw_quantity)

        if quantity < 1 or quantity > 10:
            error = "Quantity must be between 1 and 10."

    except ValueError:
        quantity = 1
        error = "Please enter a valid quantity."

    if error is None:
        if not customer_name or len(customer_name) < 2:
            error = "Please enter the recipient's full name."
        elif not re.fullmatch(r"\d{10}", phone):
            error = "Please enter a valid 10-digit mobile number."
        elif not address or len(address) < 5:
            error = "Please enter a complete delivery address."
        elif not city or len(city) < 2:
            error = "Please enter your city."
        elif not re.fullmatch(r"\d{6}", pincode):
            error = "Please enter a valid 6-digit pincode."

    if error is not None:
        flash(error, "danger")

        form_data = {
            "customer_name": customer_name,
            "phone": phone,
            "address": address,
            "city": city,
            "pincode": pincode,
            "quantity": quantity,
        }

        return render_template(
            "product_details.html",
            product=product,
            form_data=form_data
        )

    total_price = float(product["price"]) * quantity

    cursor = db.execute("""
        INSERT INTO Orders (
            user_id, product_id, quantity, total_price,
            customer_name, phone, address, city, pincode
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        session["user_id"],
        product["id"],
        quantity,
        total_price,
        customer_name,
        phone,
        address,
        city,
        pincode,
    ))

    db.commit()
    new_order_id = cursor.lastrowid

    flash(
        f"Order #{new_order_id} confirmed! Thank you for shopping with TayadeEshop.",
        "success",
    )

    return redirect(url_for("orders", confirmed=new_order_id))


@app.route("/orders")
@login_required
def orders():
    confirmed_id = request.args.get("confirmed", type=int)
    db = get_db()

    user_orders = db.execute("""
        SELECT Orders.*,
               Products.name AS product_name,
               Products.price AS unit_price,
               Products.category AS product_category,
               Products.image_path AS product_image
        FROM Orders
        JOIN Products ON Orders.product_id = Products.id
        WHERE Orders.user_id = ?
        ORDER BY Orders.id DESC
    """, (session["user_id"],)).fetchall()

    confirmed_order = None

    if confirmed_id is not None:
        for order in user_orders:
            if order["id"] == confirmed_id:
                confirmed_order = order
                break

    return render_template(
        "orders.html",
        orders=user_orders,
        confirmed_order=confirmed_order
    )


# Create database tables automatically
init_db()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
