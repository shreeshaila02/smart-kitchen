"""SQLAlchemy ORM models for the smart_kitchen MySQL database."""

from datetime import date, datetime
from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import relationship

from backend.database import Base


class TimestampMixin:
    created_at = Column(DateTime, nullable=False, server_default=func.now())
    updated_at = Column(DateTime, nullable=False, server_default=func.now(), onupdate=func.now())


class User(TimestampMixin, Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(120), nullable=False)
    email = Column(String(180), nullable=False, unique=True, index=True)
    password_hash = Column(String(255), nullable=False)
    is_active = Column(Boolean, nullable=False, default=True)

    inventory_items = relationship("IngredientInventory", back_populates="user", cascade="all, delete-orphan")
    favourites = relationship("FavouriteRecipe", back_populates="user", cascade="all, delete-orphan")
    shopping_lists = relationship("ShoppingList", back_populates="user", cascade="all, delete-orphan")
    meal_plans = relationship("MealPlan", back_populates="user", cascade="all, delete-orphan")
    preferences = relationship("UserPreference", back_populates="user", uselist=False, cascade="all, delete-orphan")


class Ingredient(TimestampMixin, Base):
    __tablename__ = "ingredients"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False, unique=True, index=True)
    canonical_name = Column(String(120), nullable=False, index=True)
    kannada_name = Column(String(160), nullable=True, index=True)
    category = Column(String(60), nullable=False, index=True)
    default_unit = Column(String(30), nullable=False, default="grams")
    estimated_price_inr = Column(Float, nullable=False, default=20.0)
    price_basis_quantity = Column(Float, nullable=False, default=100.0)
    price_basis_unit = Column(String(30), nullable=False, default="grams")
    aliases_json = Column(JSON, nullable=True)
    calories_per_100g = Column(Float, nullable=True, default=0.0)
    protein_per_100g = Column(Float, nullable=True, default=0.0)
    carbs_per_100g = Column(Float, nullable=True, default=0.0)
    fat_per_100g = Column(Float, nullable=True, default=0.0)
    fibre_per_100g = Column(Float, nullable=True, default=0.0)

    recipe_links = relationship("RecipeIngredient", back_populates="ingredient")


class Recipe(TimestampMixin, Base):
    __tablename__ = "recipes"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(160), nullable=False, unique=True, index=True)
    kannada_name = Column(String(200), nullable=True)
    slug = Column(String(180), nullable=False, unique=True, index=True)
    description = Column(Text, nullable=False)
    kannada_description = Column(Text, nullable=True)
    cuisine = Column(String(80), nullable=False, index=True)
    meal_type = Column(String(60), nullable=False, index=True)
    diet_type = Column(String(40), nullable=False, index=True)
    prep_time_minutes = Column(Integer, nullable=False, default=15)
    cook_time_minutes = Column(Integer, nullable=False, default=20)
    difficulty = Column(String(30), nullable=False, default="Medium")
    default_servings = Column(Integer, nullable=False, default=2)
    image_url = Column(String(500), nullable=True)
    estimated_cost_inr = Column(Float, nullable=False, default=80.0)
    calories_per_serving = Column(Float, nullable=False, default=280.0)
    protein_g = Column(Float, nullable=False, default=8.0)
    carbs_g = Column(Float, nullable=False, default=42.0)
    fat_g = Column(Float, nullable=False, default=8.0)
    fibre_g = Column(Float, nullable=False, default=5.0)
    popularity_score = Column(Integer, nullable=False, default=80)
    is_healthy = Column(Boolean, nullable=False, default=False)
    is_budget_friendly = Column(Boolean, nullable=False, default=True)

    recipe_ingredients = relationship(
        "RecipeIngredient",
        back_populates="recipe",
        cascade="all, delete-orphan",
        order_by="RecipeIngredient.id",
    )
    instructions = relationship(
        "CookingInstruction",
        back_populates="recipe",
        cascade="all, delete-orphan",
        order_by="CookingInstruction.step_number",
    )


class RecipeIngredient(TimestampMixin, Base):
    __tablename__ = "recipe_ingredients"
    __table_args__ = (
        UniqueConstraint("recipe_id", "ingredient_id", name="uq_recipe_ingredient"),
        Index("ix_recipe_ingredients_recipe_id", "recipe_id"),
    )

    id = Column(Integer, primary_key=True, index=True)
    recipe_id = Column(Integer, ForeignKey("recipes.id", ondelete="CASCADE"), nullable=False)
    ingredient_id = Column(Integer, ForeignKey("ingredients.id", ondelete="CASCADE"), nullable=False)
    quantity = Column(Float, nullable=False)
    unit = Column(String(30), nullable=False)
    is_optional = Column(Boolean, nullable=False, default=False)
    is_essential = Column(Boolean, nullable=False, default=True)
    notes = Column(String(200), nullable=True)

    recipe = relationship("Recipe", back_populates="recipe_ingredients")
    ingredient = relationship("Ingredient", back_populates="recipe_links")


