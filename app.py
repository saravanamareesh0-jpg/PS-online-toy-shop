
from flask import Flask, send_from_directory, render_template_string, request, jsonify, session, redirect, url_for
from database import get_connection
from werkzeug.security import generate_password_hash, check_password_hash
import os
import smtplib
from email.message import EmailMessage
app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY") or "local-development-only-change-this"
print("SECRET KEY LOADED:", bool(app.secret_key))
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# GMAIL NOTIFICATION SETTINGS
SENDER_EMAIL = "saravanamareesh0@gmail.com"
RECEIVER_EMAIL = "saravanamareesh0@gmail.com"
GMAIL_APP_PASSWORD = os.environ.get("PS_TOY_GMAIL_APP_PASSWORD")



def send_order_email(order_id, name, phone, cart, total):

    import os
    import json
    from urllib.request import Request, urlopen

    api_key = os.environ.get("RESEND_API_KEY")

    if not api_key:
        print("RESEND API KEY MISSING")
        return False

    try:
        items = ""

        for item in cart:
            items += (
                f"Product: {item['name']}\n"
                f"Price: Rs.{item['price']}\n\n"
            )

        message = f"""NEW CUSTOMER ORDER

Order ID: {order_id}
Customer Name: {name}
Phone: {phone}

{items}

Total Amount: Rs.{total}
"""

        data = {
            "from": "PS Toy Shop <onboarding@resend.dev>",
            "to": ["saravanamareesh0@gmail.com"],
            "subject": f"PS Toy Shop - New Order #{order_id}",
            "text": message
        }

        request = Request(
            "https://api.resend.com/emails",
            data=json.dumps(data).encode("utf-8"),
            headers={
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json",
    "Accept": "application/json",
    "User-Agent": "PS-Toy-Shop/1.0"
},
            method="POST"
        )

        with urlopen(request, timeout=20) as response:
            print("RESEND EMAIL SENT:", response.read().decode())

        return True

    except Exception as e:
     print("Resend Email Error:", e)

     if hasattr(e, "read"):
        print("Resend Details:", e.read().decode())

     return False
# HOME PAGE
@app.route("/")
@app.route("/index.html")
def home():
    return send_from_directory(BASE_DIR, "index.html")


