from datetime import datetime, timezone
import os
from datetime import datetime
from functools import wraps

from flask import Flask, render_template, request, redirect, url_for, flash, session, abort
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_wtf.csrf import CSRFProtect
from sqlalchemy import func
from werkzeug.security import generate_password_hash

from models import db, User, Restaurant, FoodItem, Order, OrderItem, OrderEvent

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
app = Flask(__name__, instance_relative_config=True)



os.makedirs(app.instance_path, exist_ok=True)

app.config.update(
    SECRET_KEY=os.environ.get("SECRET_KEY", "dev-only-change-this-secret-before-deployment"),
    SQLALCHEMY_DATABASE_URI=os.environ.get(
        "DATABASE_URL", "sqlite:///" + os.path.join(app.instance_path, "food_delivery.db")
    ),
    SQLALCHEMY_TRACK_MODIFICATIONS=False,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("COOKIE_SECURE", "0") == "1",
    MAX_CONTENT_LENGTH=2 * 1024 * 1024,
)

db.init_app(app)
csrf = CSRFProtect(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"
login_manager.login_message = "Please log in to continue."
login_manager.login_message_category = "info"

ORDER_STATUSES = ["Placed", "Confirmed", "Preparing", "Out for delivery", "Delivered", "Cancelled"]
TAX_RATE = 0.05
PLATFORM_FEE = 5
DELIVERY_FEE = 30


@login_manager.user_loader
def load_user(user_id):
    try:
        return db.session.get(User, int(user_id))
    except (TypeError, ValueError):
        return None


def admin_required(view):
    @wraps(view)
    @login_required
    def wrapped(*args, **kwargs):
        if current_user.role != "admin":
            abort(403)
        return view(*args, **kwargs)
    return wrapped


@app.template_filter("inr")
def inr(value):
    return f"₹{int(value or 0):,}"


@app.context_processor
def inject_globals():
    cart = session.get("cart", {})
    cart_count = sum(int(qty) for qty in cart.values()) if isinstance(cart, dict) else 0
    return {"cart_count": cart_count, "now": datetime.utcnow(), "order_statuses": ORDER_STATUSES}


def get_cart_details():
    cart = session.get("cart", {})
    if not isinstance(cart, dict):
        cart = {}
    details = []
    valid_cart = {}
    for food_id, quantity in cart.items():
        try:
            food_id, quantity = int(food_id), int(quantity)
        except (TypeError, ValueError):
            continue
        if quantity < 1 or quantity > 20:
            continue
        item = db.session.get(FoodItem, food_id)
        if item and item.is_available and item.restaurant.is_active:
            details.append({"food": item, "quantity": quantity, "line_total": item.price * quantity})
            valid_cart[str(food_id)] = quantity
    session["cart"] = valid_cart
    return details


def calculate_bill(subtotal):
    tax = round(subtotal * TAX_RATE)
    platform_fee = PLATFORM_FEE if subtotal else 0
    delivery_fee = DELIVERY_FEE if subtotal else 0
    discount = 0
    total = subtotal + tax + platform_fee + delivery_fee - discount
    return {
        "subtotal": subtotal, "tax": tax, "platform_fee": platform_fee,
        "delivery_fee": delivery_fee, "discount": discount, "total": total
    }


@app.route("/")
def index():
    restaurants = Restaurant.query.filter_by(is_active=True).order_by(Restaurant.rating.desc()).limit(6).all()
    return render_template("index.html", restaurants=restaurants)


@app.route("/restaurants")
def restaurants():
    search = request.args.get("q", "").strip()[:100]
    query = Restaurant.query.filter_by(is_active=True)
    if search:
        like = f"%{search}%"
        query = query.filter(db.or_(Restaurant.name.ilike(like), Restaurant.cuisine.ilike(like)))
    results = query.order_by(Restaurant.rating.desc()).all()
    return render_template("restaurants.html", restaurants=results, search=search)


@app.route("/restaurant/<int:restaurant_id>")
def restaurant_detail(restaurant_id):
    restaurant = db.get_or_404(Restaurant, restaurant_id)
    if not restaurant.is_active:
        abort(404)
    items = FoodItem.query.filter_by(restaurant_id=restaurant.id, is_available=True).order_by(FoodItem.category, FoodItem.name).all()
    return render_template("restaurant_detail.html", restaurant=restaurant, items=items)


@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("index"))
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if len(name) < 2 or len(name) > 100:
            flash("Name must be between 2 and 100 characters.", "error")
        elif len(email) > 150 or "@" not in email:
            flash("Enter a valid email address.", "error")
        elif len(password) < 8:
            flash("Password must contain at least 8 characters.", "error")
        elif User.query.filter_by(email=email).first():
            flash("An account with that email already exists.", "error")
        else:
            user = User(name=name, email=email, role="customer")
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            flash("Account created. You can now log in.", "success")
            return redirect(url_for("login"))
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("admin_dashboard") if current_user.role == "admin" else url_for("index"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            login_user(user, remember=False, fresh=True)
            flash(f"Welcome back, {user.name}!", "success")
            next_url = request.args.get("next", "")
            if next_url.startswith("/") and not next_url.startswith("//"):
                return redirect(next_url)
            return redirect(url_for("admin_dashboard") if user.role == "admin" else url_for("index"))
        flash("Email or password is incorrect.", "error")
    return render_template("login.html")


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    session.pop("cart", None)
    flash("You have been logged out.", "success")
    return redirect(url_for("index"))


@app.route("/cart")
def cart():
    items = get_cart_details()
    subtotal = sum(row["line_total"] for row in items)
    bill = calculate_bill(subtotal)
    restaurant_ids = {row["food"].restaurant_id for row in items}
    mixed_restaurants = len(restaurant_ids) > 1
    return render_template("cart.html", items=items, bill=bill, mixed_restaurants=mixed_restaurants)


@app.route("/cart/add/<int:food_id>", methods=["POST"])
def add_to_cart(food_id):
    food = db.get_or_404(FoodItem, food_id)
    if not food.is_available or not food.restaurant.is_active:
        flash("This menu item is currently unavailable.", "error")
        return redirect(url_for("restaurant_detail", restaurant_id=food.restaurant_id))
    cart_data = session.get("cart", {})
    cart_data = cart_data if isinstance(cart_data, dict) else {}
    current_qty = int(cart_data.get(str(food_id), 0))
    if current_qty >= 20:
        flash("You can add at most 20 of one item.", "error")
    else:
        # A cart is restricted to one restaurant per order.
        for existing_id in list(cart_data):
            existing = db.session.get(FoodItem, int(existing_id))
            if existing and existing.restaurant_id != food.restaurant_id:
                flash("Your cart contains another restaurant. Clear it before adding this item.", "error")
                return redirect(url_for("cart"))
        cart_data[str(food_id)] = current_qty + 1
        session["cart"] = cart_data
        flash(f"{food.name} added to your cart.", "success")
    return redirect(url_for("restaurant_detail", restaurant_id=food.restaurant_id))


@app.route("/cart/update", methods=["POST"])
def update_cart():
    new_cart = {}
    for key, value in request.form.items():
        if not key.startswith("qty_"):
            continue
        food_id = key[4:]
        try:
            qty = int(value)
            food = db.session.get(FoodItem, int(food_id))
        except (ValueError, TypeError):
            continue
        if food and food.is_available and 1 <= qty <= 20:
            new_cart[food_id] = qty
    # Keep a single restaurant per order.
    restaurant_ids = {db.session.get(FoodItem, int(fid)).restaurant_id for fid in new_cart
                      if db.session.get(FoodItem, int(fid))}
    if len(restaurant_ids) > 1:
        flash("A single order can contain items from one restaurant only.", "error")
    else:
        session["cart"] = new_cart
        flash("Cart updated.", "success")
    return redirect(url_for("cart"))


@app.route("/cart/clear", methods=["POST"])
def clear_cart():
    session["cart"] = {}
    flash("Your cart has been cleared.", "success")
    return redirect(url_for("cart"))


@app.route("/checkout", methods=["GET", "POST"])
@login_required
def checkout():
    items = get_cart_details()
    if not items:
        flash("Your cart is empty.", "info")
        return redirect(url_for("restaurants"))
    restaurant_ids = {row["food"].restaurant_id for row in items}
    if len(restaurant_ids) != 1:
        flash("Please keep items from one restaurant in your cart.", "error")
        return redirect(url_for("cart"))
    subtotal = sum(row["line_total"] for row in items)
    bill = calculate_bill(subtotal)
    restaurant = items[0]["food"].restaurant

    if request.method == "POST":
        address = request.form.get("address", "").strip()
        if len(address) < 8 or len(address) > 300:
            flash("Enter a delivery address between 8 and 300 characters.", "error")
            return render_template("checkout.html", items=items, bill=bill, restaurant=restaurant)
        # Re-read prices from the database on the server; never trust browser totals.
        subtotal = sum(row["food"].price * row["quantity"] for row in items)
        bill = calculate_bill(subtotal)
        order = Order(
            user_id=current_user.id,
            restaurant_id=restaurant.id,
            status="Placed", delivery_address=address,
            subtotal=bill["subtotal"], tax=bill["tax"], platform_fee=bill["platform_fee"],
            delivery_fee=bill["delivery_fee"], discount=bill["discount"], total=bill["total"],
            estimated_minutes=restaurant.delivery_minutes,
        )
        db.session.add(order)
        db.session.flush()
        for row in items:
            db.session.add(OrderItem(
                order_id=order.id, food_name=row["food"].name,
                unit_price=row["food"].price, quantity=row["quantity"]
            ))
        db.session.add(OrderEvent(order_id=order.id, status="Placed", note="Order placed by customer"))
        db.session.commit()
        session["cart"] = {}
        flash("Your order has been placed.", "success")
        return redirect(url_for("order_detail", order_id=order.id))
    return render_template("checkout.html", items=items, bill=bill, restaurant=restaurant)


@app.route("/orders")
@login_required
def orders():
    if current_user.role == "admin":
        user_orders = Order.query.order_by(Order.placed_at.desc()).limit(100).all()
    else:
        user_orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.placed_at.desc()).all()
    return render_template("orders.html", orders=user_orders)


