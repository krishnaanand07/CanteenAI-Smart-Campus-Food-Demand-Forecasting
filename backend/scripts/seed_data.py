"""
Safe, Idempotent Database Seeding Script
Seeds verified campus canteen food items and default administrator account.
Does not insert fabricated sales transactions or synthetic predictions.
"""

import sys
import os

# Put backend root on sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database.session import SessionLocal
from app.models.food_item import FoodItem
from app.models.inventory import InventoryItem
from app.models.user import User
from app.core.security import hash_password


SAMPLE_FOOD_ITEMS = [
    {
        "name": "Veg Thali",
        "category": "lunch",
        "description": "Steamed rice, 2 rotis, dal tadka, seasonal vegetable curry, curd and papad",
        "unit_price": 60.0,
        "initial_inventory": 150.0,
    },
    {
        "name": "Masala Dosa",
        "category": "breakfast",
        "description": "Crispy fermented crepe filled with spiced potato masala, served with coconut chutney & sambar",
        "unit_price": 45.0,
        "initial_inventory": 120.0,
    },
    {
        "name": "Veg Biryani",
        "category": "lunch",
        "description": "Aromatic basmati rice cooked with fresh seasonal vegetables and whole spices, served with raita",
        "unit_price": 80.0,
        "initial_inventory": 100.0,
    },
    {
        "name": "Paneer Kathi Roll",
        "category": "snacks",
        "description": "Warm paratha wrap rolled with grilled spiced paneer cubes, mint mayonnaise and crisp onions",
        "unit_price": 60.0,
        "initial_inventory": 80.0,
    },
    {
        "name": "Samosa (2 pcs)",
        "category": "snacks",
        "description": "Two golden-fried pastries stuffed with spiced potatoes and green peas, served with sweet-tangy chutney",
        "unit_price": 20.0,
        "initial_inventory": 200.0,
    },
    {
        "name": "Idli Vada Combo",
        "category": "breakfast",
        "description": "Two steamed rice cakes paired with one crispy medu vada, accompanied by hot sambar and fresh chutney",
        "unit_price": 45.0,
        "initial_inventory": 90.0,
    },
    {
        "name": "South Indian Meal",
        "category": "lunch",
        "description": "Traditional thali featuring hot rice, sambar, rasam, kootu, poriyal, curd and appalam",
        "unit_price": 60.0,
        "initial_inventory": 70.0,
    },
    {
        "name": "Filter Coffee / Tea",
        "category": "beverages",
        "description": "Freshly brewed South Indian filter coffee or spiced milk tea",
        "unit_price": 15.0,
        "initial_inventory": 250.0,
    },
]


def seed_database():
    db = SessionLocal()
    try:
        print("[*] Starting CanteenAI database seed operation...")

        # 1. Seed Default Administrator Account
        admin_email = "admin@canteenai.campus.edu"
        existing_admin = db.query(User).filter(User.email == admin_email).first()
        if not existing_admin:
            admin_user = User(
                email=admin_email,
                full_name="Prof. Rajesh Sharma",
                hashed_password=hash_password("Admin@12345"),
                role="canteen_admin",
            )
            db.add(admin_user)
            db.commit()
            print(f"[+] Created default administrator: {admin_email} (Password: Admin@12345)")
        else:
            print(f"[-] Administrator account '{admin_email}' already exists. Skipping.")

        # 2. Seed Standard Food Items & Inventory Entries
        items_added = 0
        for item_data in SAMPLE_FOOD_ITEMS:
            existing_item = db.query(FoodItem).filter(FoodItem.name == item_data["name"]).first()
            if not existing_item:
                new_item = FoodItem(
                    name=item_data["name"],
                    category=item_data["category"],
                    description=item_data["description"],
                    unit_price=item_data["unit_price"],
                    is_active=True,
                )
                db.add(new_item)
                db.commit()
                db.refresh(new_item)

                # Initialize inventory
                inv = InventoryItem(
                    food_item_id=new_item.id,
                    available_quantity=item_data["initial_inventory"],
                    unit="servings",
                )
                db.add(inv)
                db.commit()
                items_added += 1
                print(f"[+] Seeded item: {new_item.name} (INR {new_item.unit_price}) with inventory {inv.available_quantity} servings")
            else:
                print(f"[-] Food item '{item_data['name']}' already exists. Skipping.")

        print(f"[SUCCESS] Seeding completed successfully! Added {items_added} new items.")
    except Exception as e:
        db.rollback()
        print(f"[!] Error during seeding: {str(e)}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