# PRODUCT PAGE
@app.route("/product.html")
def products():
    con = get_connection()
    cursor = con.cursor(dictionary=True)

    try:
        cursor.execute("SELECT * FROM products")
        toys = cursor.fetchall()
    finally:
        cursor.close()
        con.close()

    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Our Toy Products</title>
        <link rel="stylesheet" href="/style.css">
    </head>
    <body>
        <header>
            <h1>Our Toy Products</h1>
            <nav>
                <a href="/">Home</a>
                <a href="/login.html">Login</a>
                <a href="/product.html">Products</a>
                <a href="/cart.html">Cart</a>
                <a href="/about.html">About</a>
                <a href="/feedback.html">Feedback</a>
            </nav>
        </header>
        <section class="container">
            <h2>Available Toys</h2>
            <div class="products">
                {% for toy in toys %}
                <div class="card">
                    <img src="{{ toy.image }}" alt="{{ toy.name }}">
                    <h3>{{ toy.name }}</h3>
                    <p>₹{{ toy.price }}</p>
                    <button class="btn"
                    onclick="addToCart('{{ toy.name }}', {{ toy.price }})">
                    Add to Cart</button>
                </div>
                {% endfor %}
            </div>
        </section>
        <script src="/script.js"></script>
    </body>
    </html>
    """
    return render_template_string(html, toys=toys)


# USER REGISTRATION
@app.route("/register", methods=["POST"])
def register():
    data = request.get_json() or {}

    name = data.get("name", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not name or not email or len(password) < 6:
        return jsonify({
            "message": "Enter all details. Password must have at least 6 characters."
        }), 400

    con = get_connection()
    cursor = con.cursor()

    try:
        cursor.execute("SELECT id FROM users WHERE email = %s", (email,))

        if cursor.fetchone():
            return jsonify({"message": "Email already registered!"}), 409

        hashed_password = generate_password_hash(password)

        cursor.execute(
            "INSERT INTO users (name, email, password) VALUES (%s, %s, %s)",
            (name, email, hashed_password)
        )

        con.commit()

        send_order_email(
            order_id,
            name,
            phone,
            cart,
            total
        )

        return jsonify({
            "message": "Order Placed Successfully! Order ID: " + str(order_id)
        })

    except Exception:
        con.rollback()
        return jsonify({"message": "Order failed. Please try again."}), 500

    finally:
        cursor.close()
        con.close()


# USER LOGIN
@app.route("/login", methods=["POST"])
def login():
    data = request.get_json() or {}

    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({"message": "Enter email and password"}), 400

    con = get_connection()
    cursor = con.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT id, name, password FROM users WHERE email = %s",
            (email,)
        )

        user = cursor.fetchone()

        if user and check_password_hash(user["password"], password):
            return jsonify({
                "message": "Login Successful! Welcome " + user["name"]
            })

        return jsonify({"message": "Invalid email or password"}), 401

    finally:
        cursor.close()
        con.close()


# GUEST ORDER
# CUSTOMER FEEDBACK
@app.route("/submit_feedback", methods=["POST"])
def submit_feedback():
    data = request.get_json() or {}

    name = data.get("name", "").strip()
    email = data.get("email", "").strip()
    message = data.get("message", "").strip()

    if not name or not email or not message:
        return jsonify({"message": "Please fill all fields!"}), 400

    con = get_connection()
    cursor = con.cursor()

    try:
        cursor.execute(
            "INSERT INTO feedback (name, email, message) VALUES (%s, %s, %s)",
            (name, email, message)
        )
        con.commit()

        return jsonify({"message": "Feedback Submitted Successfully!"})

    except Exception:
        con.rollback()
        return jsonify({"message": "Feedback submission failed!"}), 500

    finally:
        cursor.close()
        con.close()


@app.route("/place_order", methods=["POST"])
def place_order():
    data = request.get_json() or {}
    data = request.get_json() or {}

    name = data.get("name", "").strip()
    phone = data.get("phone", "").strip()
    cart = data.get("cart", [])

    if not name or len(phone) != 10 or not phone.isdigit():
        return jsonify({"message": "Enter valid name and 10 digit mobile number"}), 400

    if not isinstance(cart, list) or not cart:
        return jsonify({"message": "Your cart is empty"}), 400

    con = get_connection()
    cursor = con.cursor()

    try:
        total = 0

        for item in cart:
            product_name = item.get("name")
            price = float(item.get("price", 0))

            if not product_name or price < 0:
                raise ValueError("Invalid product")

            total += price

        cursor.execute(
            """INSERT INTO guest_orders
            (customer_name, phone, total)
            VALUES (%s, %s, %s)""",
            (name, phone, total)
        )

        order_id = cursor.lastrowid

        for item in cart:
            cursor.execute(
                """INSERT INTO guest_order_items
                (order_id, product_name, price, quantity)
                VALUES (%s, %s, %s, %s)""",
                (order_id, item["name"], float(item["price"]), 1)
            )

        con.commit()

        return jsonify({
            "message": "Order Placed Successfully! Order ID: " + str(order_id)
        })

    except Exception:
        con.rollback()
        return jsonify({"message": "Order failed. Please try again."}), 500

    finally:
        cursor.close()


# OTHER PAGES
# ADMIN DASHBOARD

# ADMIN DASHBOARD
@app.route("/admin-login", methods=["GET", "POST"])
def admin_login():

    if request.method == "POST":

        username = request.form.get("username")
        password = request.form.get("password")

        if (
            username == os.environ.get("ADMIN_USERNAME")
            and password == os.environ.get("ADMIN_PASSWORD")
        ):
            session["is_admin"] = True
            return redirect(url_for("admin"))

        return render_template_string("""
            <h2>Invalid Username or Password</h2>
            <a href="/admin-login">Try Again</a>
        """)

    return render_template_string("""
        <html>
        <head>
            <title>Admin Login</title>
        </head>
        <body>
            <h2>PS Toy Shop - Admin Login</h2>

            <form method="POST">
                <input type="text" name="username"
                       placeholder="Username" required><br><br>

                <input type="password" name="password"
                       placeholder="Password" required><br><br>

                <button type="submit">Login</button>
            </form>
        </body>
        </html>
    """)


@app.route("/admin-logout")
def admin_logout():
    session.pop("is_admin", None)
    return redirect(url_for("admin_login"))
@app.route("/admin.html")
def admin():
    if not session.get("is_admin"):
        return redirect(url_for("admin_login"))       
    con = get_connection()
    cursor = con.cursor(dictionary=True)

    try:
        cursor.execute("SELECT COUNT(*) AS total FROM products")
        products = cursor.fetchone()["total"]

        cursor.execute("SELECT COUNT(*) AS total FROM users")
        customers = cursor.fetchone()["total"]

        cursor.execute("SELECT COUNT(*) AS total FROM guest_orders")
        orders = cursor.fetchone()["total"]

        cursor.execute("SELECT COUNT(*) AS total FROM feedback")
        feedback = cursor.fetchone()["total"]

        cursor.execute("SELECT name, email FROM users")
        customer_list = cursor.fetchall()

        cursor.execute("""
            SELECT id, customer_name, phone, total, order_date
            FROM guest_orders
            ORDER BY id DESC
        """)
        order_list = cursor.fetchall()

        cursor.execute("SELECT name, email, message FROM feedback")
        feedback_list = cursor.fetchall()

    finally:
        cursor.close()
        con.close()

    with open(os.path.join(BASE_DIR, "admin.html"), "r", encoding="utf-8") as file:
        html = file.read()

    return render_template_string(
        html,
        products=products,
        customers=customers,
        orders=orders,
        feedback=feedback,
        customer_list=customer_list,
        order_list=order_list,
        feedback_list=feedback_list
    )
@app.route("/<page>.html")
def pages(page):
    allowed = ["login", "cart", "about", "feedback"]

    if page in allowed:
        return send_from_directory(BASE_DIR, page + ".html")

    return "Page Not Found", 404


# CSS AND JAVASCRIPT
@app.route("/<filename>")
def static_files(filename):
    if filename in ["style.css", "script.js"]:
        return send_from_directory(BASE_DIR, filename)

    return "File Not Found", 404

from flask import Flask, send_from_directory, render_template_string, request, jsonify
from database import get_connection
from werkzeug.security import generate_password_hash, check_password_hash
import os

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY") or "local-development-only-change-this"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


# HOME PAGE
@app.route("/")
@app.route("/index.html")
def home():
    return send_from_directory(BASE_DIR, "index.html")


# PRODUCT PAGE
@app.route("/product.html")
def products():
    con = get_connection()
    cursor = con.cursor(dictionary=True)

    try:
        cursor.execute("SELECT * FROM products")
        toys = cursor.fetchall()
    finally:
        cursor.close()
        con.close()

    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Our Toy Products</title>
        <link rel="stylesheet" href="/style.css">
    </head>
    <body>
        <header>
            <h1>Our Toy Products</h1>
            <nav>
                <a href="/">Home</a>
                <a href="/login.html">Login</a>
                <a href="/product.html">Products</a>
                <a href="/cart.html">Cart</a>
                <a href="/about.html">About</a>
                <a href="/feedback.html">Feedback</a>
            </nav>
        </header>
        <section class="container">
            <h2>Available Toys</h2>
            <div class="products">
                {% for toy in toys %}
                <div class="card">
                    <img src="{{ toy.image }}" alt="{{ toy.name }}">
                    <h3>{{ toy.name }}</h3>
                    <p>₹{{ toy.price }}</p>
                    <button class="btn"
                    onclick="addToCart('{{ toy.name }}', {{ toy.price }})">
                    Add to Cart</button>
                </div>
                {% endfor %}
            </div>
        </section>
        <script src="/script.js"></script>
    </body>
    </html>
    """
    return render_template_string(html, toys=toys)


