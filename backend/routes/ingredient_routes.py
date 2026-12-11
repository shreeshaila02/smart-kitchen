"""Ingredient catalog, user pantry inventory, and food expiry management routes."""

from datetime import date, timedelta
from typing import Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from ai.recipe_recommendation import build_alias_lookup, normalize_ingredient_name
from backend.auth import get_current_user
from backend.database import get_db
from backend.models.models import Ingredient, IngredientInventory, User
from backend.schemas.schemas import (
    IngredientCatalogOut,
    IngredientPriceUpdate,
    InventoryCreate,
    InventoryOut,
    InventoryUpdate,
)
from backend.services.quantity_calculator import normalize_unit

router = APIRouter(prefix="/ingredients", tags=["Ingredients & Inventory"])


def _compute_expiry_info(expiry_date: Optional[date]) -> tuple[str, Optional[int]]:
    if not expiry_date:
        return "fresh", None
    today = date.today()
    days = (expiry_date - today).days
    if days < 0:
        return "expired", days
    if days <= 3:
        return "expiring_soon", days
    return "fresh", days


def _serialize_inventory(item: IngredientInventory) -> dict:
    exp_status, days = _compute_expiry_info(item.expiry_date)
    return {
        "id": item.id,
        "user_id": item.user_id,
        "ingredient_id": item.ingredient_id,
        "ingredient_name": item.ingredient_name,
        "category": item.category,
        "quantity": item.quantity,
        "unit": item.unit,
        "purchase_date": item.purchase_date,
        "expiry_date": item.expiry_date,
        "notes": item.notes,
        "expiry_status": exp_status,
        "days_until_expiry": days,
        "created_at": item.created_at,
        "updated_at": item.updated_at,
    }


def _match_catalog_ingredient(name: str, db: Session) -> Optional[Ingredient]:
    catalog = db.query(Ingredient).all()
    aliases = build_alias_lookup(catalog)
    canonical = normalize_ingredient_name(name, aliases)
    for ing in catalog:
        if ing.canonical_name.lower() == canonical or ing.name.lower() == name.strip().lower():
            return ing
    return None


@router.get("/catalog", response_model=List[IngredientCatalogOut])
def get_ingredient_catalog(
    search: Optional[str] = Query(default=None),
    category: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    """Public endpoint: search ingredients in English or Kannada for autocomplete & price lookup."""
    items = db.query(Ingredient).order_by(Ingredient.name.asc()).all()
    results = []
    q = search.strip().lower() if search else None

    for ing in items:
        if category and category.lower() not in ("all", "") and ing.category.lower() != category.lower():
            continue
        if q:
            haystack = [ing.name.lower(), ing.canonical_name.lower()]
            if ing.kannada_name:
                haystack.append(ing.kannada_name.lower())
            if ing.aliases_json:
                haystack.extend([str(a).lower() for a in ing.aliases_json])
            if not any(q in text for text in haystack):
                continue
        results.append(ing)
    return results


@router.put("/catalog/{ingredient_id}/price", response_model=IngredientCatalogOut)
def update_ingredient_estimated_price(
    ingredient_id: int,
    payload: IngredientPriceUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Allow updating editable estimated ingredient prices (in INR)."""
    ing = db.query(Ingredient).filter(Ingredient.id == ingredient_id).first()
    if not ing:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ingredient not found.")
    ing.estimated_price_inr = round(payload.estimated_price_inr, 2)
    db.commit()
    db.refresh(ing)
    return ing


@router.get("/expiring")
def get_expiring_ingredients(
    days_threshold: int = Query(default=3, ge=1, le=30),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Return user's inventory grouped into fresh, expiring_soon, and expired."""
    items = (
        db.query(IngredientInventory)
        .filter(IngredientInventory.user_id == current_user.id)
        .order_by(IngredientInventory.expiry_date.asc())
        .all()
    )

    today = date.today()
    cutoff = today + timedelta(days=days_threshold)
    fresh, expiring_soon, expired = [], [], []

    for item in items:
        serialized = _serialize_inventory(item)
        if item.expiry_date is None:
            fresh.append(serialized)
        elif item.expiry_date < today:
            expired.append(serialized)
        elif item.expiry_date <= cutoff:
            expiring_soon.append(serialized)
        else:
            fresh.append(serialized)

    return {
        "counts": {
            "fresh": len(fresh),
            "expiring_soon": len(expiring_soon),
            "expired": len(expired),
        },
        "fresh": fresh,
        "expiring_soon": expiring_soon,
        "expired": expired,
    }


@router.get("", response_model=List[InventoryOut])
def list_user_ingredients(
    search: Optional[str] = Query(default=None),
    category: Optional[str] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List the authenticated user's pantry ingredients."""
    query = db.query(IngredientInventory).filter(IngredientInventory.user_id == current_user.id)
    if category and category.lower() not in ("all", ""):
        query = query.filter(IngredientInventory.category == category)
    if search:
        query = query.filter(IngredientInventory.ingredient_name.ilike(f"%{search.strip()}%"))
    items = query.order_by(IngredientInventory.updated_at.desc()).all()
    return [_serialize_inventory(i) for i in items]


@router.post("", response_model=InventoryOut, status_code=status.HTTP_201_CREATED)
def add_user_ingredient(
    payload: InventoryCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Add an ingredient to the user's pantry inventory (quantity optional)."""
    catalog_match = _match_catalog_ingredient(payload.ingredient_name, db)
    resolved_name = catalog_match.name if catalog_match else payload.ingredient_name.strip().title()
    resolved_category = payload.category if payload.category != "Other" else (catalog_match.category if catalog_match else "Other")
    resolved_unit = normalize_unit(payload.unit) if payload.unit else (catalog_match.default_unit if catalog_match else "grams")

    item = IngredientInventory(
        user_id=current_user.id,
        ingredient_id=catalog_match.id if catalog_match else None,
        ingredient_name=resolved_name,
        category=resolved_category,
        quantity=payload.quantity,
        unit=resolved_unit,
        purchase_date=payload.purchase_date,
        expiry_date=payload.expiry_date,
        notes=payload.notes,
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return _serialize_inventory(item)


@router.put("/{item_id}", response_model=InventoryOut)
def update_user_ingredient(
    item_id: int,
    payload: InventoryUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = (
        db.query(IngredientInventory)
        .filter(IngredientInventory.id == item_id, IngredientInventory.user_id == current_user.id)
        .first()
    )
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Inventory item not found.")

    if payload.ingredient_name is not None:
        catalog_match = _match_catalog_ingredient(payload.ingredient_name, db)
        item.ingredient_id = catalog_match.id if catalog_match else None
        item.ingredient_name = catalog_match.name if catalog_match else payload.ingredient_name.strip().title()
    if payload.category is not None:
        item.category = payload.category
    if payload.quantity is not None:
        item.quantity = payload.quantity
    if payload.unit is not None:
        item.unit = normalize_unit(payload.unit)
    if payload.purchase_date is not None:
        item.purchase_date = payload.purchase_date
    if payload.expiry_date is not None:
        item.expiry_date = payload.expiry_date
    if payload.notes is not None:
        item.notes = payload.notes

    db.commit()
    db.refresh(item)
    return _serialize_inventory(item)


@router.delete("/{item_id}", status_code=status.HTTP_200_OK)
def delete_user_ingredient(
    item_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = (
        db.query(IngredientInventory)
        .filter(IngredientInventory.id == item_id, IngredientInventory.user_id == current_user.id)
        .first()
    )
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Inventory item not found.")
    db.delete(item)
    db.commit()
    return {"message": "Ingredient removed from inventory.", "id": item_id}
