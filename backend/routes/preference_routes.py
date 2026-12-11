"""User preferences & dashboard activity routes."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.auth import get_current_user
from backend.database import get_db
from backend.models.models import Recipe, User, UserPreference
from backend.schemas.schemas import UserPreferenceUpdate

router = APIRouter(prefix="/preferences", tags=["User Preferences"])


def _get_or_create_pref(user_id: int, db: Session) -> UserPreference:
    pref = db.query(UserPreference).filter(UserPreference.user_id == user_id).first()
    if not pref:
        pref = UserPreference(
            user_id=user_id,
            language="en",
            dietary_preference="All",
            preferred_cuisines_json=[],
            default_servings=2,
            recent_searches_json=[],
            recent_viewed_recipes_json=[],
        )
        db.add(pref)
        db.commit()
        db.refresh(pref)
    return pref


@router.get("")
def get_preferences(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    pref = _get_or_create_pref(current_user.id, db)
    viewed_ids = pref.recent_viewed_recipes_json or []
    recent_recipes = []
    if viewed_ids:
        rows = db.query(Recipe).filter(Recipe.id.in_(viewed_ids)).all()
        by_id = {r.id: r for r in rows}
        for rid in viewed_ids:
            r = by_id.get(rid)
            if r:
                recent_recipes.append({
                    "id": r.id,
                    "name": r.name,
                    "kannada_name": r.kannada_name,
                    "cuisine": r.cuisine,
                    "image_url": r.image_url,
                    "total_time_minutes": (r.prep_time_minutes or 0) + (r.cook_time_minutes or 0),
                })

    return {
        "user_id": pref.user_id,
        "language": pref.language,
        "dietary_preference": pref.dietary_preference,
        "preferred_cuisines_json": pref.preferred_cuisines_json or [],
        "max_budget_inr": pref.max_budget_inr,
        "default_servings": pref.default_servings,
        "recent_searches": pref.recent_searches_json or [],
        "recent_viewed_recipes": recent_recipes,
    }


@router.put("")
def update_preferences(
    payload: UserPreferenceUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    pref = _get_or_create_pref(current_user.id, db)
    if payload.language is not None:
        pref.language = payload.language
    if payload.dietary_preference is not None:
        pref.dietary_preference = payload.dietary_preference
    if payload.preferred_cuisines_json is not None:
        pref.preferred_cuisines_json = payload.preferred_cuisines_json
    if payload.max_budget_inr is not None:
        pref.max_budget_inr = payload.max_budget_inr
    if payload.default_servings is not None:
        pref.default_servings = payload.default_servings

    db.commit()
    db.refresh(pref)
    return {
        "message": "Preferences updated successfully.",
        "language": pref.language,
        "dietary_preference": pref.dietary_preference,
        "preferred_cuisines_json": pref.preferred_cuisines_json or [],
        "max_budget_inr": pref.max_budget_inr,
        "default_servings": pref.default_servings,
    }
