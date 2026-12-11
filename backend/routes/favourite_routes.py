"""Favourite recipes CRUD routes."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from backend.auth import get_current_user
from backend.database import get_db
from backend.models.models import FavouriteRecipe, Recipe, User
from backend.schemas.schemas import FavouriteCreate

router = APIRouter(prefix="/favourites", tags=["Favourites"])


@router.get("")
def list_favourites(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    favs = (
        db.query(FavouriteRecipe)
        .options(joinedload(FavouriteRecipe.recipe))
        .filter(FavouriteRecipe.user_id == current_user.id)
        .order_by(FavouriteRecipe.created_at.desc())
        .all()
    )
    return [
        {
            "id": fav.id,
            "recipe_id": fav.recipe_id,
            "created_at": fav.created_at,
            "recipe": {
                "id": fav.recipe.id,
                "name": fav.recipe.name,
                "kannada_name": fav.recipe.kannada_name,
                "slug": fav.recipe.slug,
                "description": fav.recipe.description,
                "cuisine": fav.recipe.cuisine,
                "meal_type": fav.recipe.meal_type,
                "diet_type": fav.recipe.diet_type,
                "prep_time_minutes": fav.recipe.prep_time_minutes,
                "cook_time_minutes": fav.recipe.cook_time_minutes,
                "total_time_minutes": (fav.recipe.prep_time_minutes or 0) + (fav.recipe.cook_time_minutes or 0),
                "difficulty": fav.recipe.difficulty,
                "default_servings": fav.recipe.default_servings,
                "image_url": fav.recipe.image_url,
                "estimated_cost_inr": fav.recipe.estimated_cost_inr,
                "calories_per_serving": fav.recipe.calories_per_serving,
            },
        }
        for fav in favs
        if fav.recipe is not None
    ]


@router.post("", status_code=status.HTTP_201_CREATED)
def add_favourite(
    payload: FavouriteCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    recipe = db.query(Recipe).filter(Recipe.id == payload.recipe_id).first()
    if not recipe:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found.")

    existing = (
        db.query(FavouriteRecipe)
        .filter(FavouriteRecipe.user_id == current_user.id, FavouriteRecipe.recipe_id == payload.recipe_id)
        .first()
    )
    if existing:
        return {"id": existing.id, "recipe_id": existing.recipe_id, "message": "Already in favourites."}

    fav = FavouriteRecipe(user_id=current_user.id, recipe_id=payload.recipe_id)
    db.add(fav)
    db.commit()
    db.refresh(fav)
    return {"id": fav.id, "recipe_id": fav.recipe_id, "message": "Recipe added to favourites."}


@router.delete("/{fav_or_recipe_id}")
def remove_favourite(
    fav_or_recipe_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Remove favourite by FavouriteRecipe.id or by Recipe.id for the current user."""
    fav = (
        db.query(FavouriteRecipe)
        .filter(
            FavouriteRecipe.user_id == current_user.id,
            (FavouriteRecipe.id == fav_or_recipe_id) | (FavouriteRecipe.recipe_id == fav_or_recipe_id),
        )
        .first()
    )
    if not fav:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Favourite recipe not found.")
    db.delete(fav)
    db.commit()
    return {"message": "Removed from favourites.", "id": fav.id, "recipe_id": fav.recipe_id}
