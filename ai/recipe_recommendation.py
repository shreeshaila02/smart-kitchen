"""
AI-Powered Recipe Recommendation & Ingredient Matching Engine.

Features:
- Normalizes English and Kannada ingredient names and resolves aliases
  (e.g., tomatoes -> tomato, ಟೊಮೇಟೊ -> tomato, ಅಕ್ಕಿ -> rice).
- Treats essential/required ingredients separately from optional ingredients.
- Never reports 100% match if any required ingredient is missing.
- Categorizes recommendations into:
  * Section A: You Can Make Now (0 missing required ingredients)
  * Section B: Almost Ready (1-3 missing required ingredients or >= 50% required match)
  * Section C: More Food Ideas (other matching/filtered recipes)
- Supports expiry-date prioritization, budget filtering, dietary/cuisine filters, and sorting.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set, Tuple


# Canonical ingredient aliases (English variants + Kannada names)
BUILTIN_ALIASES: Dict[str, str] = {
    # Grains & Flours
    "rice": "rice",
    "raw rice": "rice",
    "sona masoori": "rice",
    "basmati rice": "rice",
    "cooked rice": "rice",
    "leftover rice": "rice",
    "ಅಕ್ಕಿ": "rice",
    "ಅನ್ನ": "rice",
    "rice flour": "rice flour",
    "akki hittu": "rice flour",
    "ಅಕ್ಕಿ ಹಿಟ್ಟು": "rice flour",
    "ragi flour": "ragi flour",
    "finger millet flour": "ragi flour",
    "ರಾಗಿ ಹಿಟ್ಟು": "ragi flour",
    "jowar flour": "jowar flour",
    "sorghum flour": "jowar flour",
    "ಜೋಳದ ಹಿಟ್ಟು": "jowar flour",
    "wheat flour": "wheat flour",
    "atta": "wheat flour",
    "ಗೋಧಿ ಹಿಟ್ಟು": "wheat flour",
    "rava": "semolina",
    "sooji": "semolina",
    "suji": "semolina",
    "semolina": "semolina",
    "ರವೆ": "semolina",
    "poha": "flattened rice",
    "avalakki": "flattened rice",
    "flattened rice": "flattened rice",
    "ಅವಲಕ್ಕಿ": "flattened rice",
    # Vegetables
    "tomato": "tomato",
    "tomatoes": "tomato",
    "ಟೊಮೇಟೊ": "tomato",
    "ಟೊಮ್ಯಾಟೊ": "tomato",
    "onion": "onion",
    "onions": "onion",
    "ಈರುಳ್ಳಿ": "onion",
    "potato": "potato",
    "potatoes": "potato",
    "aloo": "potato",
    "ಆಲೂಗಡ್ಡೆ": "potato",
    "carrot": "carrot",
    "carrots": "carrot",
    "ಕ್ಯಾರೆಟ್": "carrot",
    "green peas": "green peas",
    "peas": "green peas",
    "matar": "green peas",
    "ಬಟಾಣಿ": "green peas",
    "beans": "french beans",
    "french beans": "french beans",
    "green beans": "french beans",
    "ಹುರುಳಿಕಾಯಿ": "french beans",
    "cauliflower": "cauliflower",
    "gobi": "cauliflower",
    "ಹೂಕೋಸು": "cauliflower",
    "capsicum": "capsicum",
    "bell pepper": "capsicum",
    "ದೊಣ್ಣೆ ಮೆಣಸಿನಕಾಯಿ": "capsicum",
    "green chilli": "green chilli",
    "green chili": "green chilli",
    "green chillies": "green chilli",
    "green chilies": "green chilli",
    "chilli": "green chilli",
    "chili": "green chilli",
    "ಹಸಿಮೆಣಸಿನಕಾಯಿ": "green chilli",
    "ginger": "ginger",
    "ಶುಂಠಿ": "ginger",
    "garlic": "garlic",
    "ಬೆಳ್ಳುಳ್ಳಿ": "garlic",
    "coriander leaves": "coriander leaves",
    "cilantro": "coriander leaves",
    "coriander": "coriander leaves",
    "ಕೊತ್ತಂಬರಿ ಸೊಪ್ಪು": "coriander leaves",
    "curry leaves": "curry leaves",
    "ಕರಿಬೇವು": "curry leaves",
    "drumstick": "drumstick",
    "moringa": "drumstick",
    "ನುಗ್ಗೆಕಾಯಿ": "drumstick",
    "brinjal": "brinjal",
    "eggplant": "brinjal",
    "ಬದನೆಕಾಯಿ": "brinjal",
    "coconut": "coconut",
    "grated coconut": "coconut",
    "ತೆಂಗಿನಕಾಯಿ": "coconut",
    "lemon": "lemon",
    "lime": "lemon",
    "ನಿಂಬೆಹಣ್ಣು": "lemon",
    # Eggs & Meat
    "egg": "egg",
    "eggs": "egg",
    "ಮೊಟ್ಟೆ": "egg",
    "chicken": "chicken",
    "ಚಿಕನ್": "chicken",
    # Dairy
    "paneer": "paneer",
    "cottage cheese": "paneer",
    "ಪನೀರ್": "paneer",
    "curd": "curd",
    "yogurt": "curd",
    "yoghurt": "curd",
    "ಮೊಸರು": "curd",
    "milk": "milk",
    "ಹಾಲು": "milk",
    "ghee": "ghee",
    "ತುಪ್ಪ": "ghee",
    "butter": "butter",
    "ಬೆಣ್ಣೆ": "butter",
    # Pulses
    "toor dal": "toor dal",
    "tuvar dal": "toor dal",
    "pigeon pea": "toor dal",
    "ತೊಗರಿ ಬೇಳೆ": "toor dal",
    "moong dal": "moong dal",
    "ಹೆಸರು ಬೇಳೆ": "moong dal",
    "urad dal": "urad dal",
    "ಉದ್ದಿನ ಬೇಳೆ": "urad dal",
    "chana dal": "chana dal",
    "ಕಡಲೆ ಬೇಳೆ": "chana dal",
    "chickpeas": "chickpeas",
    "kabuli chana": "chickpeas",
    "chole": "chickpeas",
    "ಕಡಲೆ ಕಾಳು": "chickpeas",
    "peanuts": "peanuts",
    "groundnuts": "peanuts",
    "ಶೇಂಗಾ": "peanuts",
    # Oils & Spices & Condiments
    "oil": "cooking oil",
    "cooking oil": "cooking oil",
    "vegetable oil": "cooking oil",
    "sunflower oil": "cooking oil",
    "ಎಣ್ಣೆ": "cooking oil",
    "salt": "salt",
    "ಉಪ್ಪು": "salt",
    "pepper": "black pepper",
    "black pepper": "black pepper",
    "ಕಾಳುಮೆಣಸು": "black pepper",
    "turmeric": "turmeric powder",
    "turmeric powder": "turmeric powder",
    "haldi": "turmeric powder",
    "ಅರಿಶಿನ": "turmeric powder",
    "red chilli powder": "red chilli powder",
    "chilli powder": "red chilli powder",
    "ಮೆಣಸಿನ ಪುಡಿ": "red chilli powder",
    "mustard seeds": "mustard seeds",
    "rai": "mustard seeds",
    "ಸಾಸಿವೆ": "mustard seeds",
    "cumin seeds": "cumin seeds",
    "jeera": "cumin seeds",
    "ಜೀರಿಗೆ": "cumin seeds",
    "tamarind": "tamarind",
    "ಹುಣಸೆಹಣ್ಣು": "tamarind",
    "jaggery": "jaggery",
    "ಬೆಲ್ಲ": "jaggery",
    "garam masala": "garam masala",
    "ಗರಂ ಮಸಾಲಾ": "garam masala",
    "sambar powder": "sambar powder",
    "ಸಾಂಬಾರ್ ಪುಡಿ": "sambar powder",
    "bisi bele bath powder": "bisi bele bath powder",
    "ಬಿಸಿಬೇಳೆ ಬಾತ್ ಪುಡಿ": "bisi bele bath powder",
    "puliyogare powder": "puliyogare powder",
    "ಪುಳಿಯೋಗರೆ ಪುಡಿ": "puliyogare powder",
    "asafoetida": "asafoetida",
    "hing": "asafoetida",
    "ಇಂಗು": "asafoetida",
    "cashew": "cashews",
    "cashews": "cashews",
    "ಗೋಡಂಬಿ": "cashews",
    "soy sauce": "soy sauce",
    "ಸೋಯಾ ಸಾಸ್": "soy sauce",
    "sugar": "sugar",
    "ಸಕ್ಕರೆ": "sugar",
}


def normalize_ingredient_name(name: str, extra_aliases: Optional[Dict[str, str]] = None) -> str:
    """Normalize an ingredient name in English or Kannada to its canonical key."""
    if not name:
        return ""
    cleaned = re.sub(r"[^\w\s\u0C80-\u0CFF]", " ", name.strip().lower())
    cleaned = re.sub(r"\s+", " ", cleaned).strip()

    if extra_aliases and cleaned in extra_aliases:
        return extra_aliases[cleaned]
    if cleaned in BUILTIN_ALIASES:
        return BUILTIN_ALIASES[cleaned]

    # Simple English plural trimming fallback
    if cleaned.endswith("ies") and len(cleaned) > 4:
        candidate = cleaned[:-3] + "y"
        if candidate in BUILTIN_ALIASES:
            return BUILTIN_ALIASES[candidate]
    if cleaned.endswith("es") and len(cleaned) > 3:
        candidate = cleaned[:-2]
        if candidate in BUILTIN_ALIASES:
            return BUILTIN_ALIASES[candidate]
    if cleaned.endswith("s") and len(cleaned) > 3:
        candidate = cleaned[:-1]
        if candidate in BUILTIN_ALIASES:
            return BUILTIN_ALIASES[candidate]

    return cleaned


def build_alias_lookup(catalog_ingredients: List[Any]) -> Dict[str, str]:
    """Build an alias map from database Ingredient rows + builtin aliases."""
    alias_map = dict(BUILTIN_ALIASES)
    for ing in catalog_ingredients:
        canonical = (ing.canonical_name or ing.name).strip().lower()
        alias_map[ing.name.strip().lower()] = canonical
        alias_map[canonical] = canonical
        if ing.kannada_name:
            alias_map[ing.kannada_name.strip().lower()] = canonical
        if ing.aliases_json and isinstance(ing.aliases_json, list):
            for alias in ing.aliases_json:
                if isinstance(alias, str) and alias.strip():
                    alias_map[alias.strip().lower()] = canonical
    return alias_map


@dataclass
class RecommendationOptions:
    cuisine: Optional[str] = None
    meal_type: Optional[str] = None
    diet_type: Optional[str] = None
    max_time_minutes: Optional[int] = None
    max_budget_inr: Optional[float] = None
    is_healthy: Optional[bool] = None
    is_budget_friendly: Optional[bool] = None
    sort_by: str = "best_match"
    prioritize_expiring: bool = True


def _passes_filters(recipe: Any, options: RecommendationOptions) -> bool:
    if options.cuisine and options.cuisine.lower() not in ("all", ""):
        if recipe.cuisine.lower() != options.cuisine.lower():
            return False
    if options.meal_type and options.meal_type.lower() not in ("all", ""):
        if options.meal_type.lower() not in recipe.meal_type.lower():
            return False
    if options.diet_type and options.diet_type.lower() not in ("all", ""):
        diet = recipe.diet_type.lower()
        target = options.diet_type.lower()
        if target == "vegan" and diet != "vegan":
            return False
        if target == "vegetarian" and diet not in ("vegetarian", "vegan"):
            return False
        if target == "non-vegetarian" and diet != "non-vegetarian":
            return False
    if options.max_time_minutes is not None:
        total_time = (recipe.prep_time_minutes or 0) + (recipe.cook_time_minutes or 0)
        if total_time > options.max_time_minutes:
            return False
    if options.is_healthy is True and not recipe.is_healthy:
        return False
    if options.is_budget_friendly is True and not recipe.is_budget_friendly:
        return False
    return True


def recommend_recipes(
    recipes: List[Any],
    user_ingredients: List[str],
    alias_lookup: Optional[Dict[str, str]] = None,
    expiring_ingredients: Optional[List[str]] = None,
    options: Optional[RecommendationOptions] = None,
) -> Dict[str, Any]:
    """
    Evaluate all recipes against user_ingredients and return structured Section A/B/C groups.

    Match Formula:
    - Required ingredients = recipe_ingredients where is_optional is False.
    - Essential ingredients = subset of required where is_essential is True.
    - Required match % = round((matched_required / total_required) * 100, 1)
    - If ANY required/essential ingredient is missing, match % is strictly capped below 100%.
    - Optional matched ingredients provide a tie-breaker bonus without inflating required %.
    """
    opts = options or RecommendationOptions()
    aliases = alias_lookup or BUILTIN_ALIASES

    normalized_user_set: Set[str] = {
        normalize_ingredient_name(item, aliases)
        for item in user_ingredients
        if item and item.strip()
    }
    normalized_expiring_set: Set[str] = {
        normalize_ingredient_name(item, aliases)
        for item in (expiring_ingredients or [])
        if item and item.strip()
    }

    section_a: List[Dict[str, Any]] = []
    section_b: List[Dict[str, Any]] = []
    section_c: List[Dict[str, Any]] = []

    for recipe in recipes:
        if not _passes_filters(recipe, opts):
            continue

        required_links = [ri for ri in recipe.recipe_ingredients if not ri.is_optional]
        optional_links = [ri for ri in recipe.recipe_ingredients if ri.is_optional]

        available_required: List[Dict[str, Any]] = []
        missing_required: List[Dict[str, Any]] = []
        available_optional: List[Dict[str, Any]] = []
        missing_optional: List[Dict[str, Any]] = []
        expiring_matches: List[str] = []
        missing_cost_inr = 0.0
        essential_missing_count = 0

        for ri in required_links:
            ing = ri.ingredient
            canonical = normalize_ingredient_name(ing.canonical_name or ing.name, aliases)
            item_info = {
                "ingredient_id": ing.id,
                "name": ing.name,
                "kannada_name": ing.kannada_name,
                "quantity": ri.quantity,
                "unit": ri.unit,
                "is_essential": ri.is_essential,
                "is_optional": False,
            }
            if canonical in normalized_user_set:
                available_required.append(item_info)
                if canonical in normalized_expiring_set:
                    expiring_matches.append(ing.name)
            else:
                missing_required.append(item_info)
                if ri.is_essential:
                    essential_missing_count += 1
                # Estimate missing ingredient cost proportionally
                basis_qty = ing.price_basis_quantity or 100.0
                if ri.unit == ing.price_basis_unit and basis_qty > 0:
                    est = (ri.quantity / basis_qty) * (ing.estimated_price_inr or 15.0)
                else:
                    est = max(5.0, (ing.estimated_price_inr or 15.0) * 0.5)
                missing_cost_inr += round(est, 2)

        for ri in optional_links:
            ing = ri.ingredient
            canonical = normalize_ingredient_name(ing.canonical_name or ing.name, aliases)
            item_info = {
                "ingredient_id": ing.id,
                "name": ing.name,
                "kannada_name": ing.kannada_name,
                "quantity": ri.quantity,
                "unit": ri.unit,
                "is_essential": False,
                "is_optional": True,
            }
            if canonical in normalized_user_set:
                available_optional.append(item_info)
                if canonical in normalized_expiring_set:
                    expiring_matches.append(ing.name)
            else:
                missing_optional.append(item_info)

        total_required = len(required_links)
        matched_required = len(available_required)

        if total_required == 0:
            raw_pct = 0.0
        else:
            raw_pct = (matched_required / total_required) * 100.0

        # Enforce strict rule: never report 100% if any required/essential ingredient is missing
        if len(missing_required) > 0 and raw_pct >= 100.0:
            raw_pct = 99.0

        match_percentage = round(raw_pct, 1)
        total_time = (recipe.prep_time_minutes or 0) + (recipe.cook_time_minutes or 0)
        est_cost = round(recipe.estimated_cost_inr or 80.0, 2)
        missing_cost = round(missing_cost_inr, 2)
        cost_per_serving = round(est_cost / max(1, recipe.default_servings or 2), 2)

        # Budget filter check (if max_budget_inr is provided)
        if opts.max_budget_inr is not None and est_cost > opts.max_budget_inr:
            continue

        remaining_budget = (
            round(opts.max_budget_inr - est_cost, 2) if opts.max_budget_inr is not None else None
        )

        # Ranking score incorporates required match %, essential match penalty, optional bonus, and expiring boost
        expiry_boost = len(expiring_matches) * 12.0 if opts.prioritize_expiring else 0.0
        optional_bonus = len(available_optional) * 2.0
        essential_penalty = essential_missing_count * 6.0
        ranking_score = round(match_percentage + expiry_boost + optional_bonus - essential_penalty, 2)

        card = {
            "id": recipe.id,
            "name": recipe.name,
            "kannada_name": recipe.kannada_name,
            "slug": recipe.slug,
            "description": recipe.description,
            "kannada_description": recipe.kannada_description,
            "cuisine": recipe.cuisine,
            "meal_type": recipe.meal_type,
            "diet_type": recipe.diet_type,
            "prep_time_minutes": recipe.prep_time_minutes,
            "cook_time_minutes": recipe.cook_time_minutes,
            "total_time_minutes": total_time,
            "difficulty": recipe.difficulty,
            "default_servings": recipe.default_servings,
            "image_url": recipe.image_url,
            "estimated_cost_inr": est_cost,
            "cost_per_serving_inr": cost_per_serving,
            "missing_cost_inr": missing_cost,
            "remaining_budget_inr": remaining_budget,
            "calories_per_serving": recipe.calories_per_serving,
            "popularity_score": recipe.popularity_score,
            "is_healthy": recipe.is_healthy,
            "is_budget_friendly": recipe.is_budget_friendly,
            "match_percentage": match_percentage,
            "ranking_score": ranking_score,
            "available_count": matched_required,
            "total_required_count": total_required,
            "missing_count": len(missing_required),
            "essential_missing_count": essential_missing_count,
            "available_ingredients": available_required + available_optional,
            "missing_ingredients": missing_required,
            "missing_optional_ingredients": missing_optional,
            "uses_expiring_ingredients": expiring_matches,
        }

        if len(missing_required) == 0 and total_required > 0:
            card["section"] = "you_can_make_now"
            section_a.append(card)
        elif len(missing_required) <= 3 and (matched_required > 0 or len(normalized_user_set) == 0):
            card["section"] = "almost_ready"
            section_b.append(card)
        else:
            card["section"] = "more_food_ideas"
            section_c.append(card)

    def sort_key(item: Dict[str, Any]) -> Tuple:
        if opts.sort_by == "fastest":
            return (item["total_time_minutes"], -item["match_percentage"])
        if opts.sort_by == "fewest_missing":
            return (item["missing_count"], -item["match_percentage"], item["total_time_minutes"])
        if opts.sort_by == "lowest_cost":
            return (item["estimated_cost_inr"], item["missing_cost_inr"], -item["match_percentage"])
        if opts.sort_by == "most_popular":
            return (-item["popularity_score"], -item["match_percentage"])
        # Default: best_match
        return (-item["ranking_score"], item["missing_count"], -item["match_percentage"])

    section_a.sort(key=sort_key)
    section_b.sort(key=sort_key)
    section_c.sort(key=sort_key)

    return {
        "normalized_input": sorted(normalized_user_set),
        "expiring_matches_prioritized": sorted(normalized_expiring_set),
        "counts": {
            "you_can_make_now": len(section_a),
            "almost_ready": len(section_b),
            "more_food_ideas": len(section_c),
            "total": len(section_a) + len(section_b) + len(section_c),
        },
        "you_can_make_now": section_a,
        "almost_ready": section_b,
        "more_food_ideas": section_c,
    }
