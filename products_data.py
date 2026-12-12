"""
TayadeEshop Product Catalog
---------------------------
Edit product names, prices, categories, descriptions, or image paths here.
Images should be placed inside the `static/images/` folder.

After editing this file, run:
    python update_products.py
to update the SQLite database (`database.db`) with your changes.
"""

PRODUCTS = [
    {
        "id": 1,
        "name": "Samsung Galaxy S24 Smartphone",
        "price": 15999,
        "category": "Electronics",
        "description": (
            "Sleek 6.2-inch Full HD+ AMOLED display, 128GB internal storage, "
            "triple 50MP AI camera system, 5G connectivity, and all-day fast-charging battery."
        ),
        "image_path": "images/mobile.jpg",
    },
    {
        "id": 2,
        "name": "HP Pavilion Slim Ultrabook Laptop",
        "price": 54999,
        "category": "Computers",
        "description": (
            "14-inch anti-glare IPS display, 16GB RAM, 512GB NVMe SSD, backlit keyboard, "
            "and lightweight aluminum chassis built for work, study, and travel."
        ),
        "image_path": "images/laptop.jpg",
    },
    {
        "id": 3,
        "name": "Nike Air Stride Running Shoes",
        "price": 3499,
        "category": "Footwear",
        "description": (
            "Breathable engineered mesh upper with responsive foam cushioning and high-grip "
            "rubber outsole designed for daily running and all-day comfort."
        ),
        "image_path": "images/shoes.jpg",
    },
    {
        "id": 4,
        "name": "Sony WH-CH720 Wireless Headphones",
        "price": 6999,
        "category": "Audio",
        "description": (
            "Active noise cancellation, crisp studio-grade sound, Bluetooth 5.2 multipoint "
            "pairing, and up to 35 hours of battery life on a single charge."
        ),
        "image_path": "images/headphones.jpg",
    },
    {
        "id": 5,
        "name": "Titan Smart Pro AMOLED Watch",
        "price": 4499,
        "category": "Wearables",
        "description": (
            "1.43-inch bright AMOLED touchscreen, heart-rate and SpO2 tracking, 100+ sports "
            "modes, water resistance, and 7-day battery backup."
        ),
        "image_path": "images/watch.jpg",
    },
    {
        "id": 6,
        "name": "Urban Craft 28L Laptop Backpack",
        "price": 1799,
        "category": "Accessories",
        "description": (
            "Water-resistant polyester fabric with padded 15.6-inch laptop compartment, "
            "ergonomic shoulder straps, and organized front pockets for daily commute."
        ),
        "image_path": "images/backpack.jpg",
    },
]
