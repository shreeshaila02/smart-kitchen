"""
Conversational AI Cooking Assistant Service.

Works out-of-the-box without requiring any external paid API by combining:
- Intent parsing for natural cooking queries (budget, time, cuisine, ingredient queries,
  serving scaling, leftover rice, no-vegetable meals, expiring ingredients).
- The SMART KITCHEN recipe recommendation engine & quantity calculator.
- Optional external LLM enhancement if OPENAI_API_KEY or GEMINI_API_KEY is configured in `.env`.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from ai.recipe_recommendation import (
    RecommendationOptions,
    build_alias_lookup,
    normalize_ingredient_name,
    recommend_recipes,
)
from backend.services.quantity_calculator import calculate_recipe_quantities


def _extract_budget(query: str) -> Optional[float]:
    match = re.search(r"(?:under|below|within|budget|₹|rs\.?|inr)\s*(\d+(?:\.\d+)?)", query, re.IGNORECASE)
    if match:
        return float(match.group(1))
    return None


def _extract_minutes(query: str) -> Optional[int]:
    match = re.search(r"(?:in|under|within)\s*(\d+)\s*(?:min|mins|minutes)", query, re.IGNORECASE)
    if match:
        return int(match.group(1))
    if "quick" in query.lower() or "fast" in query.lower():
        return 20
    return None


def _extract_servings(query: str) -> Optional[int]:
    word_map = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8}
    m = re.search(r"for\s+(\d+)\s*(?:people|persons|servings|members)", query, re.IGNORECASE)
    if m:
        return int(m.group(1))
    for word, val in word_map.items():
        if re.search(rf"for\s+{word}\s*(?:people|persons|servings|members)", query, re.IGNORECASE):
            return val
    return None


def answer_cooking_query(
    query: str,
    recipes: List[Any],
    catalog_ingredients: List[Any],
    user_inventory_names: List[str],
    expiring_names: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Generate a structured, helpful response using the local recipe DB and engines."""
    q_lower = query.lower().strip()
    aliases = build_alias_lookup(catalog_ingredients)

    # Detect explicit ingredients mentioned in the prompt
    mentioned_ingredients: List[str] = []
    for alias_key, canonical in aliases.items():
        if len(alias_key) >= 3 and re.search(rf"\b{re.escape(alias_key)}\b", q_lower):
            if canonical not in mentioned_ingredients:
                mentioned_ingredients.append(canonical)

    # Detect cuisine & meal type filters
    cuisine = None
    if "karnataka" in q_lower:
        cuisine = "Karnataka"
    elif "south indian" in q_lower:
        cuisine = "South Indian"
    elif "north indian" in q_lower:
        cuisine = "North Indian"

    meal_type = None
    for mt in ("breakfast", "lunch", "dinner", "snack"):
        if mt in q_lower:
            meal_type = mt.capitalize()
            break

    budget = _extract_budget(query)
    max_time = _extract_minutes(query)
    servings = _extract_servings(query)

    # Special case: "how much rice is needed for five people"
    if servings and ("how much" in q_lower or "quantity" in q_lower or "needed" in q_lower):
        target_ing = mentioned_ingredients[0] if mentioned_ingredients else "rice"
        # Base estimate: ~100g raw rice per serving (or lookup in a matching recipe)
        matching_recipe = next(
            (r for r in recipes if any(
                normalize_ingredient_name(ri.ingredient.name, aliases) == target_ing
                for ri in r.recipe_ingredients
            )),
            None,
        )
        if matching_recipe:
            calc = calculate_recipe_quantities(matching_recipe, servings, alias_lookup=aliases)
            ing_row = next(
                (i for i in calc["ingredients"] if normalize_ingredient_name(i["ingredient_name"], aliases) == target_ing),
                None,
            )
            if ing_row:
                reply = (
                    f"For **{servings} people** (using **{matching_recipe.name}** as a reference), "
                    f"you will need approximately **{ing_row['required_quantity']} {ing_row['unit']} of {ing_row['ingredient_name']}**."
                )
                return {
                    "reply": reply,
                    "suggested_recipes": [
                        {
                            "id": matching_recipe.id,
                            "name": matching_recipe.name,
                            "cuisine": matching_recipe.cuisine,
                            "total_time_minutes": (matching_recipe.prep_time_minutes or 0) + (matching_recipe.cook_time_minutes or 0),
                            "estimated_cost_inr": matching_recipe.estimated_cost_inr,
                            "match_percentage": 100.0,
                        }
                    ],
                    "used_ingredients": [target_ing],
                    "mode": "local_smart_engine",
                }

    # Special case: "without vegetables"
    no_vegetables = "without vegetable" in q_lower or "no vegetable" in q_lower

    active_ingredients = mentioned_ingredients if mentioned_ingredients else user_inventory_names
    opts = RecommendationOptions(
        cuisine=cuisine,
        meal_type=meal_type,
        max_time_minutes=max_time,
        max_budget_inr=budget,
        sort_by="best_match" if active_ingredients else "most_popular",
    )

    filtered_recipes = recipes
    if no_vegetables:
        filtered_recipes = [
            r for r in recipes
            if not any(ri.ingredient.category == "Vegetables" and not ri.is_optional for ri in r.recipe_ingredients)
        ]

    rec = recommend_recipes(
        filtered_recipes,
        active_ingredients,
        alias_lookup=aliases,
        expiring_ingredients=expiring_names,
        options=opts,
    )

    combined = rec["you_can_make_now"] + rec["almost_ready"] + rec["more_food_ideas"]
    top = combined[:5]

    if not top:
        return {
            "reply": (
                "I couldn't find an exact recipe matching all those constraints right now. "
                "Try increasing the time or budget limit, or explore our Karnataka & South Indian classics!"
            ),
            "suggested_recipes": [],
            "used_ingredients": active_ingredients,
            "mode": "local_smart_engine",
        }

    parts = []
    if mentioned_ingredients:
        parts.append(f"Based on **{', '.join(mentioned_ingredients)}**")
    elif user_inventory_names:
        parts.append(f"Using your kitchen pantry (**{len(user_inventory_names)} ingredients**)")
    else:
        parts.append("Here are top recipe ideas from Smart Kitchen")

    if cuisine:
        parts.append(f"in **{cuisine}** cuisine")
    if meal_type:
        parts.append(f"for **{meal_type}**")
    if budget is not None:
        parts.append(f"under **₹{budget:.0f} (estimated)**")
    if max_time is not None:
        parts.append(f"ready within **{max_time} mins**")
    if no_vegetables:
        parts.append("without requiring fresh vegetables")

    header = " ".join(parts) + ":"
    lines = [header, ""]
    for idx, r in enumerate(top, start=1):
        missing_txt = (
            "All required ingredients available!"
            if r["missing_count"] == 0
            else f"Missing {r['missing_count']}: {', '.join(m['name'] for m in r['missing_ingredients'][:3])}"
        )
        lines.append(
            f"{idx}. **{r['name']}** ({r['cuisine']} • {r['total_time_minutes']} mins • ~₹{r['estimated_cost_inr']:.0f}) — {r['match_percentage']}% match ({missing_txt})"
        )

    if expiring_names and any(r["uses_expiring_ingredients"] for r in top):
        lines.append("")
        lines.append("Tip: Prioritized recipes that help use up your expiring ingredients!")

    return {
        "reply": "\n".join(lines),
        "suggested_recipes": top,
        "used_ingredients": active_ingredients,
        "mode": "local_smart_engine",
    }