@app.route("/orders/<int:order_id>")
@login_required
def order_detail(order_id):
    order = db.get_or_404(Order, order_id)
    if current_user.role != "admin" and order.user_id != current_user.id:
        abort(403)
    return render_template("order_detail.html", order=order)


@app.route("/admin")
@admin_required
def admin_dashboard():
    total_orders = Order.query.count()
    delivered_orders = Order.query.filter_by(status="Delivered").count()
    cancelled_orders = Order.query.filter_by(status="Cancelled").count()
    revenue = db.session.query(func.coalesce(func.sum(Order.total), 0)).filter(Order.status != "Cancelled").scalar()
    delivered_orders_for_avg = Order.query.filter(
        Order.status == "Delivered",
        Order.delivered_at.isnot(None)
    ).all()

    delivery_times = [
        (order.delivered_at - order.placed_at).total_seconds() / 60
        for order in delivered_orders_for_avg
    ]

    avg_delivery = (
        sum(delivery_times) / len(delivery_times)
        if delivery_times else None
    )
    delayed_count = 0
    delivered_with_times = Order.query.filter_by(status="Delivered").filter(Order.delivered_at.isnot(None)).all()
    for order in delivered_with_times:
        actual_minutes = (order.delivered_at - order.placed_at).total_seconds() / 60
        if actual_minutes > order.estimated_minutes:
            delayed_count += 1
    delay_rate = round(delayed_count / len(delivered_with_times) * 100, 1) if delivered_with_times else 0
    on_time_rate = round(100 - delay_rate, 1) if delivered_with_times else 0
    recent_orders = Order.query.order_by(Order.placed_at.desc()).limit(10).all()
    restaurant_stats = []
    for restaurant in Restaurant.query.filter_by(is_active=True).all():
        r_orders = Order.query.filter_by(restaurant_id=restaurant.id).filter(Order.status != "Cancelled").all()
        r_delivered = [o for o in r_orders if o.status == "Delivered" and o.delivered_at]
        avg = round(sum((o.delivered_at - o.placed_at).total_seconds()/60 for o in r_delivered) / len(r_delivered), 1) if r_delivered else None
        restaurant_stats.append({
            "name": restaurant.name,
            "orders": len(r_orders),
            "rating": restaurant.rating,
            "avg_minutes": avg,
        })
    restaurant_stats.sort(key=lambda x: x["orders"], reverse=True)
    status_counts = {status: Order.query.filter_by(status=status).count() for status in ORDER_STATUSES}
    return render_template(
        "admin_dashboard.html", total_orders=total_orders, delivered_orders=delivered_orders,
        cancelled_orders=cancelled_orders, revenue=revenue, avg_delivery=round(avg_delivery, 1) if avg_delivery else None,
        delay_rate=delay_rate, on_time_rate=on_time_rate, recent_orders=recent_orders,
        restaurant_stats=restaurant_stats, status_counts=status_counts
    )


