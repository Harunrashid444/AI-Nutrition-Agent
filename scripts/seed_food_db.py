"""
Seed the food_database PostgreSQL table with initial food items from IFCT/USDA.
Usage: python -m scripts.seed_food_db
"""
import asyncio
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.db.session import AsyncSessionLocal, init_db
from backend.db.models import FoodDatabase


SEED_DATA = [
    {
        "name": "Apple (raw)", "name_local": "Seb",
        "category": "Fruits", "source": "USDA",
        "per_100g": {"calories": 52, "protein_g": 0.3, "carbs_g": 14, "fat_g": 0.2, "fiber_g": 2.4,
                     "vitamins": {"C": 4.6, "B6": 0.04}, "minerals": {"potassium": 107}},
        "allergens": [],
    },
    {
        "name": "Banana (ripe)", "name_local": "Kela",
        "category": "Fruits", "source": "IFCT",
        "per_100g": {"calories": 89, "protein_g": 1.1, "carbs_g": 23, "fat_g": 0.3, "fiber_g": 2.6,
                     "vitamins": {"B6": 0.37, "C": 8.7}, "minerals": {"potassium": 358}},
        "allergens": [],
    },
    {
        "name": "Chicken Breast (cooked)", "name_local": "Murgi",
        "category": "Meat", "source": "USDA",
        "per_100g": {"calories": 165, "protein_g": 31, "carbs_g": 0, "fat_g": 3.6, "fiber_g": 0,
                     "vitamins": {"B12": 0.3, "B6": 0.9}, "minerals": {"iron": 1.04, "zinc": 1.0}},
        "allergens": [],
    },
    {
        "name": "Whole Milk", "name_local": "Doodh",
        "category": "Dairy", "source": "IFCT",
        "per_100g": {"calories": 61, "protein_g": 3.2, "carbs_g": 4.8, "fat_g": 3.3, "fiber_g": 0,
                     "vitamins": {"D": 1.2, "B12": 0.45, "A": 46}, "minerals": {"calcium": 113}},
        "allergens": ["lactose"],
    },
    {
        "name": "Brown Rice (cooked)", "name_local": "Lal Chawal",
        "category": "Cereals", "source": "IFCT",
        "per_100g": {"calories": 112, "protein_g": 2.6, "carbs_g": 23, "fat_g": 0.9, "fiber_g": 1.8,
                     "vitamins": {"B1": 0.1, "B3": 1.5}, "minerals": {"magnesium": 43, "iron": 0.5}},
        "allergens": [],
    },
    {
        "name": "Spinach (raw)", "name_local": "Palak",
        "category": "Vegetables", "source": "IFCT",
        "per_100g": {"calories": 23, "protein_g": 2.9, "carbs_g": 3.6, "fat_g": 0.4, "fiber_g": 2.2,
                     "vitamins": {"K": 483, "A": 469, "C": 28.1, "B9": 194}, "minerals": {"iron": 2.7, "calcium": 99}},
        "allergens": [],
    },
    {
        "name": "Masoor Dal (cooked)", "name_local": "Masoor Dal",
        "category": "Legumes", "source": "IFCT",
        "per_100g": {"calories": 116, "protein_g": 9, "carbs_g": 20, "fat_g": 0.4, "fiber_g": 8,
                     "vitamins": {"B9": 181, "B1": 0.17}, "minerals": {"iron": 3.3, "zinc": 1.4}},
        "allergens": [],
    },
    {
        "name": "Egg (whole, boiled)", "name_local": "Anda",
        "category": "Eggs", "source": "USDA",
        "per_100g": {"calories": 155, "protein_g": 13, "carbs_g": 1.1, "fat_g": 11, "fiber_g": 0,
                     "vitamins": {"D": 2.0, "B12": 1.11, "A": 140}, "minerals": {"iron": 1.2, "zinc": 1.3}},
        "allergens": ["egg"],
    },
    {
        "name": "Almonds (raw)", "name_local": "Badam",
        "category": "Nuts & Seeds", "source": "USDA",
        "per_100g": {"calories": 579, "protein_g": 21, "carbs_g": 22, "fat_g": 50, "fiber_g": 12.5,
                     "vitamins": {"E": 25.6}, "minerals": {"calcium": 264, "magnesium": 270, "iron": 3.7}},
        "allergens": ["tree_nuts"],
    },
    {
        "name": "Oats (dry)", "name_local": "Jaee",
        "category": "Cereals", "source": "USDA",
        "per_100g": {"calories": 389, "protein_g": 17, "carbs_g": 66, "fat_g": 7, "fiber_g": 10.6,
                     "vitamins": {"B1": 0.76, "B5": 1.35}, "minerals": {"iron": 4.7, "magnesium": 177, "zinc": 3.97}},
        "allergens": ["gluten"],
    },
]


async def seed():
    await init_db()
    async with AsyncSessionLocal() as db:
        for item in SEED_DATA:
            food = FoodDatabase(
                name=item["name"],
                name_local=item["name_local"],
                category=item["category"],
                source=item["source"],
                per_100g=item["per_100g"],
                allergens=item["allergens"],
            )
            db.add(food)
        await db.commit()
        print(f"✅ Seeded {len(SEED_DATA)} foods into food_database.")


if __name__ == "__main__":
    asyncio.run(seed())
