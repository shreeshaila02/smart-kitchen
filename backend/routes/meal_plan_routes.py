"""Weekly meal planner routes (Monday-Sunday, Breakfast/Lunch/Dinner) + combined shopping list."""

from typing import Dict

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from ai.recipe_recommendation import build_alias_lookup
from backend.auth import get_current_user
from backend.database import get_db
from backend.models.models import (
    Ingredient,
    IngredientInventory,
    MealPlan,
    Recipe,
    RecipeIngredient,
    ShoppingList,
    ShoppingListItem,
    User,
)
from backend.schemas.schemas import MealPlanCreate, MealPlanUpdate
from backend.services.quantity_calculator import calculate_recipe_quantities

router = APIRouter(prefix="/meal-plans", tags=["Weekly Meal Planner"])

DAYS_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
SLOTS_ORDER = ["Breakfast", "Lunch", "Dinner"]


def _serialize_plan(plan: MealPlan) -> dict:
    return {
        "id": plan.id,
        "day_of_week": plan.day_of_week,
        "meal_slot": plan.meal_slot,
        "recipe_id": plan.recipe_id,
        "servings": plan.servings,
        "notes": plan.notes,
        "recipe": {
            "id": plan.recipe.id,
            "name": plan.recipe.name,
            "kannada_name": plan.recipe.kannada_name,
            "cuisine": plan.recipe.cuisine,
            "meal_type": plan.recipe.meal_type,
            "diet_type": plan.recipe.diet_type,
            "total_time_minutes": (plan.recipe.prep_time_minutes or 0) + (plan.recipe.cook_time_minutes or 0),
            "estimated_cost_inr": plan.recipe.estimated_cost_inr,
            "calories_per_serving": plan.recipe.calories_per_serving,
            "image_url": plan.recipe.image_url,
        }
        if plan.recipe
        else None,
    }


