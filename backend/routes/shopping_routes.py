"""Shopping list routes: manage items, generate from missing recipe ingredients, estimate total cost."""

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from ai.recipe_recommendation import build_alias_lookup, normalize_ingredient_name
from backend.auth import get_current_user
from backend.database import get_db
from backend.models.models import (
    Ingredient,
    IngredientInventory,
    Recipe,
    RecipeIngredient,
    ShoppingList,
    ShoppingListItem,
    User,
)
from backend.schemas.schemas import ShoppingItemCreate, ShoppingItemUpdate
from backend.services.quantity_calculator import calculate_recipe_quantities, convert_quantity, normalize_unit

router = APIRouter(prefix="/shopping-list", tags=["Shopping List"])


def _get_or_create_active_list(user_id: int, db: Session) -> ShoppingList:
    slist = (
        db.query(ShoppingList)
        .filter(ShoppingList.user_id == user_id, ShoppingList.is_active.is_(True))
        .first()
    )
    if not slist:
        slist = ShoppingList(user_id=user_id, name="My Kitchen Shopping List", is_active=True)
        db.add(slist)
        db.commit()
        db.refresh(slist)
    return slist


def _estimate_item_price(
    name: str,
    qty: float,
    unit: str,
    catalog: List[Ingredient],
    aliases: dict,
) -> tuple[Optional[int], float]:
    canonical = normalize_ingredient_name(name, aliases)
    matched = next((ing for ing in catalog if ing.canonical_name.lower() == canonical or ing.name.lower() == name.lower()), None)
    if not matched:
        return None, round(max(10.0, qty * 5.0), 2)

    basis_qty = matched.price_basis_quantity or 100.0
    basis_unit = normalize_unit(matched.price_basis_unit or unit)
    conv, _, _ = convert_quantity(qty, normalize_unit(unit), basis_unit, canonical)
    if conv is not None and basis_qty > 0:
        est = round(max(2.0, (conv / basis_qty) * matched.estimated_price_inr), 2)
    else:
        est = round(matched.estimated_price_inr * 0.5, 2)
    return matched.id, est


def _serialize_list(slist: ShoppingList, db: Session) -> dict:
    items = (
        db.query(ShoppingListItem)
        .filter(ShoppingListItem.shopping_list_id == slist.id)
        .order_by(ShoppingListItem.is_purchased.asc(), ShoppingListItem.created_at.desc())
        .all()
    )
    total_cost = round(sum(i.estimated_price_inr or 0.0 for i in items), 2)
    remaining_cost = round(sum(i.estimated_price_inr or 0.0 for i in items if not i.is_purchased), 2)
    return {
        "id": slist.id,
        "name": slist.name,
        "total_items": len(items),
        "purchased_count": sum(1 for i in items if i.is_purchased),
        "estimated_total_cost_inr": total_cost,
        "estimated_remaining_cost_inr": remaining_cost,
        "cost_disclaimer": "Prices shown are estimates based on editable average market rates.",
        "items": [
            {
                "id": item.id,
                "ingredient_id": item.ingredient_id,
                "ingredient_name": item.ingredient_name,
                "quantity": item.quantity,
                "unit": item.unit,
                "estimated_price_inr": item.estimated_price_inr,
                "is_purchased": item.is_purchased,
                "source_recipe_id": item.source_recipe_id,
                "created_at": item.created_at,
            }
            for item in items
        ],
    }


