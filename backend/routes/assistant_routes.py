"""Conversational AI Cooking Assistant API route."""

from datetime import date, timedelta
from typing import List, Optional

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session, joinedload

from backend.auth import get_optional_user
from backend.database import get_db
from backend.models.models import Ingredient, IngredientInventory, Recipe, RecipeIngredient, User
from backend.schemas.schemas import AssistantChatRequest
from backend.services.assistant_service import answer_cooking_query

router = APIRouter(prefix="/assistant", tags=["AI Cooking Assistant"])


@router.post("/chat")
def chat_with_assistant(
    payload: AssistantChatRequest,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    recipes = (
        db.query(Recipe)
        .options(joinedload(Recipe.recipe_ingredients).joinedload(RecipeIngredient.ingredient))
        .all()
    )
    catalog = db.query(Ingredient).all()

    user_ingredients: List[str] = list(payload.ingredients)
    expiring_names: List[str] = []

    if current_user:
        inv_items = (
            db.query(IngredientInventory)
            .filter(IngredientInventory.user_id == current_user.id)
            .all()
        )
        today = date.today()
        cutoff = today + timedelta(days=3)
        for inv in inv_items:
            if inv.ingredient_name not in user_ingredients:
                user_ingredients.append(inv.ingredient_name)
            if inv.expiry_date and today <= inv.expiry_date <= cutoff:
                expiring_names.append(inv.ingredient_name)

    return answer_cooking_query(
        query=payload.message,
        recipes=recipes,
        catalog_ingredients=catalog,
        user_inventory_names=user_ingredients,
        expiring_names=expiring_names,
    )
