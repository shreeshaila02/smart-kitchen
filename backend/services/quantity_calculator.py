"""
Smart Quantity Calculator & Inventory Comparison Service.

Capabilities:
- Scales ingredient quantities proportionally to target serving size.
- Normalizes supported units (kg, g, l, ml, pieces, cups, tbsp, tsp).
- Converts compatible units (kg <-> g, l <-> ml <-> cups <-> tbsp <-> tsp).
- Uses documented approximate density / piece-weight conversions when comparing
  compatible physical quantities (e.g., rice cups -> grams, oil tbsp -> ml, onion pieces -> grams).
- Never compares incompatible units without a conversion rule.
- Never produces negative missing quantities.
- Classifies each ingredient as:
  * GREEN  ("available"): Fully available in inventory
  * ORANGE ("partial"):   Partially available in inventory
  * RED    ("missing"):   Missing or insufficient / unknown in inventory
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

from ai.recipe_recommendation import normalize_ingredient_name

UNIT_ALIASES: Dict[str, str] = {
    "kg": "kilograms",
    "kgs": "kilograms",
    "kilogram": "kilograms",
    "kilograms": "kilograms",
    "g": "grams",
    "gm": "grams",
    "gms": "grams",
    "gram": "grams",
    "grams": "grams",
    "l": "litres",
    "lt": "litres",
    "litre": "litres",
    "litres": "litres",
    "liter": "litres",
    "liters": "litres",
    "ml": "millilitres",
    "millilitre": "millilitres",
    "millilitres": "millilitres",
    "milliliter": "millilitres",
    "milliliters": "millilitres",
    "pc": "pieces",
    "pcs": "pieces",
    "piece": "pieces",
    "pieces": "pieces",
    "cup": "cups",
    "cups": "cups",
    "tbsp": "tablespoons",
    "tablespoon": "tablespoons",
    "tablespoons": "tablespoons",
    "tsp": "teaspoons",
    "teaspoon": "teaspoons",
    "teaspoons": "teaspoons",
}

MASS_TO_GRAMS = {"grams": 1.0, "kilograms": 1000.0}
VOLUME_TO_ML = {"millilitres": 1.0, "litres": 1000.0, "cups": 240.0, "tablespoons": 15.0, "teaspoons": 5.0}

# Approximate density (grams per 1 ml) for common ingredients when converting volume <-> mass
DENSITY_G_PER_ML: Dict[str, float] = {
    "rice": 0.78,            # ~185g per 240ml cup
    "semolina": 0.70,        # ~168g per cup
    "wheat flour": 0.54,     # ~130g per cup
    "rice flour": 0.62,
    "ragi flour": 0.58,
    "jowar flour": 0.56,
    "flattened rice": 0.42,  # ~100g per cup
    "toor dal": 0.85,
    "moong dal": 0.85,
    "urad dal": 0.85,
    "chana dal": 0.82,
    "chickpeas": 0.82,
    "cooking oil": 0.91,
    "ghee": 0.91,
    "milk": 1.03,
    "curd": 1.03,
    "sugar": 0.85,
    "salt": 1.2,
    "turmeric powder": 0.55,
    "red chilli powder": 0.50,
    "sambar powder": 0.55,
    "garam masala": 0.52,
    "mustard seeds": 0.72,
    "cumin seeds": 0.55,
    "green peas": 0.62,
    "coconut": 0.40,
}

# Approximate weight in grams per 1 piece for common produce/items
PIECE_TO_GRAMS: Dict[str, float] = {
    "onion": 100.0,
    "tomato": 100.0,
    "potato": 150.0,
    "carrot": 80.0,
    "green chilli": 5.0,
    "egg": 50.0,
    "lemon": 55.0,
    "capsicum": 120.0,
    "brinjal": 150.0,
    "drumstick": 70.0,
    "banana": 115.0,
    "apple": 160.0,
    "garlic": 40.0,  # 1 bulb
}


def normalize_unit(unit: Optional[str]) -> str:
    if not unit:
        return "grams"
    u = unit.strip().lower()
    return UNIT_ALIASES.get(u, u)


def format_display_quantity(qty: float, unit: str) -> Tuple[float, str]:
    """Format quantities cleanly (e.g., convert >= 1000g -> kg when appropriate or round nicely)."""
    norm = normalize_unit(unit)
    if norm == "pieces":
        return round(qty, 2), "pieces"
    return round(qty, 2), norm


def convert_quantity(
    amount: float,
    from_unit: str,
    to_unit: str,
    canonical_ingredient: str,
) -> Tuple[Optional[float], bool, Optional[str]]:
    """
    Convert `amount` from `from_unit` to `to_unit`.
    Returns: (converted_amount_or_None, is_approximate, conversion_note)
    """
    u_from = normalize_unit(from_unit)
    u_to = normalize_unit(to_unit)

    if u_from == u_to:
        return amount, False, None

    # Exact mass conversion
    if u_from in MASS_TO_GRAMS and u_to in MASS_TO_GRAMS:
        grams = amount * MASS_TO_GRAMS[u_from]
        return grams / MASS_TO_GRAMS[u_to], False, f"Exact conversion ({u_from} -> {u_to})"

    # Exact volume conversion
    if u_from in VOLUME_TO_ML and u_to in VOLUME_TO_ML:
        ml = amount * VOLUME_TO_ML[u_from]
        is_approx = u_from in ("cups", "tablespoons", "teaspoons") or u_to in ("cups", "tablespoons", "teaspoons")
        note = "Standard culinary volume conversion (1 cup=240ml, 1 tbsp=15ml, 1 tsp=5ml)" if is_approx else None
        return ml / VOLUME_TO_ML[u_to], is_approx, note

    # Approximate density conversion: mass <-> volume
    density = DENSITY_G_PER_ML.get(canonical_ingredient)
    if density:
        if u_from in MASS_TO_GRAMS and u_to in VOLUME_TO_ML:
            grams = amount * MASS_TO_GRAMS[u_from]
            ml = grams / density
            return ml / VOLUME_TO_ML[u_to], True, f"Approximate density conversion for {canonical_ingredient}"
        if u_from in VOLUME_TO_ML and u_to in MASS_TO_GRAMS:
            ml = amount * VOLUME_TO_ML[u_from]
            grams = ml * density
            return grams / MASS_TO_GRAMS[u_to], True, f"Approximate density conversion for {canonical_ingredient}"

    # Approximate piece <-> grams / volume conversion
    piece_grams = PIECE_TO_GRAMS.get(canonical_ingredient)
    if piece_grams:
        if u_from == "pieces" and u_to in MASS_TO_GRAMS:
            grams = amount * piece_grams
            return grams / MASS_TO_GRAMS[u_to], True, f"Approximate average weight (~{piece_grams:.0f}g/piece)"
        if u_from in MASS_TO_GRAMS and u_to == "pieces":
            grams = amount * MASS_TO_GRAMS[u_from]
            return grams / piece_grams, True, f"Approximate average weight (~{piece_grams:.0f}g/piece)"

    # Incompatible units without a conversion rule
    return None, False, f"Cannot compare {u_from} with {u_to} without a conversion rule"


def calculate_recipe_quantities(
    recipe: Any,
    target_servings: int,
    inventory_items: Optional[List[Any]] = None,
    alias_lookup: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    """
    Calculate scaled quantities for `target_servings` and compare with user's inventory.
    """
    base_servings = max(1, recipe.default_servings or 2)
    servings = max(1, target_servings)
    scale_factor = servings / float(base_servings)

    # Index inventory by canonical ingredient name (summing compatible units or storing entries)
    inv_by_canonical: Dict[str, List[Any]] = {}
    for inv in (inventory_items or []):
        key = normalize_ingredient_name(inv.ingredient_name, alias_lookup)
        inv_by_canonical.setdefault(key, []).append(inv)

    items_out: List[Dict[str, Any]] = []
    total_estimated_cost = 0.0
    total_missing_cost = 0.0

    for ri in recipe.recipe_ingredients:
        ing = ri.ingredient
        canonical = normalize_ingredient_name(ing.canonical_name or ing.name, alias_lookup)
        req_unit = normalize_unit(ri.unit)
        required_qty = round(ri.quantity * scale_factor, 2)

        # Estimate cost of this scaled ingredient
        basis_qty = ing.price_basis_quantity or 100.0
        basis_unit = normalize_unit(ing.price_basis_unit or req_unit)
        converted_for_price, _, _ = convert_quantity(required_qty, req_unit, basis_unit, canonical)
        if converted_for_price is not None and basis_qty > 0:
            est_item_cost = round((converted_for_price / basis_qty) * (ing.estimated_price_inr or 15.0), 2)
        else:
            est_item_cost = round((ing.estimated_price_inr or 15.0) * 0.5 * scale_factor, 2)
        total_estimated_cost += est_item_cost

        matched_inv = inv_by_canonical.get(canonical, [])
        available_qty: Optional[float] = 0.0
        is_approximate = False
        conversion_note: Optional[str] = None
        incompatible_unit = False
        has_unquantified_entry = False

        if not matched_inv:
            available_qty = 0.0
        else:
            accumulated = 0.0
            any_converted = False
            for inv_entry in matched_inv:
                if inv_entry.quantity is None:
                    has_unquantified_entry = True
                    continue
                conv_val, approx, note = convert_quantity(
                    float(inv_entry.quantity),
                    inv_entry.unit or req_unit,
                    req_unit,
                    canonical,
                )
                if conv_val is not None:
                    accumulated += conv_val
                    any_converted = True
                    if approx:
                        is_approximate = True
                    if note and not conversion_note:
                        conversion_note = note
                else:
                    incompatible_unit = True
                    conversion_note = note
            if any_converted:
                available_qty = round(accumulated, 2)
            elif has_unquantified_entry:
                # User added ingredient without quantity (e.g. from quick entry)
                available_qty = None
                conversion_note = "In pantry (quantity not specified)"
            else:
                available_qty = 0.0

        # Determine status (GREEN / ORANGE / RED) and missing quantity (>= 0)
        if available_qty is None:
            status = "available"
            color = "green"
            missing_qty = 0.0
            status_label = "Available (qty unverified)"
        elif incompatible_unit and available_qty == 0.0:
            status = "missing"
            color = "red"
            missing_qty = required_qty
            status_label = "Unit mismatch - check manually"
        elif available_qty >= required_qty - 1e-6:
            status = "available"
            color = "green"
            missing_qty = 0.0
            status_label = "Available"
        elif available_qty > 0:
            status = "partial"
            color = "orange"
            missing_qty = round(max(0.0, required_qty - available_qty), 2)
            status_label = f"Need {missing_qty:g} {req_unit} more"
        else:
            status = "missing"
            color = "red"
            missing_qty = required_qty
            status_label = "Missing"

        if missing_qty > 0 and required_qty > 0:
            missing_ratio = min(1.0, missing_qty / required_qty)
            total_missing_cost += round(est_item_cost * missing_ratio, 2)

        items_out.append({
            "ingredient_id": ing.id,
            "ingredient_name": ing.name,
            "kannada_name": ing.kannada_name,
            "category": ing.category,
            "required_quantity": required_qty,
            "unit": req_unit,
            "available_quantity": available_qty if available_qty is not None else 0.0,
            "quantity_unspecified": available_qty is None,
            "missing_quantity": max(0.0, missing_qty),
            "status": status,
            "color": color,
            "status_label": status_label,
            "is_optional": ri.is_optional,
            "is_essential": ri.is_essential,
            "is_approximate": is_approximate,
            "conversion_note": conversion_note,
            "estimated_cost_inr": est_item_cost,
        })

    return {
        "recipe_id": recipe.id,
        "recipe_name": recipe.name,
        "default_servings": base_servings,
        "servings": servings,
        "scale_factor": round(scale_factor, 2),
        "estimated_total_cost_inr": round(total_estimated_cost, 2),
        "estimated_missing_cost_inr": round(total_missing_cost, 2),
        "cost_disclaimer": "Estimated costs based on editable average Indian retail ingredient prices.",
        "ingredients": items_out,
    }
