"""Pydantic v2 request and response schemas for SMART KITCHEN API."""

from datetime import date, datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, EmailStr, Field, field_validator


# --- Auth ---
class UserRegister(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=128)
    confirm_password: str = Field(..., min_length=6, max_length=128)

    @field_validator("confirm_password")
    @classmethod
    def passwords_match(cls, v: str, info) -> str:
        if "password" in info.data and v != info.data["password"]:
            raise ValueError("Passwords do not match")
        return v


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    created_at: datetime

    model_config = {"from_attributes": True}


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# --- Ingredients & Inventory ---
class IngredientCatalogOut(BaseModel):
    id: int
    name: str
    canonical_name: str
    kannada_name: Optional[str] = None
    category: str
    default_unit: str
    estimated_price_inr: float
    price_basis_quantity: float
    price_basis_unit: str
    aliases_json: Optional[List[str]] = None
    calories_per_100g: Optional[float] = 0.0
    protein_per_100g: Optional[float] = 0.0
    carbs_per_100g: Optional[float] = 0.0
    fat_per_100g: Optional[float] = 0.0
    fibre_per_100g: Optional[float] = 0.0

    model_config = {"from_attributes": True}


class IngredientPriceUpdate(BaseModel):
    estimated_price_inr: float = Field(..., gt=0)


class InventoryCreate(BaseModel):
    ingredient_name: str = Field(..., min_length=1, max_length=120)
    category: str = Field(default="Other", max_length=60)
    quantity: Optional[float] = Field(default=None, ge=0)
    unit: Optional[str] = Field(default="grams", max_length=30)
    purchase_date: Optional[date] = None
    expiry_date: Optional[date] = None
    notes: Optional[str] = Field(default=None, max_length=255)


class InventoryUpdate(BaseModel):
    ingredient_name: Optional[str] = Field(default=None, min_length=1, max_length=120)
    category: Optional[str] = Field(default=None, max_length=60)
    quantity: Optional[float] = Field(default=None, ge=0)
    unit: Optional[str] = Field(default=None, max_length=30)
    purchase_date: Optional[date] = None
    expiry_date: Optional[date] = None
    notes: Optional[str] = Field(default=None, max_length=255)


class InventoryOut(BaseModel):
    id: int
    user_id: int
    ingredient_id: Optional[int] = None
    ingredient_name: str
    category: str
    quantity: Optional[float] = None
    unit: Optional[str] = None
    purchase_date: Optional[date] = None
    expiry_date: Optional[date] = None
    notes: Optional[str] = None
    expiry_status: Optional[str] = None
    days_until_expiry: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# --- Recipes & Recommendations ---
class RecommendRequest(BaseModel):
    ingredients: List[str] = Field(default_factory=list)
    cuisine: Optional[str] = None
    meal_type: Optional[str] = None
    diet_type: Optional[str] = None
    max_time_minutes: Optional[int] = Field(default=None, ge=1)
    max_budget_inr: Optional[float] = Field(default=None, ge=0)
    is_healthy: Optional[bool] = None
    is_budget_friendly: Optional[bool] = None
    sort_by: str = Field(default="best_match")
    use_inventory: bool = False
    prioritize_expiring: bool = True


class QuantityCalculateRequest(BaseModel):
    recipe_id: int
    servings: int = Field(default=2, ge=1, le=50)


# --- Favourites ---
class FavouriteCreate(BaseModel):
    recipe_id: int


# --- Shopping List ---
class ShoppingItemCreate(BaseModel):
    ingredient_name: Optional[str] = Field(default=None, max_length=120)
    quantity: float = Field(default=1.0, gt=0)
    unit: str = Field(default="pieces", max_length=30)
    estimated_price_inr: Optional[float] = Field(default=None, ge=0)
    source_recipe_id: Optional[int] = None
    # Optional batch generation from missing ingredients or recipe
    recipe_id: Optional[int] = None
    servings: Optional[int] = Field(default=2, ge=1)
    items: Optional[List[Dict[str, Any]]] = None


class ShoppingItemUpdate(BaseModel):
    ingredient_name: Optional[str] = Field(default=None, max_length=120)
    quantity: Optional[float] = Field(default=None, gt=0)
    unit: Optional[str] = Field(default=None, max_length=30)
    estimated_price_inr: Optional[float] = Field(default=None, ge=0)
    is_purchased: Optional[bool] = None


# --- Meal Planner ---
class MealPlanCreate(BaseModel):
    day_of_week: str = Field(..., pattern="^(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)$")
    meal_slot: str = Field(..., pattern="^(Breakfast|Lunch|Dinner)$")
    recipe_id: int
    servings: int = Field(default=2, ge=1, le=20)
    notes: Optional[str] = Field(default=None, max_length=255)


class MealPlanUpdate(BaseModel):
    recipe_id: Optional[int] = None
    servings: Optional[int] = Field(default=None, ge=1, le=20)
    notes: Optional[str] = Field(default=None, max_length=255)


# --- User Preferences ---
class UserPreferenceUpdate(BaseModel):
    language: Optional[str] = Field(default=None, pattern="^(en|kn)$")
    dietary_preference: Optional[str] = None
    preferred_cuisines_json: Optional[List[str]] = None
    max_budget_inr: Optional[float] = Field(default=None, ge=0)
    default_servings: Optional[int] = Field(default=None, ge=1, le=20)


# --- Assistant ---
class AssistantChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000)
    ingredients: List[str] = Field(default_factory=list)