@router.get("")
def get_shopping_list(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    slist = _get_or_create_active_list(current_user.id, db)
    return _serialize_list(slist, db)


@router.post("", status_code=status.HTTP_201_CREATED)
def add_to_shopping_list(
    payload: ShoppingItemCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Add a single shopping item OR generate missing items from `recipe_id` / `items`.
    """
    slist = _get_or_create_active_list(current_user.id, db)
    catalog = db.query(Ingredient).all()
    aliases = build_alias_lookup(catalog)
    added_items = []

    if payload.recipe_id is not None:
        recipe = (
            db.query(Recipe)
            .options(joinedload(Recipe.recipe_ingredients).joinedload(RecipeIngredient.ingredient))
            .filter(Recipe.id == payload.recipe_id)
            .first()
        )
        if not recipe:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found.")
        inventory = (
            db.query(IngredientInventory)
            .filter(IngredientInventory.user_id == current_user.id)
            .all()
        )
        calc = calculate_recipe_quantities(
            recipe=recipe,
            target_servings=payload.servings or recipe.default_servings,
            inventory_items=inventory,
            alias_lookup=aliases,
        )
        for row in calc["ingredients"]:
            if row["missing_quantity"] > 0 and not row["is_optional"]:
                item = ShoppingListItem(
                    shopping_list_id=slist.id,
                    ingredient_id=row["ingredient_id"],
                    ingredient_name=row["ingredient_name"],
                    quantity=row["missing_quantity"],
                    unit=row["unit"],
                    estimated_price_inr=row["estimated_cost_inr"],
                    is_purchased=False,
                    source_recipe_id=recipe.id,
                )
                db.add(item)
                added_items.append(item)
    elif payload.items:
        for entry in payload.items:
            name = str(entry.get("ingredient_name") or entry.get("name") or "").strip()
            if not name:
                continue
            qty = float(entry.get("quantity") or 1.0)
            unit = normalize_unit(str(entry.get("unit") or "pieces"))
            ing_id, est_price = _estimate_item_price(name, qty, unit, catalog, aliases)
            price = float(entry["estimated_price_inr"]) if entry.get("estimated_price_inr") is not None else est_price
            item = ShoppingListItem(
                shopping_list_id=slist.id,
                ingredient_id=ing_id,
                ingredient_name=name,
                quantity=qty,
                unit=unit,
                estimated_price_inr=price,
                is_purchased=False,
                source_recipe_id=payload.source_recipe_id,
            )
            db.add(item)
            added_items.append(item)
    else:
        if not payload.ingredient_name or not payload.ingredient_name.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Provide ingredient_name, items, or recipe_id.",
            )
        name = payload.ingredient_name.strip().title()
        unit = normalize_unit(payload.unit)
        ing_id, est_price = _estimate_item_price(name, payload.quantity, unit, catalog, aliases)
        price = payload.estimated_price_inr if payload.estimated_price_inr is not None else est_price
        item = ShoppingListItem(
            shopping_list_id=slist.id,
            ingredient_id=ing_id,
            ingredient_name=name,
            quantity=payload.quantity,
            unit=unit,
            estimated_price_inr=price,
            is_purchased=False,
            source_recipe_id=payload.source_recipe_id,
        )
        db.add(item)
        added_items.append(item)

    db.commit()
    return {
        "added_count": len(added_items),
        "shopping_list": _serialize_list(slist, db),
    }


@router.put("/{item_id}")
def update_shopping_item(
    item_id: int,
    payload: ShoppingItemUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    slist = _get_or_create_active_list(current_user.id, db)
    item = (
        db.query(ShoppingListItem)
        .filter(ShoppingListItem.id == item_id, ShoppingListItem.shopping_list_id == slist.id)
        .first()
    )
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Shopping item not found.")

    if payload.ingredient_name is not None:
        item.ingredient_name = payload.ingredient_name.strip().title()
    if payload.quantity is not None:
        item.quantity = payload.quantity
    if payload.unit is not None:
        item.unit = normalize_unit(payload.unit)
    if payload.estimated_price_inr is not None:
        item.estimated_price_inr = round(payload.estimated_price_inr, 2)
    if payload.is_purchased is not None:
        item.is_purchased = payload.is_purchased

    db.commit()
    return _serialize_list(slist, db)


@router.delete("/{item_id}")
def delete_shopping_item(
    item_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    slist = _get_or_create_active_list(current_user.id, db)
    item = (
        db.query(ShoppingListItem)
        .filter(ShoppingListItem.id == item_id, ShoppingListItem.shopping_list_id == slist.id)
        .first()
    )
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Shopping item not found.")
    db.delete(item)
    db.commit()
    return _serialize_list(slist, db)