# USER REGISTRATION
@app.route("/register", methods=["POST"])
def register():
    data = request.get_json() or {}

    name = data.get("name", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not name or not email or len(password) < 6:
        return jsonify({
            "message": "Enter all details. Password must have at least 6 characters."
        }), 400

    con = get_connection()
    cursor = con.cursor()

    try:
        cursor.execute("SELECT id FROM users WHERE email = %s", (email,))

        if cursor.fetchone():
            return jsonify({"message": "Email already registered!"}), 409

        hashed_password = generate_password_hash(password)

        cursor.execute(
            "INSERT INTO users (name, email, password) VALUES (%s, %s, %s)",
            (name, email, hashed_password)
        )

        con.commit()
        return jsonify({"message": "Registration Successful!"})

    except Exception:
        con.rollback()
        return jsonify({"message": "Registration failed. Try again."}), 500

    finally:
        cursor.close()
        con.close()


# USER LOGIN
@app.route("/login", methods=["POST"])
def login():
    data = request.get_json() or {}

    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({"message": "Enter email and password"}), 400

    con = get_connection()
    cursor = con.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT id, name, password FROM users WHERE email = %s",
            (email,)
        )

        user = cursor.fetchone()

        if user and check_password_hash(user["password"], password):
            return jsonify({
                "message": "Login Successful! Welcome " + user["name"]
            })

        return jsonify({"message": "Invalid email or password"}), 401

    finally:
        cursor.close()
        con.close()


