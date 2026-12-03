from datetime import datetime
from flask_login import UserMixin
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="customer")
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    orders = db.relationship("Order", back_populates="user", lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Restaurant(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    cuisine = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False, default="")
    rating = db.Column(db.Float, nullable=False, default=4.0)
    delivery_minutes = db.Column(db.Integer, nullable=False, default=30)
    image_url = db.Column(db.String(500), nullable=False, default="")
    is_active = db.Column(db.Boolean, nullable=False, default=True)

    menu_items = db.relationship("FoodItem", back_populates="restaurant", lazy=True)


class FoodItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    restaurant_id = db.Column(db.Integer, db.ForeignKey("restaurant.id"), nullable=False)
    name = db.Column(db.String(120), nullable=False)
    description = db.Column(db.String(300), nullable=False, default="")
    price = db.Column(db.Integer, nullable=False)  # price in whole INR
    category = db.Column(db.String(80), nullable=False, default="Main course")
    image_url = db.Column(db.String(500), nullable=False, default="")
    is_available = db.Column(db.Boolean, nullable=False, default=True)

    restaurant = db.relationship("Restaurant", back_populates="menu_items")


class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    restaurant_id = db.Column(db.Integer, db.ForeignKey("restaurant.id"), nullable=False)
    status = db.Column(db.String(30), nullable=False, default="Placed")
    delivery_address = db.Column(db.String(300), nullable=False, default="")
    subtotal = db.Column(db.Integer, nullable=False)
    tax = db.Column(db.Integer, nullable=False)
    platform_fee = db.Column(db.Integer, nullable=False)
    delivery_fee = db.Column(db.Integer, nullable=False)
    discount = db.Column(db.Integer, nullable=False, default=0)
    total = db.Column(db.Integer, nullable=False)
    estimated_minutes = db.Column(db.Integer, nullable=False, default=30)
    placed_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    delivered_at = db.Column(db.DateTime, nullable=True)

    user = db.relationship("User", back_populates="orders")
    restaurant = db.relationship("Restaurant")
    items = db.relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")
    events = db.relationship("OrderEvent", back_populates="order", cascade="all, delete-orphan",
                             order_by="OrderEvent.created_at")


class OrderItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("order.id"), nullable=False)
    food_name = db.Column(db.String(120), nullable=False)  # snapshot at purchase time
    unit_price = db.Column(db.Integer, nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    order = db.relationship("Order", back_populates="items")


class OrderEvent(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("order.id"), nullable=False)
    status = db.Column(db.String(30), nullable=False)
    note = db.Column(db.String(250), nullable=False, default="")
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    order = db.relationship("Order", back_populates="events")