@router.get("")
def get_meal_plans(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    plans = (
        db.query(MealPlan)
        .options(
            joinedload(MealPlan.recipe)
            .joinedload(Recipe.recipe_ingredients)
            .joinedload(RecipeIngredient.ingredient)
        )
        .filter(MealPlan.user_id == current_user.id)
        .all()
    )

    # Aggregate required ingredients across the week
    aggregated: Dict[tuple, dict] = {}
    for plan in plans:
        if not plan.recipe:
            continue
        scale = plan.servings / float(max(1, plan.recipe.default_servings or 2))
        for ri in plan.recipe.recipe_ingredients:
            if ri.is_optional:
                continue
            key = (ri.ingredient.id, ri.unit)
            if key not in aggregated:
                aggregated[key] = {
                    "ingredient_id": ri.ingredient.id,
                    "ingredient_name": ri.ingredient.name,
                    "kannada_name": ri.ingredient.kannada_name,
                    "quantity": 0.0,
                    "unit": ri.unit,
                }
            aggregated[key]["quantity"] = round(aggregated[key]["quantity"] + (ri.quantity * scale), 2)

    day_rank = {d: idx for idx, d in enumerate(DAYS_ORDER)}
    slot_rank = {s: idx for idx, s in enumerate(SLOTS_ORDER)}
    plans.sort(key=lambda p: (day_rank.get(p.day_of_week, 99), slot_rank.get(p.meal_slot, 99)))

    return {
        "plans": [_serialize_plan(p) for p in plans],
        "required_ingredients_summary": sorted(aggregated.values(), key=lambda x: x["ingredient_name"]),
    }


@router.post("", status_code=status.HTTP_201_CREATED)
def upsert_meal_plan(
    payload: MealPlanCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    recipe = db.query(Recipe).filter(Recipe.id == payload.recipe_id).first()
    if not recipe:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found.")

    existing = (
        db.query(MealPlan)
        .filter(
            MealPlan.user_id == current_user.id,
            MealPlan.day_of_week == payload.day_of_week,
            MealPlan.meal_slot == payload.meal_slot,
        )
        .first()
    )
    if existing:
        existing.recipe_id = payload.recipe_id
        existing.servings = payload.servings
        existing.notes = payload.notes
        db.commit()
        db.refresh(existing)
        plan = existing
    else:
        plan = MealPlan(
            user_id=current_user.id,
            day_of_week=payload.day_of_week,
            meal_slot=payload.meal_slot,
            recipe_id=payload.recipe_id,
            servings=payload.servings,
            notes=payload.notes,
        )
        db.add(plan)
        db.commit()
        db.refresh(plan)

    plan = (
        db.query(MealPlan)
        .options(joinedload(MealPlan.recipe))
        .filter(MealPlan.id == plan.id)
        .first()
    )
    return _serialize_plan(plan)


@router.put("/{plan_id}")
def update_meal_plan(
    plan_id: int,
    payload: MealPlanUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    plan = (
        db.query(MealPlan)
        .filter(MealPlan.id == plan_id, MealPlan.user_id == current_user.id)
        .first()
    )
    if not plan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Meal plan entry not found.")

    if payload.recipe_id is not None:
        recipe = db.query(Recipe).filter(Recipe.id == payload.recipe_id).first()
        if not recipe:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found.")
        plan.recipe_id = payload.recipe_id
    if payload.servings is not None:
        plan.servings = payload.servings
    if payload.notes is not None:
        plan.notes = payload.notes

    db.commit()
    plan = (
        db.query(MealPlan)
        .options(joinedload(MealPlan.recipe))
        .filter(MealPlan.id == plan.id)
        .first()
    )
    return _serialize_plan(plan)


@router.delete("/{plan_id}")
def delete_meal_plan(
    plan_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    plan = (
        db.query(MealPlan)
        .filter(MealPlan.id == plan_id, MealPlan.user_id == current_user.id)
        .first()
    )
    if not plan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Meal plan entry not found.")
    db.delete(plan)
    db.commit()
    return {"message": "Meal plan entry deleted.", "id": plan_id}


@router.post("/shopping-list")
def generate_meal_plan_shopping_list(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Generate combined missing ingredients from the weekly meal plan and add to active shopping list."""
    plans = (
        db.query(MealPlan)
        .options(
            joinedload(MealPlan.recipe)
            .joinedload(Recipe.recipe_ingredients)
            .joinedload(RecipeIngredient.ingredient)
        )
        .filter(MealPlan.user_id == current_user.id)
        .all()
    )
    if not plans:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Your meal plan is empty.")

    inventory = (
        db.query(IngredientInventory)
        .filter(IngredientInventory.user_id == current_user.id)
        .all()
    )
    catalog = db.query(Ingredient).all()
    aliases = build_alias_lookup(catalog)

    slist = (
        db.query(ShoppingList)
        .filter(ShoppingList.user_id == current_user.id, ShoppingList.is_active.is_(True))
        .first()
    )
    if not slist:
        slist = ShoppingList(user_id=current_user.id, name="My Kitchen Shopping List", is_active=True)
        db.add(slist)
        db.flush()

    combined: Dict[tuple, dict] = {}
    for plan in plans:
        if not plan.recipe:
            continue
        calc = calculate_recipe_quantities(plan.recipe, plan.servings, inventory, aliases)
        for row in calc["ingredients"]:
            if row["missing_quantity"] > 0 and not row["is_optional"]:
                key = (row["ingredient_id"], row["unit"])
                if key not in combined:
                    combined[key] = {
                        "ingredient_id": row["ingredient_id"],
                        "ingredient_name": row["ingredient_name"],
                        "quantity": 0.0,
                        "unit": row["unit"],
                        "estimated_price_inr": 0.0,
                    }
                combined[key]["quantity"] = round(combined[key]["quantity"] + row["missing_quantity"], 2)
                combined[key]["estimated_price_inr"] = round(
                    combined[key]["estimated_price_inr"] + row["estimated_cost_inr"], 2
                )

    for item_data in combined.values():
        db.add(
            ShoppingListItem(
                shopping_list_id=slist.id,
                ingredient_id=item_data["ingredient_id"],
                ingredient_name=item_data["ingredient_name"],
                quantity=item_data["quantity"],
                unit=item_data["unit"],
                estimated_price_inr=item_data["estimated_price_inr"],
                is_purchased=False,
            )
        )
    db.commit()
    return {"added_items": len(combined), "message": "Combined shopping list generated from weekly meal plan."}