# GUEST ORDER
# CUSTOMER FEEDBACK
@app.route("/submit_feedback", methods=["POST"])
def submit_feedback():
    data = request.get_json() or {}

    name = data.get("name", "").strip()
    email = data.get("email", "").strip()
    message = data.get("message", "").strip()

    if not name or not email or not message:
        return jsonify({"message": "Please fill all fields!"}), 400

    con = get_connection()
    cursor = con.cursor()

    try:
        cursor.execute(
            "INSERT INTO feedback (name, email, message) VALUES (%s, %s, %s)",
            (name, email, message)
        )
        con.commit()

        return jsonify({"message": "Feedback Submitted Successfully!"})

    except Exception:
        con.rollback()
        return jsonify({"message": "Feedback submission failed!"}), 500

    finally:
        cursor.close()
        con.close()
@app.route("/place_order", methods=["POST"])

@app.route("/place_order", methods=["POST"])
def place_order():
    data = request.get_json() or {}

    name = data.get("name", "").strip()
    phone = data.get("phone", "").strip()
    cart = data.get("cart", [])

    if not name or len(phone) != 10 or not phone.isdigit():
        return jsonify({"message": "Enter valid name and 10 digit mobile number"}), 400

    if not isinstance(cart, list) or not cart:
        return jsonify({"message": "Your cart is empty"}), 400

    con = get_connection()
    cursor = con.cursor()

    try:
        total = 0

        for item in cart:
            product_name = item.get("name")
            price = float(item.get("price", 0))

            if not product_name or price < 0:
                raise ValueError("Invalid product")

            total += price

        cursor.execute(
            """INSERT INTO guest_orders
            (customer_name, phone, total)
            VALUES (%s, %s, %s)""",
            (name, phone, total)
        )

        order_id = cursor.lastrowid

        for item in cart:
            cursor.execute(
                """INSERT INTO guest_order_items
                (order_id, product_name, price, quantity)
                VALUES (%s, %s, %s, %s)""",
                (order_id, item["name"], float(item["price"]), 1)
            )

        con.commit()

        email_status = send_order_email(
            order_id, name, phone, cart, total
        )

        print("GMAIL STATUS:", email_status)

        return jsonify({
            "message": "Order Placed Successfully! Order ID: " + str(order_id)
        })

    except Exception as e:
        con.rollback()
        print("ORDER ERROR:", e)
        return jsonify({"message": "Order failed. Please try again."}), 500

    finally:
        cursor.close()
        con.close()

# OTHER PAGES
@app.route("/admin-logout")
def admin_logout():
    session.pop("is_admin", None)
    return redirect("/admin-login")
# ADMIN DASHBOARD
@app.route("/admin-login", methods=["GET", "POST"])
def admin_login():

    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if (
            username == os.environ.get("ADMIN_USERNAME")
            and password == os.environ.get("ADMIN_PASSWORD")
        ):
            session["is_admin"] = True
            return redirect("/admin.html")

        return "Invalid Username or Password"

    return """
    <h2>PS TOY SHOP - ADMIN LOGIN</h2>
    <form method="POST">
        <input type="text" name="username" placeholder="Username" required>
        <br><br>
        <input type="password" name="password" placeholder="Password" required>
        <br><br>
        <button type="submit">Login</button>
    </form>
    """