@app.route("/admin/orders/<int:order_id>/status", methods=["POST"])
@admin_required
def update_order_status(order_id):
    order = db.get_or_404(Order, order_id)
    new_status = request.form.get("status", "")
    note = request.form.get("note", "").strip()[:250]
    allowed = {"Placed": ["Confirmed", "Cancelled"],
               "Confirmed": ["Preparing", "Cancelled"],
               "Preparing": ["Out for delivery", "Cancelled"],
               "Out for delivery": ["Delivered"],
               "Delivered": [], "Cancelled": []}
    if new_status not in allowed.get(order.status, []):
        flash(f"Cannot change order status from {order.status} to {new_status}.", "error")
    else:
        order.status = new_status
        if new_status == "Delivered":
            order.delivered_at = datetime.utcnow()
        db.session.add(OrderEvent(order_id=order.id, status=new_status, note=note or f"Status changed to {new_status}"))
        db.session.commit()
        flash("Order status updated.", "success")
    return redirect(request.referrer if request.referrer and request.referrer.startswith("/") else url_for("admin_dashboard"))


@app.errorhandler(403)
def forbidden(_error):
    return render_template("base_error.html", code=403, message="You do not have permission to view this page."), 403


@app.errorhandler(404)
def not_found(_error):
    return render_template("base_error.html", code=404, message="The page or record you requested could not be found."), 404


with app.app_context():
    db.create_all()


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG", "1") == "1")
