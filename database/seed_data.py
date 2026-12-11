"""
Idempotent database schema creation and realistic Indian recipe seed script.

Usage (from D:\\SMART-KITCHEN):
    python -m database.seed_data
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Dict, List, Tuple

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from sqlalchemy.orm import Session

from backend.database import Base, SessionLocal, engine
from backend.models.models import (
    CookingInstruction,
    Ingredient,
    Recipe,
    RecipeIngredient,
)

# (name, canonical_name, kannada_name, category, default_unit, est_price_inr, basis_qty, basis_unit, aliases, cal, prot, carb, fat, fibre)
INGREDIENTS_SEED: List[Tuple] = [
    ("Rice", "rice", "ಅಕ್ಕಿ", "Grains", "grams", 65.0, 1000.0, "grams", ["raw rice", "sona masoori", "basmati rice", "cooked rice"], 130, 2.7, 28.0, 0.3, 0.4),
    ("Rice Flour", "rice flour", "ಅಕ್ಕಿ ಹಿಟ್ಟು", "Grains", "grams", 55.0, 1000.0, "grams", ["akki hittu"], 366, 6.0, 80.0, 1.4, 2.4),
    ("Ragi Flour", "ragi flour", "ರಾಗಿ ಹಿಟ್ಟು", "Grains", "grams", 60.0, 1000.0, "grams", ["finger millet flour"], 328, 7.3, 72.0, 1.3, 3.6),
    ("Jowar Flour", "jowar flour", "ಜೋಳದ ಹಿಟ್ಟು", "Grains", "grams", 65.0, 1000.0, "grams", ["sorghum flour"], 349, 10.4, 72.6, 1.9, 6.7),
    ("Wheat Flour", "wheat flour", "ಗೋಧಿ ಹಿಟ್ಟು", "Grains", "grams", 50.0, 1000.0, "grams", ["atta", "whole wheat flour"], 340, 12.0, 71.0, 1.7, 10.7),
    ("Semolina", "semolina", "ರವೆ", "Grains", "grams", 55.0, 1000.0, "grams", ["rava", "sooji", "suji"], 360, 12.7, 72.8, 1.1, 3.9),
    ("Flattened Rice", "flattened rice", "ಅವಲಕ್ಕಿ", "Grains", "grams", 60.0, 1000.0, "grams", ["poha", "avalakki"], 346, 6.6, 77.3, 1.2, 2.0),
    ("Tomato", "tomato", "ಟೊಮೇಟೊ", "Vegetables", "pieces", 40.0, 1000.0, "grams", ["tomatoes"], 18, 0.9, 3.9, 0.2, 1.2),
    ("Onion", "onion", "ಈರುಳ್ಳಿ", "Vegetables", "pieces", 40.0, 1000.0, "grams", ["onions"], 40, 1.1, 9.3, 0.1, 1.7),
    ("Potato", "potato", "ಆಲೂಗಡ್ಡೆ", "Vegetables", "pieces", 35.0, 1000.0, "grams", ["potatoes", "aloo"], 77, 2.0, 17.5, 0.1, 2.2),
    ("Carrot", "carrot", "ಕ್ಯಾರೆಟ್", "Vegetables", "grams", 50.0, 1000.0, "grams", ["carrots"], 41, 0.9, 9.6, 0.2, 2.8),
    ("Green Peas", "green peas", "ಬಟಾಣಿ", "Vegetables", "grams", 90.0, 1000.0, "grams", ["peas", "matar"], 81, 5.4, 14.5, 0.4, 5.7),
    ("French Beans", "french beans", "ಹುರುಳಿಕಾಯಿ", "Vegetables", "grams", 70.0, 1000.0, "grams", ["beans", "green beans"], 31, 1.8, 7.0, 0.1, 3.4),
    ("Cauliflower", "cauliflower", "ಹೂಕೋಸು", "Vegetables", "grams", 50.0, 1000.0, "grams", ["gobi"], 25, 1.9, 5.0, 0.3, 2.0),
    ("Capsicum", "capsicum", "ದೊಣ್ಣೆ ಮೆಣಸಿನಕಾಯಿ", "Vegetables", "pieces", 70.0, 1000.0, "grams", ["bell pepper"], 26, 1.0, 6.0, 0.2, 2.1),
    ("Green Chilli", "green chilli", "ಹಸಿಮೆಣಸಿನಕಾಯಿ", "Vegetables", "pieces", 15.0, 100.0, "grams", ["green chillies", "chilli"], 40, 1.9, 8.8, 0.4, 1.5),
    ("Ginger", "ginger", "ಶುಂಠಿ", "Spices", "grams", 20.0, 100.0, "grams", ["adrak"], 80, 1.8, 17.8, 0.8, 2.0),
    ("Garlic", "garlic", "ಬೆಳ್ಳುಳ್ಳಿ", "Spices", "grams", 25.0, 100.0, "grams", ["lahsun"], 149, 6.4, 33.1, 0.5, 2.1),
    ("Coriander Leaves", "coriander leaves", "ಕೊತ್ತಂಬರಿ ಸೊಪ್ಪು", "Vegetables", "grams", 15.0, 100.0, "grams", ["cilantro", "coriander"], 23, 2.1, 3.7, 0.5, 2.8),
    ("Curry Leaves", "curry leaves", "ಕರಿಬೇವು", "Vegetables", "grams", 10.0, 50.0, "grams", ["kadi patta"], 108, 6.1, 18.7, 1.0, 6.4),
    ("Drumstick", "drumstick", "ನುಗ್ಗೆಕಾಯಿ", "Vegetables", "pieces", 60.0, 500.0, "grams", ["moringa"], 37, 2.1, 8.5, 0.2, 4.8),
    ("Brinjal", "brinjal", "ಬದನೆಕಾಯಿ", "Vegetables", "grams", 50.0, 1000.0, "grams", ["eggplant"], 25, 1.0, 5.9, 0.2, 3.0),
    ("Coconut", "coconut", "ತೆಂಗಿನಕಾಯಿ", "Fruits", "grams", 45.0, 250.0, "grams", ["grated coconut", "fresh coconut"], 354, 3.3, 15.2, 33.5, 9.0),
    ("Lemon", "lemon", "ನಿಂಬೆಹಣ್ಣು", "Fruits", "pieces", 8.0, 1.0, "pieces", ["lime"], 29, 1.1, 9.3, 0.3, 2.8),
    ("Egg", "egg", "ಮೊಟ್ಟೆ", "Eggs", "pieces", 7.0, 1.0, "pieces", ["eggs"], 155, 13.0, 1.1, 11.0, 0.0),
    ("Paneer", "paneer", "ಪನೀರ್", "Dairy", "grams", 95.0, 200.0, "grams", ["cottage cheese"], 265, 18.3, 1.2, 20.8, 0.0),
    ("Curd", "curd", "ಮೊಸರು", "Dairy", "millilitres", 45.0, 500.0, "millilitres", ["yogurt", "yoghurt"], 60, 3.5, 4.7, 3.3, 0.0),
    ("Milk", "milk", "ಹಾಲು", "Dairy", "millilitres", 30.0, 500.0, "millilitres", [], 62, 3.2, 4.8, 3.5, 0.0),
    ("Ghee", "ghee", "ತುಪ್ಪ", "Oils", "millilitres", 140.0, 200.0, "millilitres", ["clarified butter"], 900, 0.0, 0.0, 99.5, 0.0),
    ("Butter", "butter", "ಬೆಣ್ಣೆ", "Dairy", "grams", 55.0, 100.0, "grams", [], 717, 0.9, 0.1, 81.0, 0.0),
    ("Cooking Oil", "cooking oil", "ಎಣ್ಣೆ", "Oils", "millilitres", 145.0, 1000.0, "millilitres", ["oil", "vegetable oil", "sunflower oil"], 884, 0.0, 0.0, 100.0, 0.0),
    ("Toor Dal", "toor dal", "ತೊಗರಿ ಬೇಳೆ", "Pulses", "grams", 150.0, 1000.0, "grams", ["tuvar dal", "pigeon pea"], 343, 22.3, 62.8, 1.5, 15.0),
    ("Moong Dal", "moong dal", "ಹೆಸರು ಬೇಳೆ", "Pulses", "grams", 140.0, 1000.0, "grams", ["split yellow moong"], 347, 24.5, 59.9, 1.2, 16.3),
    ("Urad Dal", "urad dal", "ಉದ್ದಿನ ಬೇಳೆ", "Pulses", "grams", 150.0, 1000.0, "grams", ["black gram split"], 341, 25.2, 58.9, 1.4, 18.3),
    ("Chana Dal", "chana dal", "ಕಡಲೆ ಬೇಳೆ", "Pulses", "grams", 110.0, 1000.0, "grams", ["bengal gram"], 364, 20.8, 59.8, 5.3, 15.0),
    ("Chickpeas", "chickpeas", "ಕಡಲೆ ಕಾಳು", "Pulses", "grams", 130.0, 1000.0, "grams", ["kabuli chana", "chole"], 364, 19.3, 60.7, 6.0, 17.4),
    ("Peanuts", "peanuts", "ಶೇಂಗಾ", "Pulses", "grams", 140.0, 1000.0, "grams", ["groundnuts"], 567, 25.8, 16.1, 49.2, 8.5),
    ("Salt", "salt", "ಉಪ್ಪು", "Spices", "grams", 25.0, 1000.0, "grams", [], 0, 0, 0, 0, 0),
    ("Black Pepper", "black pepper", "ಕಾಳುಮೆಣಸು", "Spices", "grams", 80.0, 100.0, "grams", ["pepper", "pepper powder"], 251, 10.4, 63.9, 3.3, 25.3),
    ("Turmeric Powder", "turmeric powder", "ಅರಿಶಿನ", "Spices", "grams", 35.0, 100.0, "grams", ["turmeric", "haldi"], 312, 9.7, 67.1, 3.2, 22.7),
    ("Red Chilli Powder", "red chilli powder", "ಮೆಣಸಿನ ಪುಡಿ", "Spices", "grams", 45.0, 100.0, "grams", ["chilli powder"], 282, 13.5, 49.7, 14.3, 34.8),
    ("Mustard Seeds", "mustard seeds", "ಸಾಸಿವೆ", "Spices", "grams", 25.0, 100.0, "grams", ["rai"], 508, 26.1, 28.1, 36.2, 12.2),
    ("Cumin Seeds", "cumin seeds", "ಜೀರಿಗೆ", "Spices", "grams", 60.0, 100.0, "grams", ["jeera"], 375, 17.8, 44.2, 22.3, 10.5),
    ("Tamarind", "tamarind", "ಹುಣಸೆಹಣ್ಣು", "Spices", "grams", 30.0, 100.0, "grams", ["imli"], 239, 2.8, 62.5, 0.6, 5.1),
    ("Jaggery", "jaggery", "ಬೆಲ್ಲ", "Other", "grams", 70.0, 1000.0, "grams", ["gud"], 383, 0.4, 98.0, 0.1, 0.0),
    ("Garam Masala", "garam masala", "ಗರಂ ಮಸಾಲಾ", "Spices", "grams", 75.0, 100.0, "grams", [], 379, 13.0, 50.0, 15.0, 20.0),
    ("Sambar Powder", "sambar powder", "ಸಾಂಬಾರ್ ಪುಡಿ", "Spices", "grams", 65.0, 100.0, "grams", [], 310, 11.0, 55.0, 7.0, 18.0),
    ("Bisi Bele Bath Powder", "bisi bele bath powder", "ಬಿಸಿಬೇಳೆ ಬಾತ್ ಪುಡಿ", "Spices", "grams", 70.0, 100.0, "grams", [], 320, 11.5, 52.0, 8.0, 16.0),
    ("Puliyogare Powder", "puliyogare powder", "ಪುಳಿಯೋಗರೆ ಪುಡಿ", "Spices", "grams", 65.0, 100.0, "grams", [], 340, 10.0, 50.0, 10.0, 12.0),
    ("Asafoetida", "asafoetida", "ಇಂಗು", "Spices", "grams", 90.0, 50.0, "grams", ["hing"], 297, 4.0, 67.8, 1.1, 4.1),
    ("Cashews", "cashews", "ಗೋಡಂಬಿ", "Other", "grams", 110.0, 100.0, "grams", ["cashew", "kaju"], 553, 18.2, 30.2, 43.9, 3.3),
    ("Soy Sauce", "soy sauce", "ಸೋಯಾ ಸಾಸ್", "Other", "millilitres", 65.0, 200.0, "millilitres", [], 53, 8.1, 4.9, 0.6, 0.8),
    ("Sugar", "sugar", "ಸಕ್ಕರೆ", "Other", "grams", 45.0, 1000.0, "grams", [], 387, 0.0, 100.0, 0.0, 0.0),
    ("Chicken", "chicken", "ಚಿಕನ್", "Meat", "grams", 240.0, 1000.0, "grams", [], 239, 27.0, 0.0, 14.0, 0.0),
    ("Apple", "apple", "ಸೇಬು", "Fruits", "pieces", 160.0, 1000.0, "grams", [], 52, 0.3, 13.8, 0.2, 2.4),
    ("Banana", "banana", "ಬಾಳೆಹಣ್ಣು", "Fruits", "pieces", 60.0, 1000.0, "grams", [], 89, 1.1, 22.8, 0.3, 2.6),
]


def _recipe(
    name: str,
    kannada_name: str,
    slug: str,
    description: str,
    cuisine: str,
    meal_type: str,
    diet_type: str,
    prep: int,
    cook: int,
    diff: str,
    servings: int,
    cost: float,
    cal: float,
    prot: float,
    carb: float,
    fat: float,
    fibre: float,
    pop: int,
    healthy: bool,
    budget: bool,
    img: str,
    ingredients: List[Tuple],  # (name, qty, unit, is_optional, is_essential)
    steps: List[Tuple],        # (text, kannada_text, mins)
) -> Dict:
    return {
        "name": name,
        "kannada_name": kannada_name,
        "slug": slug,
        "description": description,
        "cuisine": cuisine,
        "meal_type": meal_type,
        "diet_type": diet_type,
        "prep_time_minutes": prep,
        "cook_time_minutes": cook,
        "difficulty": diff,
        "default_servings": servings,
        "estimated_cost_inr": cost,
        "calories_per_serving": cal,
        "protein_g": prot,
        "carbs_g": carb,
        "fat_g": fat,
        "fibre_g": fibre,
        "popularity_score": pop,
        "is_healthy": healthy,
        "is_budget_friendly": budget,
        "image_url": img,
        "ingredients": ingredients,
        "steps": steps,
    }


RECIPES_SEED: List[Dict] = [
    # --- KARNATAKA RECIPES ---
    _recipe(
        "Bisi Bele Bath", "ಬಿಸಿಬೇಳೆ ಬಾತ್", "bisi-bele-bath",
        "Iconic Karnataka spiced rice and lentil medley simmered with vegetables, tamarind, and aromatic Bisi Bele Bath masala.",
        "Karnataka", "Lunch", "Vegetarian", 15, 30, "Medium", 2, 85.0, 380, 11.5, 62.0, 9.0, 7.5, 96, True, True,
        "https://images.unsplash.com/photo-1630383249896-424e482df921?auto=format&fit=crop&w=900&q=80",
        [
            ("Rice", 150, "grams", False, True),
            ("Toor Dal", 75, "grams", False, True),
            ("Carrot", 60, "grams", False, False),
            ("French Beans", 50, "grams", False, False),
            ("Onion", 1, "pieces", False, False),
            ("Tomato", 1, "pieces", False, False),
            ("Tamarind", 15, "grams", False, True),
            ("Bisi Bele Bath Powder", 15, "grams", False, True),
            ("Ghee", 20, "millilitres", False, False),
            ("Mustard Seeds", 5, "grams", False, False),
            ("Curry Leaves", 5, "grams", True, False),
            ("Cashews", 15, "grams", True, False),
            ("Salt", 8, "grams", False, True),
        ],
        [
            ("Wash rice and toor dal, then pressure cook together with 3.5 cups water and a pinch of turmeric until soft.", "ಅಕ್ಕಿ ಮತ್ತು ತೊಗರಿ ಬೇಳೆಯನ್ನು ತೊಳೆದು ಮೃದುವಾಗುವವರೆಗೆ ಬೇಯಿಸಿ.", 12),
            ("Soak tamarind in warm water and extract thick tamarind pulp.", "ಹುಣಸೆಹಣ್ಣನ್ನು ಬಿಸಿ ನೀರಿನಲ್ಲಿ ನೆನೆಸಿ ರಸ ತೆಗೆಯಿರಿ.", 5),
            ("Cook chopped carrot, beans, onion, and tomato in a pan with tamarind extract, salt, and Bisi Bele Bath powder.", "ಕತ್ತರಿಸಿದ ತರಕಾರಿಗಳನ್ನು ಹುಣಸೆ ರಸ ಮತ್ತು ಬಿಸಿಬೇಳೆ ಬಾತ್ ಪುಡಿಯೊಂದಿಗೆ ಬೇಯಿಸಿ.", 10),
            ("Combine cooked rice-dal with the spiced vegetable mixture and simmer for 5 minutes.", "ಬೇಯಿಸಿದ ಅನ್ನ-ಬೇಳೆಯನ್ನು ತರಕಾರಿ ಮಿಶ್ರಣಕ್ಕೆ ಸೇರಿಸಿ ಕುದಿಸಿ.", 5),
            ("Prepare tempering in ghee with mustard seeds, curry leaves, and cashews; pour over hot Bisi Bele Bath and serve.", "ತುಪ್ಪದಲ್ಲಿ ಸಾಸಿವೆ, ಕರಿಬೇವು ಮತ್ತು ಗೋಡಂಬಿ ಒಗ್ಗರಣೆ ಹಾಕಿ ಬಡಿಸಿ.", 3),
        ],
    ),
    _recipe(
        "Ragi Mudde", "ರಾಗಿ ಮುದ್ದೆ", "ragi-mudde",
        "Wholesome Karnataka finger millet balls rich in calcium and fibre, traditionally paired with sambar or saaru.",
        "Karnataka", "Lunch", "Vegan", 5, 15, "Medium", 2, 35.0, 260, 6.2, 54.0, 1.5, 5.2, 88, True, True,
        "https://images.unsplash.com/photo-1589302168068-964664d93dc0?auto=format&fit=crop&w=900&q=80",
        [
            ("Ragi Flour", 180, "grams", False, True),
            ("Salt", 3, "grams", False, True),
            ("Ghee", 10, "millilitres", True, False),
        ],
        [
            ("Bring 2.5 cups of water with salt and a teaspoon of ghee to a rolling boil.", "2.5 ಕಪ್ ನೀರಿಗೆ ಉಪ್ಪು ಮತ್ತು ಸ್ವಲ್ಪ ತುಪ್ಪ ಸೇರಿಸಿ ಕುದಿಸಿ.", 5),
            ("Slowly sprinkle ragi flour while stirring continuously with a wooden stick (mudde kolu) to avoid lumps.", "ಗಂಟುಗಳಾಗದಂತೆ ನಿರಂತರವಾಗಿ ಕಲಕುತ್ತಾ ರಾಗಿ ಹಿಟ್ಟನ್ನು ನಿಧಾನವಾಗಿ ಸೇರಿಸಿ.", 5),
            ("Cover and steam on low heat for 4 minutes until the dough turns glossy.", "ಮುಚ್ಚಳ ಮುಚ್ಚಿ ಕಡಿಮೆ ಉರಿಯಲ್ಲಿ 4 ನಿಮಿಷ ಬೇಯಿಸಿ.", 4),
            ("Wet your palms with water and roll the warm dough into smooth round mudde balls.", "ಕೈಗಳಿಗೆ ನೀರು ಹಚ್ಚಿಕೊಂಡು ಬಿಸಿ ಮುದ್ದೆಗಳನ್ನು ಉಂಡೆ ಕಟ್ಟಿ.", 3),
        ],
    ),
    _recipe(
        "Akki Rotti", "ಅಕ್ಕಿ ರೊಟ್ಟಿ", "akki-rotti",
        "Crisp spiced Karnataka rice-flour flatbreads loaded with onions, green chillies, cumin, and fresh coriander.",
        "Karnataka", "Breakfast", "Vegan", 10, 15, "Easy", 2, 45.0, 290, 5.5, 50.0, 7.0, 3.2, 90, True, True,
        "https://images.unsplash.com/photo-1601050690597-df0568f70950?auto=format&fit=crop&w=900&q=80",
        [
            ("Rice Flour", 200, "grams", False, True),
            ("Onion", 1, "pieces", False, True),
            ("Green Chilli", 2, "pieces", False, True),
            ("Cumin Seeds", 5, "grams", False, False),
            ("Coriander Leaves", 15, "grams", False, False),
            ("Curry Leaves", 5, "grams", True, False),
            ("Coconut", 30, "grams", True, False),
            ("Cooking Oil", 20, "millilitres", False, True),
            ("Salt", 5, "grams", False, True),
        ],
        [
            ("Combine rice flour, finely chopped onion, green chilli, cumin seeds, coriander leaves, and salt in a bowl.", "ಅಕ್ಕಿ ಹಿಟ್ಟಿಗೆ ಸಣ್ಣಗೆ ಹೆಚ್ಚಿದ ಈರುಳ್ಳಿ, ಹಸಿಮೆಣಸಿನಕಾಯಿ, ಜೀರಿಗೆ, ಕೊತ್ತಂಬರಿ ಮತ್ತು ಉಪ್ಪು ಸೇರಿಸಿ.", 5),
            ("Add warm water gradually and knead into a soft, pliable dough.", "ಸ್ವಲ್ಪ ಬಿಸಿ ನೀರು ಸೇರಿಸಿ ಮೃದುವಾದ ಹಿಟ್ಟು ಕಲಸಿ.", 5),
            ("Pat a portion of dough thinly onto a greased parchment sheet or tawa.", "ಎಣ್ಣೆ ಸವರಿದ ತವಾ ಮೇಲೆ ಹಿಟ್ಟನ್ನು ತೆಳುವಾಗಿ ತಟ್ಟಿ.", 3),
            ("Cook on medium heat with a drizzle of oil until golden brown spots appear on both sides.", "ಎರಡೂ ಬದಿಗಳಲ್ಲಿ ಎಣ್ಣೆ ಹಾಕಿ ಗರಿಗರಿಯಾಗುವವರೆಗೆ ಬೇಯಿಸಿ.", 7),
        ],
    ),
    _recipe(
        "Puliyogare", "ಪುಳಿಯೋಗರೆ", "puliyogare",
        "Tangy, nutty, and aromatic Karnataka temple-style tamarind rice tempered with peanuts and sesame spices.",
        "Karnataka", "Lunch", "Vegan", 10, 20, "Easy", 2, 65.0, 395, 8.2, 60.0, 13.5, 3.8, 93, False, True,
        "https://images.unsplash.com/photo-1596797038530-2c107229654b?auto=format&fit=crop&w=900&q=80",
        [
            ("Rice", 200, "grams", False, True),
            ("Tamarind", 25, "grams", False, True),
            ("Puliyogare Powder", 20, "grams", False, True),
            ("Peanuts", 35, "grams", False, False),
            ("Jaggery", 10, "grams", False, False),
            ("Mustard Seeds", 5, "grams", False, False),
            ("Turmeric Powder", 3, "grams", False, False),
            ("Curry Leaves", 5, "grams", True, False),
            ("Cooking Oil", 25, "millilitres", False, True),
            ("Salt", 6, "grams", False, True),
        ],
        [
            ("Cook rice so each grain stays separate, then spread it on a plate to cool.", "ಅಕ್ಕಿಯನ್ನು ಉದುರುದುರಾಗಿ ಬೇಯಿಸಿ ತಣ್ಣಗಾಗಲು ಬಿಡಿ.", 12),
            ("Heat oil in a kadai; crackle mustard seeds, fry peanuts until crisp, and add curry leaves and turmeric.", "ಎಣ್ಣೆಯಲ್ಲಿ ಸಾಸಿವೆ, ಶೇಂಗಾ, ಕರಿಬೇವು ಮತ್ತು ಅರಿಶಿನ ಹಾಕಿ ಹುರಿಯಿರಿ.", 4),
            ("Pour tamarind extract, jaggery, salt, and Puliyogare powder; simmer until thick and glossy.", "ಹುಣಸೆ ರಸ, ಬೆಲ್ಲ, ಉಪ್ಪು ಮತ್ತು ಪುಳಿಯೋಗರೆ ಪುಡಿ ಸೇರಿಸಿ ಗಟ್ಟಿಯಾಗುವವರೆಗೆ ಕುದಿಸಿ.", 6),
            ("Gently fold the cooked rice into the tamarind paste (gojju) and serve.", "ಬೇಯಿಸಿದ ಅನ್ನವನ್ನು ಗೊಜ್ಜಿನೊಂದಿಗೆ ಚೆನ್ನಾಗಿ ಕಲಸಿ ಬಡಿಸಿ.", 3),
        ],
    ),
    _recipe(
        "Vegetable Palav", "ತರಕಾರಿ ಪಲಾವ್", "vegetable-palav",
        "Fragrant Karnataka-style green masala vegetable pulao bursting with fresh herbs and mixed vegetables.",
        "Karnataka", "Lunch", "Vegan", 15, 20, "Medium", 2, 75.0, 350, 7.5, 58.0, 9.5, 5.0, 91, True, True,
        "https://images.unsplash.com/photo-1563379091339-03b21ab4a4f8?auto=format&fit=crop&w=900&q=80",
        [
            ("Rice", 200, "grams", False, True),
            ("Onion", 1, "pieces", False, True),
            ("Tomato", 1, "pieces", False, False),
            ("Carrot", 60, "grams", False, False),
            ("Green Peas", 50, "grams", False, False),
            ("French Beans", 50, "grams", False, False),
            ("Green Chilli", 2, "pieces", False, True),
            ("Ginger", 10, "grams", False, False),
            ("Garlic", 10, "grams", False, False),
            ("Coriander Leaves", 20, "grams", False, False),
            ("Cooking Oil", 20, "millilitres", False, True),
            ("Garam Masala", 5, "grams", False, False),
            ("Salt", 7, "grams", False, True),
        ],
        [
            ("Grind coriander leaves, green chillies, ginger, and garlic into a vibrant green paste.", "ಕೊತ್ತಂಬರಿ ಸೊಪ್ಪು, ಹಸಿಮೆಣಸಿನಕಾಯಿ, ಶುಂಠಿ ಮತ್ತು ಬೆಳ್ಳುಳ್ಳಿಯನ್ನು ನುಣ್ಣಗೆ ರುಬ್ಬಿಕೊಳ್ಳಿ.", 5),
            ("Saute sliced onions in oil, then add the green paste and chopped tomatoes.", "ಎಣ್ಣೆಯಲ್ಲಿ ಈರುಳ್ಳಿ ಹುರಿದು, ರುಬ್ಬಿದ ಮಸಾಲೆ ಮತ್ತು ಟೊಮೇಟೊ ಸೇರಿಸಿ.", 5),
            ("Toss in carrot, beans, peas, garam masala, and soaked rice.", "ಕತ್ತರಿಸಿದ ತರಕಾರಿ, ಗರಂ ಮಸಾಲಾ ಮತ್ತು ನೆನೆಸಿದ ಅಕ್ಕಿಯನ್ನು ಸೇರಿಸಿ.", 4),
            ("Add 2 cups water and salt; pressure cook for 2 whistles and fluff gently.", "2 ಕಪ್ ನೀರು ಮತ್ತು ಉಪ್ಪು ಹಾಕಿ 2 ಸೀಟಿ ಕೂಗಿಸಿ.", 12),
        ],
    ),
    _recipe(
        "Neer Dosa", "ನೀರ್ ದೋಸೆ", "neer-dosa",
        "Delicate, lacy Mangalorean-Karnataka rice crepes made from a thin rice-coconut batter.",
        "Karnataka", "Breakfast", "Vegan", 10, 15, "Easy", 2, 40.0, 240, 4.5, 44.0, 4.8, 1.5, 89, True, True,
        "https://images.unsplash.com/photo-1668236543090-82eba5ee5976?auto=format&fit=crop&w=900&q=80",
        [
            ("Rice", 200, "grams", False, True),
            ("Coconut", 40, "grams", True, False),
            ("Salt", 5, "grams", False, True),
            ("Cooking Oil", 10, "millilitres", False, False),
        ],
        [
            ("Soak rice for 3-4 hours, then grind with grated coconut and water into a smooth, watery batter.", "ಅಕ್ಕಿಯನ್ನು 3 ಗಂಟೆ ನೆನೆಸಿ ತೆಂಗಿನಕಾಯಿಯೊಂದಿಗೆ ತೆಳುವಾದ ಹಿಟ್ಟಾಗಿ ರುಬ್ಬಿ.", 8),
            ("Add salt and adjust water until the batter flows like thin buttermilk.", "ಉಪ್ಪು ಮತ್ತು ನೀರು ಸೇರಿಸಿ ಮಜ್ಜಿಗೆಯಂತೆ ತೆಳುವಾಗಿಸಿ.", 2),
            ("Pour a ladleful from the outer edge inward onto a hot lightly oiled tawa; cover for 1 minute and fold.", "ಬಿಸಿ ತವಾ ಮೇಲೆ ತೆಳುವಾಗಿ ಸುರಿದು 1 ನಿಮಿಷ ಮುಚ್ಚಿ ಬೇಯಿಸಿ ಮಡಚಿ.", 10),
        ],
    ),
    _recipe(
        "Maddur Vada", "ಮದ್ದೂರು ವಡೆ", "maddur-vada",
        "Crunchy, savoury Karnataka tea-time snack fritters made with rice flour, semolina, and caramelized onions.",
        "Karnataka", "Snacks", "Vegan", 15, 15, "Medium", 2, 50.0, 320, 6.8, 42.0, 14.0, 2.8, 86, False, True,
        "https://images.unsplash.com/photo-1626132647523-66f5bf380027?auto=format&fit=crop&w=900&q=80",
        [
            ("Rice Flour", 100, "grams", False, True),
            ("Semolina", 60, "grams", False, True),
            ("Onion", 2, "pieces", False, True),
            ("Green Chilli", 2, "pieces", False, True),
            ("Curry Leaves", 8, "grams", False, False),
            ("Coriander Leaves", 10, "grams", True, False),
            ("Cooking Oil", 100, "millilitres", False, True),
            ("Salt", 5, "grams", False, True),
        ],
        [
            ("Mix rice flour, semolina, thinly sliced onions, green chillies, curry leaves, salt, and 2 tbsp hot oil.", "ಅಕ್ಕಿ ಹಿಟ್ಟು, ರವೆ, ಈರುಳ್ಳಿ, ಹಸಿಮೆಣಸಿನಕಾಯಿ, ಕರಿಬೇವು, ಉಪ್ಪು ಮತ್ತು ಬಿಸಿ ಎಣ್ಣೆ ಕಲಸಿ.", 6),
            ("Sprinkle minimal water to bind into a stiff dough.", "ಸ್ವಲ್ಪವೇ ನೀರು ಚಿಮುಕಿಸಿ ಗಟ್ಟಿ ಹಿಟ್ಟು ಕಲಸಿ.", 4),
            ("Flatten small balls into thin discs and deep-fry on medium heat until crisp and golden.", "ಚಿಕ್ಕ ಉಂಡೆಗಳನ್ನು ತಟ್ಟಿ ಮಧ್ಯಮ ಉರಿಯಲ್ಲಿ ಗರಿಗರಿಯಾಗುವವರೆಗೆ ಕರಿಯಿರಿ.", 12),
        ],
    ),
    _recipe(
        "Jolada Rotti", "ಜೋಳದ ರೊಟ್ಟಿ", "jolada-rotti",
        "Traditional North Karnataka gluten-free sorghum flatbreads that pair wonderfully with spicy curries.",
        "Karnataka", "Dinner", "Vegan", 10, 15, "Medium", 2, 35.0, 250, 7.0, 51.0, 1.5, 4.5, 84, True, True,
        "https://images.unsplash.com/photo-1565557623262-b51c2513a641?auto=format&fit=crop&w=900&q=80",
        [
            ("Jowar Flour", 180, "grams", False, True),
            ("Salt", 3, "grams", False, True),
        ],
        [
            ("Pour boiling water into jowar flour with salt and mix with a spoon until cool enough to knead.", "ಜೋಳದ ಹಿಟ್ಟಿಗೆ ಕುದಿಯುವ ನೀರು ಮತ್ತು ಉಪ್ಪು ಹಾಕಿ ಚೆನ್ನಾಗಿ ಕಲಸಿ.", 5),
            ("Knead thoroughly for 5 minutes until smooth and elastic.", "ಹಿಟ್ಟನ್ನು 5 ನಿಮಿಷ ಮೃದುವಾಗಿ ನಾದಿಕೊಳ್ಳಿ.", 5),
            ("Pat into thin circular rottis using dry flour, cook on a hot tawa wiping the top with a damp cloth.", "ತೆಳುವಾಗಿ ತಟ್ಟಿ ತವಾ ಮೇಲೆ ಎರಡೂ ಬದಿ ಬೇಯಿಸಿ.", 10),
        ],
    ),

    # --- SOUTH INDIAN RECIPES ---
    _recipe(
        "Idli", "ಇಡ್ಲಿ", "idli",
        "Soft, pillowy steamed South Indian rice and lentil cakes—light, probiotic, and wholesome for breakfast.",
        "South Indian", "Breakfast", "Vegan", 15, 15, "Easy", 2, 40.0, 210, 7.0, 42.0, 1.2, 2.4, 98, True, True,
        "https://images.unsplash.com/photo-1589301760014-d929f3979dbc?auto=format&fit=crop&w=900&q=80",
        [
            ("Rice", 150, "grams", False, True),
            ("Urad Dal", 50, "grams", False, True),
            ("Salt", 5, "grams", False, True),
            ("Cooking Oil", 5, "millilitres", True, False),
        ],
        [
            ("Soak rice and urad dal separately for 4 hours, grind smooth, mix with salt, and ferment overnight.", "ಅಕ್ಕಿ ಮತ್ತು ಉದ್ದಿನ ಬೇಳೆಯನ್ನು ನೆನೆಸಿ ರುಬ್ಬಿ ರಾತ್ರಿ ಹುದುಗಲು ಬಿಡಿ.", 10),
            ("Grease idli moulds lightly and ladle the aerated batter into each cavity.", "ಇಡ್ಲಿ ತಟ್ಟೆಗಳಿಗೆ ಎಣ್ಣೆ ಸವರಿ ಹಿಟ್ಟು ಹಾಕಿ.", 3),
            ("Steam for 10-12 minutes until a toothpick comes out clean; serve hot with sambar.", "10-12 ನಿಮಿಷ ಹಬೆಯಲ್ಲಿ ಬೇಯಿಸಿ ಸಾಂಬಾರ್ ಜೊತೆ ಬಡಿಸಿ.", 12),
        ],
    ),
    _recipe(
        "Dosa", "ದೋಸೆ", "dosa",
        "Golden crispy South Indian fermented rice-lentil crepes brushed with ghee or oil.",
        "South Indian", "Breakfast", "Vegetarian", 10, 15, "Easy", 2, 45.0, 280, 7.5, 48.0, 6.5, 2.5, 99, True, True,
        "https://images.unsplash.com/photo-1668236543090-82eba5ee5976?auto=format&fit=crop&w=900&q=80",
        [
            ("Rice", 160, "grams", False, True),
            ("Urad Dal", 50, "grams", False, True),
            ("Cooking Oil", 15, "millilitres", False, True),
            ("Ghee", 10, "millilitres", True, False),
            ("Salt", 5, "grams", False, True),
        ],
        [
            ("Prepare fermented rice-urad dal batter and whisk to a pouring consistency with salt.", "ಹುದುಗಿದ ದೋಸೆ ಹಿಟ್ಟಿಗೆ ಉಪ್ಪು ಸೇರಿಸಿ ಕಲಸಿ.", 3),
            ("Spread a ladle of batter thinly in spirals over a hot cast-iron tawa.", "ಬಿಸಿ ತವಾ ಮೇಲೆ ತೆಳುವಾಗಿ ವೃತ್ತಾಕಾರದಲ್ಲಿ ದೋಸೆ ಹಾಕಿ.", 2),
            ("Drizzle oil or ghee around the edges and roast until crisp golden brown.", "ಎಣ್ಣೆ ಅಥವಾ ತುಪ್ಪ ಸವರಿ ಗರಿಗರಿಯಾಗುವವರೆಗೆ ಬೇಯಿಸಿ.", 10),
        ],
    ),
    _recipe(
        "Upma", "ಉಪ್ಪಿಟ್ಟು", "upma",
        "Comforting 15-minute South Indian semolina breakfast tempered with mustard seeds, onions, and veggies.",
        "South Indian", "Breakfast", "Vegan", 5, 12, "Easy", 2, 40.0, 270, 7.2, 45.0, 6.8, 3.0, 88, True, True,
        "https://images.unsplash.com/photo-1606491956689-2ea866880c84?auto=format&fit=crop&w=900&q=80",
        [
            ("Semolina", 150, "grams", False, True),
            ("Onion", 1, "pieces", False, True),
            ("Tomato", 1, "pieces", True, False),
            ("Green Chilli", 2, "pieces", False, True),
            ("Mustard Seeds", 5, "grams", False, False),
            ("Curry Leaves", 5, "grams", True, False),
            ("Cooking Oil", 20, "millilitres", False, True),
            ("Salt", 5, "grams", False, True),
        ],
        [
            ("Dry roast semolina on low flame for 3-4 minutes until fragrant and set aside.", "ರವೆಯನ್ನು ಕಡಿಮೆ ಉರಿಯಲ್ಲಿ ಪರಿಮಳ ಬರುವವರೆಗೆ ಹುರಿದು ಎತ್ತಿಡಿ.", 4),
            ("Heat oil, temper mustard seeds, curry leaves, green chillies, and saute chopped onions.", "ಎಣ್ಣೆಯಲ್ಲಿ ಸಾಸಿವೆ, ಕರಿಬೇವು, ಹಸಿಮೆಣಸಿನಕಾಯಿ ಮತ್ತು ಈರುಳ್ಳಿ ಬಾಡಿಸಿ.", 4),
            ("Add 2.5 cups boiling water and salt, then stir in roasted semolina and steam covered for 3 mins.", "ಕುದಿಯುವ ನೀರು ಮತ್ತು ಉಪ್ಪು ಹಾಕಿ ರವೆ ಸೇರಿಸಿ ಮುಚ್ಚಿ ಬೇಯಿಸಿ.", 5),
        ],
    ),
    _recipe(
        "Tomato Rice", "ಟೊಮೇಟೊ ಬಾತ್", "tomato-rice",
        "Vibrant, tangy one-pot South Indian tomato rice spiced with onions, chillies, and aromatic spices.",
        "South Indian", "Lunch", "Vegan", 10, 15, "Easy", 2, 50.0, 340, 6.5, 58.0, 8.5, 3.2, 95, True, True,
        "https://images.unsplash.com/photo-1596797038530-2c107229654b?auto=format&fit=crop&w=900&q=80",
        [
            ("Rice", 200, "grams", False, True),
            ("Tomato", 3, "pieces", False, True),
            ("Onion", 1, "pieces", False, True),
            ("Green Chilli", 2, "pieces", True, False),
            ("Cooking Oil", 20, "millilitres", False, True),
            ("Turmeric Powder", 3, "grams", True, False),
            ("Red Chilli Powder", 4, "grams", True, False),
            ("Mustard Seeds", 4, "grams", True, False),
            ("Salt", 6, "grams", False, True),
        ],
        [
            ("Cook rice until fluffy or use pre-cooked cooled rice.", "ಅಕ್ಕಿಯನ್ನು ಉದುರುದುರಾಗಿ ಬೇಯಿಸಿಟ್ಟುಕೊಳ್ಳಿ.", 10),
            ("Saute sliced onions and green chillies in oil until translucent.", "ಎಣ್ಣೆಯಲ್ಲಿ ಈರುಳ್ಳಿ ಮತ್ತು ಹಸಿಮೆಣಸಿನಕಾಯಿ ಬಾಡಿಸಿ.", 4),
            ("Add chopped tomatoes, turmeric, chilli powder, and salt; cook until mushy and oil separates.", "ಟೊಮೇಟೊ, ಅರಿಶಿನ, ಮೆಣಸಿನ ಪುಡಿ ಮತ್ತು ಉಪ್ಪು ಹಾಕಿ ಮೃದುವಾಗುವವರೆಗೆ ಬೇಯಿಸಿ.", 6),
            ("Toss in the cooked rice, mix evenly on low flame for 2 minutes, and serve hot.", "ಬೇಯಿಸಿದ ಅನ್ನವನ್ನು ಸೇರಿಸಿ ಚೆನ್ನಾಗಿ ಕಲಸಿ ಬಿಸಿ ಬಿಸಿಯಾಗಿ ಬಡಿಸಿ.", 3),
        ],
    ),
    _recipe(
        "Lemon Rice", "ಚಿತ್ರಾನ್ನ", "lemon-rice",
        "Zesty yellow turmeric rice tossed with fresh lemon juice, crunchy peanuts, and curry leaves.",
        "South Indian", "Breakfast", "Vegan", 5, 15, "Easy", 2, 40.0, 320, 6.8, 55.0, 8.0, 2.5, 92, True, True,
        "https://images.unsplash.com/photo-1516714435131-44d6b64dc6a2?auto=format&fit=crop&w=900&q=80",
        [
            ("Rice", 200, "grams", False, True),
            ("Lemon", 1, "pieces", False, True),
            ("Peanuts", 30, "grams", False, False),
            ("Green Chilli", 2, "pieces", False, True),
            ("Mustard Seeds", 5, "grams", False, False),
            ("Turmeric Powder", 3, "grams", False, True),
            ("Curry Leaves", 5, "grams", True, False),
            ("Cooking Oil", 20, "millilitres", False, True),
            ("Salt", 5, "grams", False, True),
        ],
        [
            ("Cook rice and let it cool slightly on a wide tray.", "ಅನ್ನವನ್ನು ಬೇಯಿಸಿ ಸ್ವಲ್ಪ ತಣ್ಣಗಾಗಲು ಬಿಡಿ.", 10),
            ("Heat oil; crackle mustard seeds, fry peanuts until crisp, add chillies, curry leaves, and turmeric.", "ಎಣ್ಣೆಯಲ್ಲಿ ಸಾಸಿವೆ, ಶೇಂಗಾ, ಹಸಿಮೆಣಸಿನಕಾಯಿ, ಕರಿಬೇವು ಮತ್ತು ಅರಿಶಿನ ಒಗ್ಗರಣೆ ಮಾಡಿ.", 5),
            ("Mix tempering, salt, and freshly squeezed lemon juice gently into the rice.", "ಒಗ್ಗರಣೆ, ಉಪ್ಪು ಮತ್ತು ನಿಂಬೆ ರಸವನ್ನು ಅನ್ನಕ್ಕೆ ಬೆರೆಸಿ ಬಡಿಸಿ.", 3),
        ],
    ),
    _recipe(
        "Sambar", "ಸಾಂಬಾರ್", "sambar",
        "Classic South Indian lentil and vegetable stew simmered with tamarind and fragrant sambar masala.",
        "South Indian", "Lunch", "Vegan", 15, 25, "Easy", 2, 60.0, 195, 9.5, 30.0, 4.0, 6.8, 94, True, True,
        "https://images.unsplash.com/photo-1546833999-b9f581a1996d?auto=format&fit=crop&w=900&q=80",
        [
            ("Toor Dal", 100, "grams", False, True),
            ("Tomato", 1, "pieces", False, True),
            ("Onion", 1, "pieces", False, False),
            ("Carrot", 50, "grams", True, False),
            ("Drumstick", 1, "pieces", True, False),
            ("Tamarind", 15, "grams", False, True),
            ("Sambar Powder", 15, "grams", False, True),
            ("Mustard Seeds", 5, "grams", False, False),
            ("Turmeric Powder", 3, "grams", False, False),
            ("Cooking Oil", 15, "millilitres", False, True),
            ("Salt", 6, "grams", False, True),
        ],
        [
            ("Pressure cook toor dal with turmeric until creamy and mash well.", "ತೊಗರಿ ಬೇಳೆಯನ್ನು ಅರಿಶಿನದೊಂದಿಗೆ ಮೆತ್ತಗೆ ಬೇಯಿಸಿ ಮಸಿಯಿರಿ.", 12),
            ("Boil chopped vegetables in tamarind extract with salt and sambar powder.", "ಹುಣಸೆ ರಸದಲ್ಲಿ ತರಕಾರಿ, ಉಪ್ಪು ಮತ್ತು ಸಾಂಬಾರ್ ಪುಡಿ ಹಾಕಿ ಬೇಯಿಸಿ.", 10),
            ("Combine mashed dal with vegetables, simmer 5 mins, and finish with mustard-curry leaf tempering.", "ಬೇಳೆ ಸೇರಿಸಿ ಕುದಿಸಿ ಸಾಸಿವೆ ಒಗ್ಗರಣೆ ಕೊಡಿ.", 6),
        ],
    ),
    _recipe(
        "Curd Rice", "ಮೊಸರನ್ನ", "curd-rice",
        "Cooling, probiotic South Indian yogurt rice finished with a delicate mustard-ginger tempering.",
        "South Indian", "Lunch", "Vegetarian", 5, 10, "Easy", 2, 45.0, 290, 8.0, 46.0, 7.5, 1.0, 91, True, True,
        "https://images.unsplash.com/photo-1596797038530-2c107229654b?auto=format&fit=crop&w=900&q=80",
        [
            ("Rice", 160, "grams", False, True),
            ("Curd", 200, "millilitres", False, True),
            ("Milk", 50, "millilitres", True, False),
            ("Mustard Seeds", 4, "grams", False, False),
            ("Green Chilli", 1, "pieces", True, False),
            ("Ginger", 5, "grams", True, False),
            ("Curry Leaves", 4, "grams", True, False),
            ("Cooking Oil", 10, "millilitres", False, False),
            ("Salt", 5, "grams", False, True),
        ],
        [
            ("Mash warm cooked rice smoothly and allow it to cool to room temperature.", "ಬೇಯಿಸಿದ ಅನ್ನವನ್ನು ಮೃದುವಾಗಿ ಮಸಿದು ತಣ್ಣಗಾಗಿಸಿ.", 8),
            ("Fold in fresh curd, a splash of milk, and salt until creamy.", "ತಾಜಾ ಮೊಸರು, ಹಾಲು ಮತ್ತು ಉಪ್ಪು ಸೇರಿಸಿ ಕಲಸಿ.", 3),
            ("Temper mustard seeds, chopped ginger, green chilli, and curry leaves in oil and pour over.", "ಸಾಸಿವೆ, ಶುಂಠಿ, ಹಸಿಮೆಣಸಿನಕಾಯಿ ಒಗ್ಗರಣೆ ಹಾಕಿ ಬಡಿಸಿ.", 3),
        ],
    ),
    _recipe(
        "Vegetable Uttapam", "ತರಕಾರಿ ಉತ್ತಪ್ಪ", "vegetable-uttapam",
        "Thick, fluffy savoury South Indian rice-lentil pancakes topped with colourful diced onions, tomatoes, and carrots.",
        "South Indian", "Breakfast", "Vegan", 10, 15, "Easy", 2, 55.0, 310, 8.5, 52.0, 6.5, 4.0, 87, True, True,
        "https://images.unsplash.com/photo-1630383249896-424e482df921?auto=format&fit=crop&w=900&q=80",
        [
            ("Rice", 150, "grams", False, True),
            ("Urad Dal", 50, "grams", False, True),
            ("Onion", 1, "pieces", False, True),
            ("Tomato", 1, "pieces", False, True),
            ("Carrot", 40, "grams", True, False),
            ("Green Chilli", 1, "pieces", True, False),
            ("Coriander Leaves", 10, "grams", True, False),
            ("Cooking Oil", 15, "millilitres", False, True),
            ("Salt", 5, "grams", False, True),
        ],
        [
            ("Pour a thick ladle of fermented dosa/idli batter onto a medium-hot tawa without spreading too thin.", "ಬಿಸಿ ತವಾ ಮೇಲೆ ದಪ್ಪನಾಗಿ ಹಿಟ್ಟು ಸುರಿಯಿರಿ.", 2),
            ("Scatter chopped onion, tomato, grated carrot, chilli, and coriander on top and press gently.", "ಮೇಲೆ ಈರುಳ್ಳಿ, ಟೊಮೇಟೊ, ಕ್ಯಾರೆಟ್ ಮತ್ತು ಕೊತ್ತಂಬರಿ ಹರಡಿ.", 3),
            ("Drizzle oil, cover for 2 minutes, flip and cook until golden on both sides.", "ಎಣ್ಣೆ ಹಾಕಿ ಎರಡೂ ಬದಿ ಚಿನ್ನದ ಬಣ್ಣ ಬರುವವರೆಗೆ ಬೇಯಿಸಿ.", 8),
        ],
    ),

    # --- NORTH INDIAN RECIPES ---
    _recipe(
        "Chapati", "ಚಪಾತಿ", "chapati",
        "Soft, puffed whole-wheat Indian flatbreads—an everyday staple for curries and dals.",
        "North Indian", "Dinner", "Vegan", 10, 15, "Easy", 2, 25.0, 240, 7.5, 46.0, 2.5, 6.2, 95, True, True,
        "https://images.unsplash.com/photo-1565557623262-b51c2513a641?auto=format&fit=crop&w=900&q=80",
        [
            ("Wheat Flour", 160, "grams", False, True),
            ("Salt", 2, "grams", True, False),
            ("Cooking Oil", 10, "millilitres", True, False),
        ],
        [
            ("Knead wheat flour with water and a pinch of salt into a soft dough; rest for 15 minutes.", "ಗೋಧಿ ಹಿಟ್ಟನ್ನು ನೀರು ಮತ್ತು ಉಪ್ಪಿನೊಂದಿಗೆ ಮೃದುವಾಗಿ ಕಲಸಿ 15 ನಿಮಿಷ ಇಡಿ.", 8),
            ("Divide into balls and roll into thin, even circles.", "ಉಂಡೆಗಳನ್ನಾಗಿ ಮಾಡಿ ತೆಳುವಾಗಿ ಲಟ್ಟಿಸಿ.", 5),
            ("Cook on a hot tawa until bubbles appear, flip, and puff directly or with gentle cloth press.", "ಬಿಸಿ ತವಾ ಮೇಲೆ ಎರಡೂ ಬದಿ ಬೇಯಿಸಿ ಉಬ್ಬುವಂತೆ ಸುಡಿ.", 7),
        ],
    ),
    _recipe(
        "Paneer Curry", "ಪನೀರ್ ಕರಿ", "paneer-curry",
        "Rich, comforting North Indian tomato-onion gravy simmered with soft paneer cubes and aromatic garam masala.",
        "North Indian", "Dinner", "Vegetarian", 10, 20, "Medium", 2, 125.0, 390, 16.5, 16.0, 28.0, 3.0, 96, False, False,
        "https://images.unsplash.com/photo-1631452180519-c014fe946bc7?auto=format&fit=crop&w=900&q=80",
        [
            ("Paneer", 200, "grams", False, True),
            ("Tomato", 2, "pieces", False, True),
            ("Onion", 1, "pieces", False, True),
            ("Ginger", 10, "grams", False, False),
            ("Garlic", 10, "grams", False, False),
            ("Butter", 20, "grams", False, False),
            ("Turmeric Powder", 3, "grams", False, False),
            ("Red Chilli Powder", 5, "grams", False, True),
            ("Garam Masala", 5, "grams", False, True),
            ("Coriander Leaves", 10, "grams", True, False),
            ("Salt", 6, "grams", False, True),
        ],
        [
            ("Saute onions, ginger, garlic, and tomatoes in butter until soft, then blend into a smooth puree.", "ಬೆಣ್ಣೆಯಲ್ಲಿ ಈರುಳ್ಳಿ, ಶುಂಠಿ, ಬೆಳ್ಳುಳ್ಳಿ ಮತ್ತು ಟೊಮೇಟೊ ಬಾಡಿಸಿ ರುಬ್ಬಿಕೊಳ್ಳಿ.", 8),
            ("Return puree to pan with turmeric, chilli powder, garam masala, and salt; simmer 6 minutes.", "ಮಸಾಲೆ ಪುಡಿಗಳು ಮತ್ತು ಉಪ್ಪು ಸೇರಿಸಿ 6 ನಿಮಿಷ ಕುದಿಸಿ.", 6),
            ("Fold in paneer cubes, simmer 4 minutes, and garnish with coriander leaves.", "ಪನೀರ್ ತುಂಡುಗಳನ್ನು ಸೇರಿಸಿ 4 ನಿಮಿಷ ಬೇಯಿಸಿ ಕೊತ್ತಂಬರಿ ಸೊಪ್ಪಿನಿಂದ ಅಲಂಕರಿಸಿ.", 5),
        ],
    ),
    _recipe(
        "Chole", "ಚೋಲೆ ಮಸಾಲ", "chole",
        "Hearty Punjabi spiced chickpea curry simmered in a tangy tomato-onion masala.",
        "North Indian", "Lunch", "Vegan", 15, 25, "Medium", 2, 75.0, 330, 14.0, 48.0, 8.5, 11.0, 92, True, True,
        "https://images.unsplash.com/photo-1585937421612-70a008356fbe?auto=format&fit=crop&w=900&q=80",
        [
            ("Chickpeas", 160, "grams", False, True),
            ("Onion", 1, "pieces", False, True),
            ("Tomato", 2, "pieces", False, True),
            ("Ginger", 10, "grams", False, False),
            ("Garlic", 10, "grams", False, False),
            ("Cumin Seeds", 4, "grams", False, False),
            ("Turmeric Powder", 3, "grams", False, False),
            ("Red Chilli Powder", 5, "grams", False, True),
            ("Garam Masala", 6, "grams", False, True),
            ("Cooking Oil", 20, "millilitres", False, True),
            ("Salt", 6, "grams", False, True),
        ],
        [
            ("Soak chickpeas overnight and pressure cook until tender.", "ಕಡಲೆ ಕಾಳನ್ನು ರಾತ್ರಿ ನೆನೆಸಿ ಮೆತ್ತಗೆ ಬೇಯಿಸಿ.", 15),
            ("Saute cumin, onions, ginger-garlic, and tomatoes with spices until oil separates.", "ಜೀರಿಗೆ, ಈರುಳ್ಳಿ, ಶುಂಠಿ-ಬೆಳ್ಳುಳ್ಳಿ ಮತ್ತು ಟೊಮೇಟೊ ಮಸಾಲೆ ಹುರಿಯಿರಿ.", 8),
            ("Add cooked chickpeas with cooking broth and simmer 10 minutes until thick.", "ಬೇಯಿಸಿದ ಕಾಳುಗಳನ್ನು ಸೇರಿಸಿ 10 ನಿಮಿಷ ಕುದಿಸಿ.", 10),
        ],
    ),
    _recipe(
        "Aloo Paratha", "ಆಲೂ ಪರೋಟ", "aloo-paratha",
        "Golden pan-griddled whole-wheat flatbreads stuffed with spiced mashed potatoes.",
        "North Indian", "Breakfast", "Vegetarian", 15, 15, "Medium", 2, 55.0, 360, 8.0, 56.0, 11.0, 5.5, 95, False, True,
        "https://images.unsplash.com/photo-1601050690597-df0568f70950?auto=format&fit=crop&w=900&q=80",
        [
            ("Wheat Flour", 160, "grams", False, True),
            ("Potato", 2, "pieces", False, True),
            ("Onion", 1, "pieces", True, False),
            ("Green Chilli", 1, "pieces", False, False),
            ("Coriander Leaves", 10, "grams", True, False),
            ("Garam Masala", 3, "grams", False, False),
            ("Butter", 20, "grams", False, False),
            ("Salt", 5, "grams", False, True),
        ],
        [
            ("Boil and mash potatoes with chopped green chilli, coriander, garam masala, and salt.", "ಆಲೂಗಡ್ಡೆ ಬೇಯಿಸಿ ಹಸಿಮೆಣಸಿನಕಾಯಿ, ಕೊತ್ತಂಬರಿ, ಗರಂ ಮಸಾಲಾ ಮತ್ತು ಉಪ್ಪಿನೊಂದಿಗೆ ಮಸಿಯಿರಿ.", 8),
            ("Knead wheat flour into a soft dough, stuff with potato filling, and roll gently.", "ಗೋಧಿ ಹಿಟ್ಟಿನಲ್ಲಿ ಆಲೂ ಮಿಶ್ರಣ ತುಂಬಿ ಲಟ್ಟಿಸಿ.", 6),
            ("Roast on a hot tawa with butter until crisp and golden brown on both sides.", "ತವಾ ಮೇಲೆ ಬೆಣ್ಣೆ ಹಚ್ಚಿ ಎರಡೂ ಬದಿ ಚಿನ್ನದ ಬಣ್ಣ ಬರುವವರೆಗೆ ಬೇಯಿಸಿ.", 8),
        ],
    ),
    _recipe(
        "Vegetable Pulao", "ವೆಜಿಟೇಬಲ್ ಪುಲಾವ್", "vegetable-pulao",
        "Aromatic basmati rice pilaf cooked with sweet carrots, green peas, onions, and tomatoes.",
        "North Indian", "Lunch", "Vegan", 10, 20, "Easy", 2, 70.0, 340, 7.0, 56.0, 9.0, 4.5, 93, True, True,
        "https://images.unsplash.com/photo-1563379091339-03b21ab4a4f8?auto=format&fit=crop&w=900&q=80",
        [
            ("Rice", 200, "grams", False, True),
            ("Onion", 1, "pieces", False, True),
            ("Tomato", 1, "pieces", False, True),
            ("Carrot", 100, "grams", False, True),
            ("Green Peas", 50, "grams", False, True),
            ("Cumin Seeds", 4, "grams", False, False),
            ("Garam Masala", 4, "grams", False, False),
            ("Cooking Oil", 20, "millilitres", False, True),
            ("Salt", 6, "grams", False, True),
        ],
        [
            ("Rinse rice and soak for 15 minutes; drain well.", "ಅಕ್ಕಿಯನ್ನು ತೊಳೆದು 15 ನಿಮಿಷ ನೆನೆಸಿ.", 5),
            ("Heat oil, temper cumin seeds, and saute sliced onions until golden.", "ಎಣ್ಣೆಯಲ್ಲಿ ಜೀರಿಗೆ ಮತ್ತು ಈರುಳ್ಳಿ ಚಿನ್ನದ ಬಣ್ಣ ಬರುವವರೆಗೆ ಹುರಿಯಿರಿ.", 5),
            ("Add tomatoes, carrots, peas, garam masala, and rice; stir gently for 2 minutes.", "ಟೊಮೇಟೊ, ಕ್ಯಾರೆಟ್, ಬಟಾಣಿ, ಗರಂ ಮಸಾಲಾ ಮತ್ತು ಅಕ್ಕಿ ಸೇರಿಸಿ.", 4),
            ("Pour 2 cups water and salt; cook covered until rice is tender and fluffy.", "ನೀರು ಮತ್ತು ಉಪ್ಪು ಹಾಕಿ ಅನ್ನ ಮೃದುವಾಗುವವರೆಗೆ ಬೇಯಿಸಿ.", 12),
        ],
    ),
    _recipe(
        "Dal Rice", "ದಾಲ್ ರೈಸ್", "dal-rice",
        "Wholesome everyday comfort bowl of tempered yellow lentils served over steamed rice.",
        "North Indian", "Lunch", "Vegan", 10, 20, "Easy", 2, 50.0, 350, 12.5, 60.0, 6.0, 6.5, 94, True, True,
        "https://images.unsplash.com/photo-1546833999-b9f581a1996d?auto=format&fit=crop&w=900&q=80",
        [
            ("Rice", 160, "grams", False, True),
            ("Toor Dal", 100, "grams", False, True),
            ("Tomato", 1, "pieces", False, True),
            ("Onion", 1, "pieces", False, False),
            ("Garlic", 8, "grams", True, False),
            ("Cumin Seeds", 4, "grams", False, False),
            ("Turmeric Powder", 3, "grams", False, True),
            ("Cooking Oil", 15, "millilitres", False, True),
            ("Salt", 6, "grams", False, True),
        ],
        [
            ("Pressure cook toor dal with turmeric and salt until creamy; cook rice separately.", "ತೊಗರಿ ಬೇಳೆಯನ್ನು ಅರಿಶಿನದೊಂದಿಗೆ ಬೇಯಿಸಿ; ಪ್ರತ್ಯೇಕವಾಗಿ ಅನ್ನ ಮಾಡಿ.", 15),
            ("Prepare tempering in oil with cumin, garlic, onion, and tomato until soft.", "ಎಣ್ಣೆಯಲ್ಲಿ ಜೀರಿಗೆ, ಬೆಳ್ಳುಳ್ಳಿ, ಈರುಳ್ಳಿ ಮತ್ತು ಟೊಮೇಟೊ ಒಗ್ಗರಣೆ ಮಾಡಿ.", 6),
            ("Pour tempering into the dal, simmer 3 minutes, and serve over hot steamed rice.", "ಒಗ್ಗರಣೆಯನ್ನು ದಾಲ್‌ಗೆ ಸೇರಿಸಿ ಬಿಸಿ ಅನ್ನದೊಂದಿಗೆ ಬಡಿಸಿ.", 4),
        ],
    ),
    _recipe(
        "Jeera Rice", "ಜೀರಾ ರೈಸ್", "jeera-rice",
        "Light, fragrant cumin-tempered rice prepared in 15 minutes—pairs effortlessly with dal or paneer.",
        "North Indian", "Dinner", "Vegetarian", 5, 15, "Easy", 2, 40.0, 300, 5.5, 52.0, 7.5, 1.5, 89, False, True,
        "https://images.unsplash.com/photo-1516714435131-44d6b64dc6a2?auto=format&fit=crop&w=900&q=80",
        [
            ("Rice", 200, "grams", False, True),
            ("Cumin Seeds", 8, "grams", False, True),
            ("Ghee", 15, "millilitres", False, True),
            ("Coriander Leaves", 10, "grams", True, False),
            ("Salt", 5, "grams", False, True),
        ],
        [
            ("Wash and soak rice for 15 minutes.", "ಅಕ್ಕಿಯನ್ನು ತೊಳೆದು 15 ನಿಮಿಷ ನೆನೆಸಿ.", 5),
            ("Heat ghee in a pot and crackle cumin seeds until aromatic.", "ತುಪ್ಪ ಬಿಸಿ ಮಾಡಿ ಜೀರಿಗೆಯನ್ನು ಪರಿಮಳ ಬರುವವರೆಗೆ ಹುರಿಯಿರಿ.", 2),
            ("Add drained rice, 2 cups water, and salt; cook covered until fluffy and garnish with coriander.", "ಅಕ್ಕಿ, ನೀರು ಮತ್ತು ಉಪ್ಪು ಸೇರಿಸಿ ಬೇಯಿಸಿ ಕೊತ್ತಂಬರಿ ಸೊಪ್ಪಿನಿಂದ ಅಲಂಕರಿಸಿ.", 12),
        ],
    ),
    _recipe(
        "Aloo Gobi", "ಆಲೂ ಗೋಬಿ", "aloo-gobi",
        "Classic dry North Indian stir-fry of golden potatoes and cauliflower florets tossed with turmeric and spices.",
        "North Indian", "Dinner", "Vegan", 10, 20, "Easy", 2, 60.0, 230, 5.5, 32.0, 9.0, 5.2, 88, True, True,
        "https://images.unsplash.com/photo-1585937421612-70a008356fbe?auto=format&fit=crop&w=900&q=80",
        [
            ("Potato", 2, "pieces", False, True),
            ("Cauliflower", 250, "grams", False, True),
            ("Onion", 1, "pieces", False, False),
            ("Tomato", 1, "pieces", False, False),
            ("Ginger", 8, "grams", True, False),
            ("Cumin Seeds", 4, "grams", False, False),
            ("Turmeric Powder", 3, "grams", False, True),
            ("Red Chilli Powder", 4, "grams", False, True),
            ("Cooking Oil", 20, "millilitres", False, True),
            ("Salt", 5, "grams", False, True),
        ],
        [
            ("Heat oil, crackle cumin seeds, and saute chopped onions and ginger.", "ಎಣ್ಣೆಯಲ್ಲಿ ಜೀರಿಗೆ, ಈರುಳ್ಳಿ ಮತ್ತು ಶುಂಠಿ ಬಾಡಿಸಿ.", 4),
            ("Add diced potatoes and cauliflower florets with turmeric, chilli powder, and salt.", "ಆಲೂಗಡ್ಡೆ, ಹೂಕೋಸು, ಅರಿಶಿನ, ಮೆಣಸಿನ ಪುಡಿ ಮತ್ತು ಉಪ್ಪು ಸೇರಿಸಿ.", 5),
            ("Cover and cook on low heat, stirring occasionally until tender, then add tomato and roast dry.", "ಮುಚ್ಚಳ ಮುಚ್ಚಿ ಬೇಯಿಸಿ ನಂತರ ಟೊಮೇಟೊ ಸೇರಿಸಿ ಹುರಿಯಿರಿ.", 12),
        ],
    ),

    # --- BREAKFAST / DINNER / QUICK EVERYDAY ---
    _recipe(
        "Poha", "ಅವಲಕ್ಕಿ ಒಗ್ಗರಣೆ (ಪೋಹಾ)", "poha",
        "Light 15-minute flattened rice breakfast tossed with onions, peanuts, mustard seeds, and lemon.",
        "South Indian", "Breakfast", "Vegan", 5, 10, "Easy", 2, 35.0, 260, 5.8, 44.0, 6.5, 2.5, 93, True, True,
        "https://images.unsplash.com/photo-1606491956689-2ea866880c84?auto=format&fit=crop&w=900&q=80",
        [
            ("Flattened Rice", 150, "grams", False, True),
            ("Onion", 1, "pieces", False, True),
            ("Potato", 1, "pieces", True, False),
            ("Peanuts", 25, "grams", False, False),
            ("Green Chilli", 2, "pieces", False, True),
            ("Mustard Seeds", 4, "grams", False, False),
            ("Turmeric Powder", 3, "grams", False, True),
            ("Lemon", 1, "pieces", True, False),
            ("Cooking Oil", 15, "millilitres", False, True),
            ("Salt", 5, "grams", False, True),
        ],
        [
            ("Rinse flattened rice gently in a colander and set aside for 5 minutes to soften.", "ಅವಲಕ್ಕಿಯನ್ನು ತೊಳೆದು 5 ನಿಮಿಷ ಮೃದುವಾಗಲು ಬಿಡಿ.", 5),
            ("Heat oil, fry peanuts, crackle mustard seeds, and saute onions, chillies, and turmeric.", "ಎಣ್ಣೆಯಲ್ಲಿ ಶೇಂಗಾ, ಸಾಸಿವೆ, ಈರುಳ್ಳಿ, ಹಸಿಮೆಣಸಿನಕಾಯಿ ಮತ್ತು ಅರಿಶಿನ ಬಾಡಿಸಿ.", 5),
            ("Fold in softened poha and salt; steam 2 minutes and finish with lemon juice.", "ನೆನೆಸಿದ ಅವಲಕ್ಕಿ ಮತ್ತು ಉಪ್ಪು ಸೇರಿಸಿ 2 ನಿಮಿಷ ಬೇಯಿಸಿ ನಿಂಬೆ ರಸ ಹಿಂಡಿ.", 4),
        ],
    ),
    _recipe(
        "Masala Omelette", "ಮಸಾಲಾ ಆಮ್ಲೆಟ್", "masala-omelette",
        "Fluffy, protein-packed 10-minute spiced Indian omelette with onions, tomatoes, and green chillies.",
        "North Indian", "Breakfast", "Non-Vegetarian", 5, 5, "Easy", 2, 40.0, 210, 14.0, 4.0, 15.0, 0.8, 92, True, True,
        "https://images.unsplash.com/photo-1510693206972-df098062cb71?auto=format&fit=crop&w=900&q=80",
        [
            ("Egg", 4, "pieces", False, True),
            ("Onion", 1, "pieces", False, True),
            ("Tomato", 1, "pieces", True, False),
            ("Green Chilli", 1, "pieces", True, False),
            ("Coriander Leaves", 10, "grams", True, False),
            ("Turmeric Powder", 2, "grams", True, False),
            ("Cooking Oil", 10, "millilitres", False, True),
            ("Salt", 3, "grams", False, True),
            ("Black Pepper", 2, "grams", True, False),
        ],
        [
            ("Whisk eggs with finely chopped onion, tomato, green chilli, salt, and pepper until frothy.", "ಮೊಟ್ಟೆಗಳಿಗೆ ಈರುಳ್ಳಿ, ಟೊಮೇಟೊ, ಹಸಿಮೆಣಸಿನಕಾಯಿ, ಉಪ್ಪು ಮತ್ತು ಕಾಳುಮೆಣಸು ಸೇರಿಸಿ ಚೆನ್ನಾಗಿ ಬೀಟ್ ಮಾಡಿ.", 3),
            ("Pour onto a lightly oiled hot skillet and cook on medium heat until set and golden underneath.", "ಎಣ್ಣೆ ಸವರಿದ ತವಾ ಮೇಲೆ ಸುರಿದು ಎರಡೂ ಬದಿ ಬೇಯಿಸಿ ಬಡಿಸಿ.", 5),
        ],
    ),
    _recipe(
        "Vegetable Khichdi", "ತರಕಾರಿ ಕಿಚಡಿ", "vegetable-khichdi",
        "Soothing one-pot comfort dinner of rice, moong dal, carrots, peas, and mild warming spices.",
        "North Indian", "Dinner", "Vegan", 10, 20, "Easy", 2, 55.0, 310, 11.0, 52.0, 5.5, 5.8, 90, True, True,
        "https://images.unsplash.com/photo-1546833999-b9f581a1996d?auto=format&fit=crop&w=900&q=80",
        [
            ("Rice", 120, "grams", False, True),
            ("Moong Dal", 80, "grams", False, True),
            ("Carrot", 50, "grams", True, False),
            ("Green Peas", 40, "grams", True, False),
            ("Tomato", 1, "pieces", True, False),
            ("Cumin Seeds", 4, "grams", False, False),
            ("Turmeric Powder", 3, "grams", False, True),
            ("Ghee", 15, "millilitres", False, False),
            ("Salt", 5, "grams", False, True),
        ],
        [
            ("Wash rice and moong dal together and soak for 10 minutes.", "ಅಕ್ಕಿ ಮತ್ತು ಹೆಸರು ಬೇಳೆಯನ್ನು ತೊಳೆದು 10 ನಿಮಿಷ ನೆನೆಸಿ.", 5),
            ("Heat ghee in a pressure cooker, crackle cumin seeds, and saute veggies with turmeric.", "ಕುಕ್ಕರ್‌ನಲ್ಲಿ ತುಪ್ಪ, ಜೀರಿಗೆ ಮತ್ತು ತರಕಾರಿಗಳನ್ನು ಅರಿಶಿನದೊಂದಿಗೆ ಬಾಡಿಸಿ.", 5),
            ("Add rice, dal, 3.5 cups water, and salt; pressure cook for 3 whistles.", "ಅಕ್ಕಿ, ಬೇಳೆ, ನೀರು ಮತ್ತು ಉಪ್ಪು ಹಾಕಿ 3 ಸೀಟಿ ಕೂಗಿಸಿ.", 12),
        ],
    ),
    _recipe(
        "Egg Fried Rice", "ಎಗ್ ಫ್ರೈಡ್ ರೈಸ್", "egg-fried-rice",
        "Quick, satisfying Indo-style scrambled egg fried rice tossed with onions, black pepper, and soy sauce.",
        "North Indian", "Dinner", "Non-Vegetarian", 5, 12, "Easy", 2, 65.0, 390, 15.0, 52.0, 12.5, 2.0, 94, False, True,
        "https://images.unsplash.com/photo-1603133872878-684f208fb84b?auto=format&fit=crop&w=900&q=80",
        [
            ("Rice", 200, "grams", False, True),
            ("Egg", 3, "pieces", False, True),
            ("Onion", 1, "pieces", False, True),
            ("Green Chilli", 1, "pieces", True, False),
            ("Garlic", 6, "grams", True, False),
            ("Soy Sauce", 10, "millilitres", True, False),
            ("Black Pepper", 3, "grams", False, False),
            ("Cooking Oil", 20, "millilitres", False, True),
            ("Salt", 5, "grams", False, True),
        ],
        [
            ("Use cooled cooked rice so grains stay separate during high-heat stir-frying.", "ತಣ್ಣಗಾದ ಉದುರುದುರಾದ ಅನ್ನವನ್ನು ಸಿದ್ಧಪಡಿಸಿ.", 5),
            ("Heat oil in a wok, scramble beaten eggs with a pinch of salt and black pepper, and set aside.", "ಬಾಣಲೆಯಲ್ಲಿ ಮೊಟ್ಟೆಯನ್ನು ಹುರಿದು ಎತ್ತಿಡಿ.", 3),
            ("Saute onions, garlic, and chilli on high flame; toss in rice, soy sauce, pepper, and scrambled eggs.", "ಈರುಳ್ಳಿ, ಬೆಳ್ಳುಳ್ಳಿ ಬಾಡಿಸಿ ಅನ್ನ, ಸೋಯಾ ಸಾಸ್, ಕಾಳುಮೆಣಸು ಮತ್ತು ಮೊಟ್ಟೆ ಸೇರಿಸಿ ಹುರಿಯಿರಿ.", 6),
        ],
    ),
    _recipe(
        "Tomato Onion Egg Bhurji", "ಮೊಟ್ಟೆ ಬುರ್ಜಿ", "tomato-onion-egg-bhurji",
        "Spicy Indian-style scrambled eggs cooked with juicy tomatoes, onions, and green chillies—great with chapati or rice.",
        "North Indian", "Dinner", "Non-Vegetarian", 5, 10, "Easy", 2, 55.0, 240, 15.5, 8.0, 16.5, 1.5, 91, True, True,
        "https://images.unsplash.com/photo-1510693206972-df098062cb71?auto=format&fit=crop&w=900&q=80",
        [
            ("Egg", 4, "pieces", False, True),
            ("Onion", 1, "pieces", False, True),
            ("Tomato", 2, "pieces", False, True),
            ("Green Chilli", 2, "pieces", True, False),
            ("Turmeric Powder", 2, "grams", True, False),
            ("Red Chilli Powder", 3, "grams", True, False),
            ("Cooking Oil", 15, "millilitres", False, True),
            ("Salt", 4, "grams", False, True),
        ],
        [
            ("Heat oil and saute chopped onions and green chillies until golden.", "ಎಣ್ಣೆಯಲ್ಲಿ ಈರುಳ್ಳಿ ಮತ್ತು ಹಸಿಮೆಣಸಿನಕಾಯಿ ಚಿನ್ನದ ಬಣ್ಣ ಬರುವವರೆಗೆ ಹುರಿಯಿರಿ.", 4),
            ("Add chopped tomatoes, turmeric, chilli powder, and salt; cook until soft.", "ಟೊಮೇಟೊ, ಅರಿಶಿನ, ಮೆಣಸಿನ ಪುಡಿ ಮತ್ತು ಉಪ್ಪು ಸೇರಿಸಿ ಬೇಯಿಸಿ.", 4),
            ("Crack in eggs and scramble continuously over medium heat until moist and fluffy.", "ಮೊಟ್ಟೆ ಒಡೆದು ಹಾಕಿ ಮಧ್ಯಮ ಉರಿಯಲ್ಲಿ ಚೆನ್ನಾಗಿ ಕಲಸಿ ಬೇಯಿಸಿ.", 4),
        ],
    ),
    _recipe(
        "Potato Rice Stir Fry", "ಆಲೂಗಡ್ಡೆ ಬಾತ್", "potato-rice-stir-fry",
        "Fast, budget-friendly spiced potato rice skillet made with pantry staples—ready in 20 minutes.",
        "South Indian", "Lunch", "Vegan", 10, 15, "Easy", 2, 45.0, 360, 6.5, 64.0, 8.5, 3.5, 89, False, True,
        "https://images.unsplash.com/photo-1596797038530-2c107229654b?auto=format&fit=crop&w=900&q=80",
        [
            ("Rice", 200, "grams", False, True),
            ("Potato", 2, "pieces", False, True),
            ("Onion", 1, "pieces", True, False),
            ("Green Chilli", 2, "pieces", True, False),
            ("Mustard Seeds", 4, "grams", True, False),
            ("Turmeric Powder", 3, "grams", True, False),
            ("Cooking Oil", 20, "millilitres", False, True),
            ("Salt", 5, "grams", False, True),
        ],
        [
            ("Dice peeled potatoes into small cubes and cook rice until tender.", "ಆಲೂಗಡ್ಡೆಯನ್ನು ಸಣ್ಣ ತುಂಡುಗಳಾಗಿ ಕತ್ತರಿಸಿ; ಅನ್ನವನ್ನು ಬೇಯಿಸಿಟ್ಟುಕೊಳ್ಳಿ.", 10),
            ("Saute onions, green chillies, and potatoes in oil with turmeric and salt until potatoes turn crisp.", "ಎಣ್ಣೆಯಲ್ಲಿ ಈರುಳ್ಳಿ, ಹಸಿಮೆಣಸಿನಕಾಯಿ ಮತ್ತು ಆಲೂಗಡ್ಡೆಯನ್ನು ಅರಿಶಿನ-ಉಪ್ಪಿನೊಂದಿಗೆ ಗರಿಗರಿಯಾಗುವವರೆಗೆ ಹುರಿಯಿರಿ.", 8),
            ("Fold in cooked rice, toss for 2 minutes, and serve warm.", "ಬೇಯಿಸಿದ ಅನ್ನವನ್ನು ಸೇರಿಸಿ 2 ನಿಮಿಷ ಕಲಸಿ ಬಡಿಸಿ.", 3),
        ],
    ),
    _recipe(
        "Rice and Sambar", "ಅನ್ನ ಮತ್ತು ಸಾಂಬಾರ್", "rice-and-sambar",
        "Complete everyday South Indian lunch combo of steamed rice paired with hot vegetable lentil sambar.",
        "South Indian", "Lunch", "Vegan", 15, 25, "Easy", 2, 65.0, 370, 11.0, 68.0, 5.0, 7.2, 95, True, True,
        "https://images.unsplash.com/photo-1546833999-b9f581a1996d?auto=format&fit=crop&w=900&q=80",
        [
            ("Rice", 180, "grams", False, True),
            ("Toor Dal", 80, "grams", False, True),
            ("Tomato", 1, "pieces", False, True),
            ("Onion", 1, "pieces", False, False),
            ("Tamarind", 15, "grams", False, True),
            ("Sambar Powder", 12, "grams", False, True),
            ("Cooking Oil", 15, "millilitres", False, True),
            ("Salt", 6, "grams", False, True),
        ],
        [
            ("Cook rice and toor dal in separate vessels or stack-cook in a pressure cooker.", "ಅಕ್ಕಿ ಮತ್ತು ತೊಗರಿ ಬೇಳೆಯನ್ನು ಪ್ರತ್ಯೇಕವಾಗಿ ಬೇಯಿಸಿ.", 15),
            ("Simmer onion and tomato in tamarind water with sambar powder and salt, then blend with mashed dal.", "ಹುಣಸೆ ನೀರಿನಲ್ಲಿ ಈರುಳ್ಳಿ, ಟೊಮೇಟೊ ಮತ್ತು ಸಾಂಬಾರ್ ಪುಡಿ ಕುದಿಸಿ ಬೇಳೆ ಸೇರಿಸಿ.", 12),
            ("Serve piping hot sambar generously over steamed rice.", "ಬಿಸಿ ಅನ್ನದ ಮೇಲೆ ಸಾಂಬಾರ್ ಹಾಕಿ ಬಡಿಸಿ.", 3),
        ],
    ),
    _recipe(
        "Chapati and Curry", "ಚಪಾತಿ ಮತ್ತು ಕರಿ", "chapati-and-curry",
        "Classic wholesome meal of soft wheat chapatis served alongside a quick spiced potato-tomato curry.",
        "North Indian", "Lunch", "Vegan", 15, 20, "Easy", 2, 55.0, 380, 9.5, 65.0, 8.5, 7.5, 90, True, True,
        "https://images.unsplash.com/photo-1565557623262-b51c2513a641?auto=format&fit=crop&w=900&q=80",
        [
            ("Wheat Flour", 160, "grams", False, True),
            ("Potato", 2, "pieces", False, True),
            ("Tomato", 2, "pieces", False, True),
            ("Onion", 1, "pieces", False, True),
            ("Turmeric Powder", 3, "grams", False, False),
            ("Garam Masala", 4, "grams", False, False),
            ("Cooking Oil", 20, "millilitres", False, True),
            ("Salt", 6, "grams", False, True),
        ],
        [
            ("Knead wheat flour into soft dough and roll/cook chapatis on a hot tawa.", "ಗೋಧಿ ಹಿಟ್ಟು ಕಲಸಿ ಚಪಾತಿಗಳನ್ನು ತವಾ ಮೇಲೆ ಬೇಯಿಸಿ.", 15),
            ("Saute onions and tomatoes with spices, add diced boiled potatoes and simmer into a rich curry.", "ಈರುಳ್ಳಿ, ಟೊಮೇಟೊ ಮಸಾಲೆ ಹುರಿದು ಬೇಯಿಸಿದ ಆಲೂಗಡ್ಡೆ ಸೇರಿಸಿ ಕರಿ ತಯಾರಿಸಿ.", 12),
            ("Serve hot chapatis with potato-tomato curry.", "ಬಿಸಿ ಚಪಾತಿಯನ್ನು ಕರಿಯೊಂದಿಗೆ ಬಡಿಸಿ.", 3),
        ],
    ),
    _recipe(
        "Roti and Paneer Curry", "ರೊಟ್ಟಿ ಮತ್ತು ಪನೀರ್ ಕರಿ", "roti-and-paneer-curry",
        "High-protein dinner pairing whole-wheat rotis with creamy spiced paneer tomato masala.",
        "North Indian", "Dinner", "Vegetarian", 15, 25, "Medium", 2, 135.0, 520, 21.0, 52.0, 24.0, 6.5, 93, False, False,
        "https://images.unsplash.com/photo-1631452180519-c014fe946bc7?auto=format&fit=crop&w=900&q=80",
        [
            ("Wheat Flour", 150, "grams", False, True),
            ("Paneer", 180, "grams", False, True),
            ("Tomato", 2, "pieces", False, True),
            ("Onion", 1, "pieces", False, True),
            ("Butter", 15, "grams", False, False),
            ("Garam Masala", 5, "grams", False, True),
            ("Red Chilli Powder", 4, "grams", False, False),
            ("Salt", 6, "grams", False, True),
        ],
        [
            ("Prepare soft whole-wheat rotis on a tawa and keep warm.", "ಗೋಧಿ ರೊಟ್ಟಿಗಳನ್ನು ತವಾ ಮೇಲೆ ಬೇಯಿಸಿ ಎತ್ತಿಡಿ.", 12),
            ("Simmer blended tomato-onion masala in butter with garam masala and chilli powder, then add paneer cubes.", "ಬೆಣ್ಣೆಯಲ್ಲಿ ಟೊಮೇಟೊ-ಈರುಳ್ಳಿ ಮಸಾಲೆ ಕುದಿಸಿ ಪನೀರ್ ತುಂಡುಗಳನ್ನು ಸೇರಿಸಿ.", 15),
            ("Serve hot rotis alongside creamy paneer curry.", "ಬಿಸಿ ರೊಟ್ಟಿಯನ್ನು ಪನೀರ್ ಕರಿಯೊಂದಿಗೆ ಬಡಿಸಿ.", 3),
        ],
    ),
    _recipe(
        "Potato Egg Rice Bowl", "ಆಲೂಗಡ್ಡೆ ಮೊಟ್ಟೆ ರೈಸ್", "potato-egg-rice-bowl",
        "Savory one-pan protein & carb bowl combining crispy spiced potatoes, scrambled eggs, and steamed rice.",
        "North Indian", "Dinner", "Non-Vegetarian", 10, 15, "Easy", 2, 60.0, 410, 16.0, 56.0, 13.0, 3.0, 88, True, True,
        "https://images.unsplash.com/photo-1603133872878-684f208fb84b?auto=format&fit=crop&w=900&q=80",
        [
            ("Rice", 180, "grams", False, True),
            ("Potato", 2, "pieces", False, True),
            ("Egg", 3, "pieces", False, True),
            ("Onion", 1, "pieces", True, False),
            ("Black Pepper", 3, "grams", True, False),
            ("Cooking Oil", 20, "millilitres", False, True),
            ("Salt", 5, "grams", False, True),
        ],
        [
            ("Cook rice and set aside; pan-fry diced potatoes in oil with salt and pepper until crisp.", "ಅನ್ನ ಬೇಯಿಸಿಡಿ; ಆಲೂಗಡ್ಡೆ ತುಂಡುಗಳನ್ನು ಎಣ್ಣೆಯಲ್ಲಿ ಗರಿಗರಿಯಾಗುವವರೆಗೆ ಹುರಿಯಿರಿ.", 12),
            ("Push potatoes aside, scramble eggs directly in the pan, then toss with cooked rice and serve.", "ಪ್ಯಾನ್‌ನಲ್ಲಿ ಮೊಟ್ಟೆ ಹುರಿದು ಅನ್ನ ಮತ್ತು ಆಲೂಗಡ್ಡೆಯೊಂದಿಗೆ ಬೆರೆಸಿ ಬಡಿಸಿ.", 8),
        ],
    ),
]


def seed_database(db: Session) -> Dict[str, int]:
    """Insert ingredients and recipes idempotently without duplicating existing records."""
    ingredient_map: Dict[str, Ingredient] = {}
    existing_ings = db.query(Ingredient).all()
    for ing in existing_ings:
        ingredient_map[ing.name.lower()] = ing

    created_ingredients = 0
    for row in INGREDIENTS_SEED:
        (
            name, canonical, kn_name, category, default_unit,
            price, basis_qty, basis_unit, aliases,
            cal, prot, carb, fat, fibre,
        ) = row
        if name.lower() not in ingredient_map:
            ing = Ingredient(
                name=name,
                canonical_name=canonical,
                kannada_name=kn_name,
                category=category,
                default_unit=default_unit,
                estimated_price_inr=price,
                price_basis_quantity=basis_qty,
                price_basis_unit=basis_unit,
                aliases_json=aliases,
                calories_per_100g=cal,
                protein_per_100g=prot,
                carbs_per_100g=carb,
                fat_per_100g=fat,
                fibre_per_100g=fibre,
            )
            db.add(ing)
            db.flush()
            ingredient_map[name.lower()] = ing
            created_ingredients += 1

    existing_recipes = {r.slug: r for r in db.query(Recipe).all()}
    created_recipes = 0

    for r_data in RECIPES_SEED:
        if r_data["slug"] in existing_recipes:
            continue

        recipe = Recipe(
            name=r_data["name"],
            kannada_name=r_data["kannada_name"],
            slug=r_data["slug"],
            description=r_data["description"],
            cuisine=r_data["cuisine"],
            meal_type=r_data["meal_type"],
            diet_type=r_data["diet_type"],
            prep_time_minutes=r_data["prep_time_minutes"],
            cook_time_minutes=r_data["cook_time_minutes"],
            difficulty=r_data["difficulty"],
            default_servings=r_data["default_servings"],
            image_url=r_data["image_url"],
            estimated_cost_inr=r_data["estimated_cost_inr"],
            calories_per_serving=r_data["calories_per_serving"],
            protein_g=r_data["protein_g"],
            carbs_g=r_data["carbs_g"],
            fat_g=r_data["fat_g"],
            fibre_g=r_data["fibre_g"],
            popularity_score=r_data["popularity_score"],
            is_healthy=r_data["is_healthy"],
            is_budget_friendly=r_data["is_budget_friendly"],
        )
        db.add(recipe)
        db.flush()

        for ing_name, qty, unit, is_opt, is_ess in r_data["ingredients"]:
            ing_obj = ingredient_map.get(ing_name.lower())
            if not ing_obj:
                continue
            db.add(
                RecipeIngredient(
                    recipe_id=recipe.id,
                    ingredient_id=ing_obj.id,
                    quantity=qty,
                    unit=unit,
                    is_optional=is_opt,
                    is_essential=is_ess,
                )
            )

        for idx, (step_txt, kn_txt, dur) in enumerate(r_data["steps"], start=1):
            db.add(
                CookingInstruction(
                    recipe_id=recipe.id,
                    step_number=idx,
                    instruction_text=step_txt,
                    kannada_instruction=kn_txt,
                    duration_minutes=dur,
                )
            )
        created_recipes += 1

    db.commit()
    return {
        "created_ingredients": created_ingredients,
        "created_recipes": created_recipes,
        "total_ingredients": db.query(Ingredient).count(),
        "total_recipes": db.query(Recipe).count(),
    }


def main():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        stats = seed_database(db)
        print("SMART KITCHEN seed completed:", stats)
    finally:
        db.close()


if __name__ == "__main__":
    main()
