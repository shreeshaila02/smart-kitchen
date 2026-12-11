"""Recipe browsing, recommendation engine, details, and smart quantity calculation routes."""

from datetime import date, timedelta
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload

from ai.recipe_recommendation import RecommendationOptions, build_alias_lookup, recommend_recipes
from backend.auth import get_optional_user
from backend.database import get_db
from backend.models.models import (
    Ingredient,
    IngredientInventory,
    Recipe,
    RecipeIngredient,
    User,
    UserPreference,
)
from backend.schemas.schemas import QuantityCalculateRequest, RecommendRequest
from backend.services.quantity_calculator import calculate_recipe_quantities

router = APIRouter(prefix="/recipes", tags=["Recipes & Recommendations"])


def _load_recipes_with_relations(db: Session) -> List[Recipe]:
    return (
        db.query(Recipe)
        .options(
            joinedload(Recipe.recipe_ingredients).joinedload(RecipeIngredient.ingredient),
            joinedload(Recipe.instructions),
        )
        .all()
    )


def _serialize_recipe_summary(recipe: Recipe) -> dict:
    total_time = (recipe.prep_time_minutes or 0) + (recipe.cook_time_minutes or 0)
    return {
        "id": recipe.id,
        "name": recipe.name,
        "kannada_name": recipe.kannada_name,
        "slug": recipe.slug,
        "description": recipe.description,
        "cuisine": recipe.cuisine,
        "meal_type": recipe.meal_type,
        "diet_type": recipe.diet_type,
        "prep_time_minutes": recipe.prep_time_minutes,
        "cook_time_minutes": recipe.cook_time_minutes,
        "total_time_minutes": total_time,
        "difficulty": recipe.difficulty,
        "default_servings": recipe.default_servings,
        "image_url": recipe.image_url,
        "estimated_cost_inr": recipe.estimated_cost_inr,
        "cost_per_serving_inr": round(recipe.estimated_cost_inr / max(1, recipe.default_servings), 2),
        "calories_per_serving": recipe.calories_per_serving,
        "protein_g": recipe.protein_g,
        "carbs_g": recipe.carbs_g,
        "fat_g": recipe.fat_g,
        "fibre_g": recipe.fibre_g,
        "popularity_score": recipe.popularity_score,
        "is_healthy": recipe.is_healthy,
        "is_budget_friendly": recipe.is_budget_friendly,
        "ingredient_count": len(recipe.recipe_ingredients),
    }


@router.get("")
def list_recipes(
    search: Optional[str] = Query(default=None),
    cuisine: Optional[str] = Query(default=None),
    meal_type: Optional[str] = Query(default=None),
    diet_type: Optional[str] = Query(default=None),
    max_time: Optional[int] = Query(default=None, ge=1),
    max_budget: Optional[float] = Query(default=None, ge=0),
    is_healthy: Optional[bool] = Query(default=None),
    is_budget_friendly: Optional[bool] = Query(default=None),
    sort_by: str = Query(default="most_popular"),
    db: Session = Depends(get_db),
):
    """Explore all recipes with optional category, dietary, time, and budget filters."""
    recipes = _load_recipes_with_relations(db)
    filtered = []

    for r in recipes:
        if search:
            q = search.strip().lower()
            haystack = f"{r.name} {r.kannada_name or ''} {r.description} {r.cuisine}".lower()
            if q not in haystack:
                continue
        if cuisine and cuisine.lower() not in ("all", "") and r.cuisine.lower() != cuisine.lower():
            continue
        if meal_type and meal_type.lower() not in ("all", "") and meal_type.lower() not in r.meal_type.lower():
            continue
        if diet_type and diet_type.lower() not in ("all", ""):
            dt = diet_type.lower()
            if dt == "vegan" and r.diet_type.lower() != "vegan":
                continue
            if dt == "vegetarian" and r.diet_type.lower() not in ("vegetarian", "vegan"):
                continue
            if dt == "non-vegetarian" and r.diet_type.lower() != "non-vegetarian":
                continue
        total_time = (r.prep_time_minutes or 0) + (r.cook_time_minutes or 0)
        if max_time is not None and total_time > max_time:
            continue
        if max_budget is not None and r.estimated_cost_inr > max_budget:
            continue
        if is_healthy is True and not r.is_healthy:
            continue
        if is_budget_friendly is True and not r.is_budget_friendly:
            continue
        filtered.append(_serialize_recipe_summary(r))

    if sort_by == "fastest":
        filtered.sort(key=lambda x: x["total_time_minutes"])
    elif sort_by == "lowest_cost":
        filtered.sort(key=lambda x: x["estimated_cost_inr"])
    else:
        filtered.sort(key=lambda x: -x["popularity_score"])

    return {"total": len(filtered), "recipes": filtered}