class CookingInstruction(TimestampMixin, Base):
    __tablename__ = "cooking_instructions"
    __table_args__ = (
        UniqueConstraint("recipe_id", "step_number", name="uq_recipe_step"),
    )

    id = Column(Integer, primary_key=True, index=True)
    recipe_id = Column(Integer, ForeignKey("recipes.id", ondelete="CASCADE"), nullable=False)
    step_number = Column(Integer, nullable=False)
    instruction_text = Column(Text, nullable=False)
    kannada_instruction = Column(Text, nullable=True)
    duration_minutes = Column(Integer, nullable=True, default=5)

    recipe = relationship("Recipe", back_populates="instructions")


class IngredientInventory(TimestampMixin, Base):
    __tablename__ = "ingredient_inventory"
    __table_args__ = (
        Index("ix_inventory_user_expiry", "user_id", "expiry_date"),
    )

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    ingredient_id = Column(Integer, ForeignKey("ingredients.id", ondelete="SET NULL"), nullable=True)
    ingredient_name = Column(String(120), nullable=False)
    category = Column(String(60), nullable=False, default="Other")
    quantity = Column(Float, nullable=True)
    unit = Column(String(30), nullable=True, default="grams")
    purchase_date = Column(Date, nullable=True)
    expiry_date = Column(Date, nullable=True)
    notes = Column(String(255), nullable=True)

    user = relationship("User", back_populates="inventory_items")
    ingredient = relationship("Ingredient")


class FavouriteRecipe(TimestampMixin, Base):
    __tablename__ = "favourite_recipes"
    __table_args__ = (
        UniqueConstraint("user_id", "recipe_id", name="uq_user_favourite_recipe"),
    )

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    recipe_id = Column(Integer, ForeignKey("recipes.id", ondelete="CASCADE"), nullable=False)

    user = relationship("User", back_populates="favourites")
    recipe = relationship("Recipe")


class ShoppingList(TimestampMixin, Base):
    __tablename__ = "shopping_lists"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(120), nullable=False, default="My Kitchen Shopping List")
    is_active = Column(Boolean, nullable=False, default=True)

    user = relationship("User", back_populates="shopping_lists")
    items = relationship("ShoppingListItem", back_populates="shopping_list", cascade="all, delete-orphan")


class ShoppingListItem(TimestampMixin, Base):
    __tablename__ = "shopping_list_items"

    id = Column(Integer, primary_key=True, index=True)
    shopping_list_id = Column(Integer, ForeignKey("shopping_lists.id", ondelete="CASCADE"), nullable=False, index=True)
    ingredient_id = Column(Integer, ForeignKey("ingredients.id", ondelete="SET NULL"), nullable=True)
    ingredient_name = Column(String(120), nullable=False)
    quantity = Column(Float, nullable=False, default=1.0)
    unit = Column(String(30), nullable=False, default="pieces")
    estimated_price_inr = Column(Float, nullable=False, default=20.0)
    is_purchased = Column(Boolean, nullable=False, default=False)
    source_recipe_id = Column(Integer, ForeignKey("recipes.id", ondelete="SET NULL"), nullable=True)

    shopping_list = relationship("ShoppingList", back_populates="items")
    ingredient = relationship("Ingredient")
    source_recipe = relationship("Recipe")


class MealPlan(TimestampMixin, Base):
    __tablename__ = "meal_plans"
    __table_args__ = (
        UniqueConstraint("user_id", "day_of_week", "meal_slot", name="uq_user_day_meal"),
    )

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    day_of_week = Column(String(20), nullable=False)
    meal_slot = Column(String(20), nullable=False)
    recipe_id = Column(Integer, ForeignKey("recipes.id", ondelete="CASCADE"), nullable=False)
    servings = Column(Integer, nullable=False, default=2)
    notes = Column(String(255), nullable=True)

    user = relationship("User", back_populates="meal_plans")
    recipe = relationship("Recipe")


class UserPreference(TimestampMixin, Base):
    __tablename__ = "user_preferences"
    __table_args__ = (
        UniqueConstraint("user_id", name="uq_user_preferences_user"),
    )

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    language = Column(String(10), nullable=False, default="en")
    dietary_preference = Column(String(40), nullable=False, default="All")
    preferred_cuisines_json = Column(JSON, nullable=True)
    max_budget_inr = Column(Float, nullable=True)
    default_servings = Column(Integer, nullable=False, default=2)
    recent_searches_json = Column(JSON, nullable=True)
    recent_viewed_recipes_json = Column(JSON, nullable=True)

    user = relationship("User", back_populates="preferences")