# ADMIN DASHBOARD
@app.route("/admin.html")

def admin():
    if not session.get("is_admin"):
        return redirect("/admin-login")

    con = get_connection()
    cursor = con.cursor(dictionary=True)

    try:
        cursor.execute("SELECT COUNT(*) AS total FROM products")
        products = cursor.fetchone()["total"]

        cursor.execute("SELECT COUNT(*) AS total FROM users")
        customers = cursor.fetchone()["total"]

        cursor.execute("SELECT COUNT(*) AS total FROM guest_orders")
        orders = cursor.fetchone()["total"]

        cursor.execute("SELECT COUNT(*) AS total FROM feedback")
        feedback = cursor.fetchone()["total"]

        # Total Sales
        cursor.execute("""
            SELECT COALESCE(SUM(total), 0) AS total_sales
            FROM guest_orders
        """)
        total_sales = cursor.fetchone()["total_sales"]

        # Monthly Sales
        cursor.execute("""
            SELECT
                DATE_FORMAT(order_date, '%b %Y') AS month_label,
                DATE_FORMAT(order_date, '%Y-%m') AS month_key,
                SUM(total) AS monthly_total
            FROM guest_orders
            GROUP BY month_key, month_label
            ORDER BY month_key
        """)
        monthly_sales = cursor.fetchall()

        customer_list = []
        order_list = []
        feedback_list = []

        cursor.execute("SELECT name, email FROM users")
        customer_list = cursor.fetchall()

        cursor.execute("""
            SELECT id, customer_name, phone, total, order_date
            FROM guest_orders
            ORDER BY id DESC
        """)
        order_list = cursor.fetchall()

        cursor.execute("SELECT name, email, message FROM feedback")
        feedback_list = cursor.fetchall()

    finally:
        cursor.close()
        con.close()

    sales_labels = [item["month_label"] for item in monthly_sales]
    sales_values = [float(item["monthly_total"]) for item in monthly_sales]

    with open(os.path.join(BASE_DIR, "admin.html"), "r", encoding="utf-8") as file:
        html = file.read()

    return render_template_string(
        html,
        products=products,
        customers=customers,
        orders=orders,
        feedback=feedback,
        total_sales=total_sales,
        sales_labels=sales_labels,
        sales_values=sales_values,
        customer_list=customer_list,
        order_list=order_list,
        feedback_list=feedback_list
    )

# ADMIN CLEAR OLD DATA
@app.route("/admin-clear-data", methods=["POST"])
def admin_clear_data():

    if not session.get("is_admin"):
        return jsonify({"message": "Unauthorized"}), 401

    if request.form.get("confirm_text") != "CLEAR DATA":
        return jsonify({"message": "Confirmation required"}), 400

    con = get_connection()
    cursor = con.cursor()

    try:
        cursor.execute("DELETE FROM guest_order_items")
        cursor.execute("DELETE FROM guest_orders")
        cursor.execute("DELETE FROM orders")
        cursor.execute("DELETE FROM users")
        cursor.execute("DELETE FROM feedback")

        con.commit()

        return jsonify({
            "message": "All old data cleared successfully!"
        })

    except Exception as e:
        con.rollback()
        print("CLEAR DATA ERROR:", e)
        return jsonify({"message": "Unable to clear data"}), 500

    finally:
        cursor.close()
        con.close()
@app.route("/<page>.html")
def pages(page):
    allowed = ["login", "cart", "about", "feedback"]

    if page in allowed:
        return send_from_directory(BASE_DIR, page + ".html")

    return "Page Not Found", 404


# CSS AND JAVASCRIPT
@app.route("/<filename>")
def static_files(filename):
    if filename in ["style.css", "script.js"]:
        return send_from_directory(BASE_DIR, filename)

    return "File Not Found", 404


# PRODUCT IMAGES
@app.route("/images/<filename>")
def product_images(filename):
    image_folder = os.path.join(BASE_DIR, "images")
    return send_from_directory(image_folder, filename)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)