@router.post("/recommend")
def recommend(
    payload: RecommendRequest,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    """
    CORE FEATURE: WHAT CAN I MAKE?
    Analyze user ingredients against the recipe database and return Section A, B, and C recommendations.
    """
    recipes = _load_recipes_with_relations(db)
    catalog = db.query(Ingredient).all()
    aliases = build_alias_lookup(catalog)

    user_ingredients = list(payload.ingredients)
    expiring_names: List[str] = []

    if current_user:
        inv_items = (
            db.query(IngredientInventory)
            .filter(IngredientInventory.user_id == current_user.id)
            .all()
        )
        if payload.use_inventory or not user_ingredients:
            for inv in inv_items:
                if inv.ingredient_name not in user_ingredients:
                    user_ingredients.append(inv.ingredient_name)

        # Find expiring ingredients (within next 3 days, not already long expired)
        today = date.today()
        cutoff = today + timedelta(days=3)
        for inv in inv_items:
            if inv.expiry_date and today <= inv.expiry_date <= cutoff:
                expiring_names.append(inv.ingredient_name)

        # Record recently searched ingredients in user preferences
        if payload.ingredients:
            pref = db.query(UserPreference).filter(UserPreference.user_id == current_user.id).first()
            if not pref:
                pref = UserPreference(user_id=current_user.id)
                db.add(pref)
            recent = list(pref.recent_searches_json or [])
            for item in payload.ingredients:
                clean = item.strip()
                if clean and clean not in recent:
                    recent.insert(0, clean)
            pref.recent_searches_json = recent[:12]
            db.commit()

    opts = RecommendationOptions(
        cuisine=payload.cuisine,
        meal_type=payload.meal_type,
        diet_type=payload.diet_type,
        max_time_minutes=payload.max_time_minutes,
        max_budget_inr=payload.max_budget_inr,
        is_healthy=payload.is_healthy,
        is_budget_friendly=payload.is_budget_friendly,
        sort_by=payload.sort_by,
        prioritize_expiring=payload.prioritize_expiring,
    )

    return recommend_recipes(
        recipes=recipes,
        user_ingredients=user_ingredients,
        alias_lookup=aliases,
        expiring_ingredients=expiring_names,
        options=opts,
    )


@router.post("/calculate-quantities")
def calculate_quantities(
    payload: QuantityCalculateRequest,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    """Smart Quantity Calculator: scales recipe quantities and compares against user inventory."""
    recipe = (
        db.query(Recipe)
        .options(joinedload(Recipe.recipe_ingredients).joinedload(RecipeIngredient.ingredient))
        .filter(Recipe.id == payload.recipe_id)
        .first()
    )
    if not recipe:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found.")

    catalog = db.query(Ingredient).all()
    aliases = build_alias_lookup(catalog)

    inventory_items = []
    if current_user:
        inventory_items = (
            db.query(IngredientInventory)
            .filter(IngredientInventory.user_id == current_user.id)
            .all()
        )

    return calculate_recipe_quantities(
        recipe=recipe,
        target_servings=payload.servings,
        inventory_items=inventory_items,
        alias_lookup=aliases,
    )


@router.get("/{recipe_id}")
def get_recipe_details(
    recipe_id: int,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    """Return full recipe details, ingredients, step-by-step instructions, and nutrition estimates."""
    recipe = (
        db.query(Recipe)
        .options(
            joinedload(Recipe.recipe_ingredients).joinedload(RecipeIngredient.ingredient),
            joinedload(Recipe.instructions),
        )
        .filter(Recipe.id == recipe_id)
        .first()
    )
    if not recipe:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found.")

    if current_user:
        pref = db.query(UserPreference).filter(UserPreference.user_id == current_user.id).first()
        if not pref:
            pref = UserPreference(user_id=current_user.id)
            db.add(pref)
        viewed = [rid for rid in (pref.recent_viewed_recipes_json or []) if rid != recipe.id]
        viewed.insert(0, recipe.id)
        pref.recent_viewed_recipes_json = viewed[:10]
        db.commit()

    summary = _serialize_recipe_summary(recipe)
    summary["nutrition_disclaimer"] = (
        "Nutritional values are approximate per-serving estimates calculated from standard ingredient composition."
    )
    summary["cost_disclaimer"] = "Estimated cost based on average local market prices in INR."
    summary["ingredients"] = [
        {
            "ingredient_id": ri.ingredient.id,
            "name": ri.ingredient.name,
            "kannada_name": ri.ingredient.kannada_name,
            "category": ri.ingredient.category,
            "quantity": ri.quantity,
            "unit": ri.unit,
            "is_optional": ri.is_optional,
            "is_essential": ri.is_essential,
            "notes": ri.notes,
        }
        for ri in recipe.recipe_ingredients
    ]
    summary["instructions"] = [
        {
            "step_number": step.step_number,
            "instruction_text": step.instruction_text,
            "kannada_instruction": step.kannada_instruction,
            "duration_minutes": step.duration_minutes,
        }
        for step in sorted(recipe.instructions, key=lambda s: s.step_number)
    ]
    return summary
