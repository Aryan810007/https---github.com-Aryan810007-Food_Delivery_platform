"""Create demo users, restaurants and menu items. Safe to run more than once."""
from app import app
from models import db, User, Restaurant, FoodItem

RESTAURANTS = [
    {
        "name": "Masala Junction", "cuisine": "North Indian", "rating": 4.6,
        "delivery_minutes": 32, "description": "Comforting Indian favourites made fresh.",
        "image_url": "https://images.unsplash.com/photo-1585937421612-70a008356fbe?auto=format&fit=crop&w=1000&q=80",
        "items": [
            ("Paneer Butter Masala", "Paneer in a creamy tomato gravy.", 220, "Main course"),
            ("Dal Tadka", "Yellow lentils tempered with spices.", 150, "Main course"),
            ("Butter Naan", "Soft naan brushed with butter.", 40, "Sides"),
            ("Veg Biryani", "Fragrant rice with vegetables and herbs.", 180, "Rice"),
        ],
    },
    {
        "name": "Green Bowl", "cuisine": "Healthy", "rating": 4.4,
        "delivery_minutes": 25, "description": "Fresh bowls, wraps and lighter meals.",
        "image_url": "https://images.unsplash.com/photo-1512621776951-a57141f2eefd?auto=format&fit=crop&w=1000&q=80",
        "items": [
            ("Power Salad Bowl", "Greens, chickpeas, vegetables and dressing.", 190, "Bowls"),
            ("Paneer Wrap", "Grilled paneer with crunchy vegetables.", 160, "Wraps"),
            ("Fruit Yogurt Cup", "Seasonal fruit with creamy yogurt.", 95, "Dessert"),
        ],
    },
    {
        "name": "Slice Street", "cuisine": "Pizza & Italian", "rating": 4.3,
        "delivery_minutes": 35, "description": "Pizza, pasta and crowd-pleasing sides.",
        "image_url": "https://images.unsplash.com/photo-1513104890138-7c749659a591?auto=format&fit=crop&w=1000&q=80",
        "items": [
            ("Margherita Pizza", "Classic cheese, tomato and basil.", 199, "Pizza"),
            ("Farmhouse Pizza", "Onion, capsicum, tomato and cheese.", 279, "Pizza"),
            ("White Sauce Pasta", "Creamy pasta with herbs.", 210, "Pasta"),
        ],
    },
    {
        "name": "Wok Express", "cuisine": "Asian", "rating": 4.2,
        "delivery_minutes": 30, "description": "Quick noodles, rice bowls and stir-fry.",
        "image_url": "https://images.unsplash.com/photo-1569718212165-3a8278d5f624?auto=format&fit=crop&w=1000&q=80",
        "items": [
            ("Veg Hakka Noodles", "Wok-tossed noodles and vegetables.", 160, "Noodles"),
            ("Chilli Paneer", "Paneer tossed in a tangy chilli sauce.", 210, "Starters"),
            ("Fried Rice", "Rice with vegetables and spring onion.", 150, "Rice"),
        ],
    },
]


with app.app_context():
    admin = User.query.filter_by(email="admin@example.com").first()
    if not admin:
        admin = User(name="Demo Admin", email="admin@example.com", role="admin")
        admin.set_password("Admin@12345")
        db.session.add(admin)

    customer = User.query.filter_by(email="customer@example.com").first()
    if not customer:
        customer = User(name="Demo Customer", email="customer@example.com", role="customer")
        customer.set_password("Customer@12345")
        db.session.add(customer)

    for data in RESTAURANTS:
        restaurant = Restaurant.query.filter_by(name=data["name"]).first()
        if not restaurant:
            restaurant = Restaurant(
                name=data["name"], cuisine=data["cuisine"], rating=data["rating"],
                delivery_minutes=data["delivery_minutes"], description=data["description"],
                image_url=data["image_url"]
            )
            db.session.add(restaurant)
            db.session.flush()
            for name, description, price, category in data["items"]:
                db.session.add(FoodItem(
                    restaurant_id=restaurant.id, name=name, description=description,
                    price=price, category=category
                ))
    db.session.commit()
    print("Demo data ready.")
    print("Admin: admin@example.com / Admin@12345")
    print("Customer: customer@example.com / Customer@12345")
    print("Change demo passwords before using this outside your local machine.")
