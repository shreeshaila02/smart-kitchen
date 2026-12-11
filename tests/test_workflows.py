"""
End-to-end API workflow tests covering Tests 1-8 from Section 26.
Uses an isolated SQLite database when SMART_KITCHEN_TEST_DB is set (or by default in pytest)
so tests run cleanly without mutating production MySQL data.
"""

import io
import os
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

os.environ.setdefault("DATABASE_URL", f"sqlite:///{ROOT_DIR / 'tests' / 'test_smart_kitchen.db'}")

from fastapi.testclient import TestClient
from PIL import Image
import pytest

from backend.database import Base, SessionLocal, engine
from backend.main import app
from database.seed_data import seed_database


@pytest.fixture(scope="module")
def client():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()

    with TestClient(app) as test_client:
        yield test_client

    test_db = ROOT_DIR / "tests" / "test_smart_kitchen.db"
    if test_db.exists():
        test_db.unlink()


def test_1_rice_tomato_onion_recommendations(client):
    """TEST 1: Enter Rice, Tomato, Onion -> show suitable recipes."""
    res = client.post("/recipes/recommend", json={"ingredients": ["Rice", "Tomato", "Onion"]})
    assert res.status_code == 200
    data = res.json()
    all_matches = data["you_can_make_now"] + data["almost_ready"] + data["more_food_ideas"]
    names = [r["name"] for r in all_matches]
    assert "Tomato Rice" in names
    tomato_rice = next(r for r in all_matches if r["name"] == "Tomato Rice")
    assert tomato_rice["match_percentage"] < 100.0  # Oil & Salt are missing


def test_2_rice_potato_egg_recommendations(client):
    """TEST 2: Enter Rice, Potato, Egg -> show recommendations and missing ingredients."""
    res = client.post("/recipes/recommend", json={"ingredients": ["Rice", "Potato", "Egg"]})
    assert res.status_code == 200
    data = res.json()
    all_matches = data["you_can_make_now"] + data["almost_ready"]
    assert any(r["name"] in ("Potato Egg Rice Bowl", "Egg Fried Rice", "Potato Rice Stir Fry") for r in all_matches)
    for rec in all_matches:
        assert "missing_ingredients" in rec


def test_3_quantity_calculator_doubles_from_2_to_4(client):
    """TEST 3: Select Vegetable Pulao for 2 people, change to 4 -> quantities double."""
    list_res = client.get("/recipes", params={"search": "Vegetable Pulao"})
    assert list_res.status_code == 200
    pulao = list_res.json()["recipes"][0]

    res2 = client.post("/recipes/calculate-quantities", json={"recipe_id": pulao["id"], "servings": 2})
    res4 = client.post("/recipes/calculate-quantities", json={"recipe_id": pulao["id"], "servings": 4})
    assert res2.status_code == 200 and res4.status_code == 200

    map2 = {i["ingredient_name"]: i["required_quantity"] for i in res2.json()["ingredients"]}
    map4 = {i["ingredient_name"]: i["required_quantity"] for i in res4.json()["ingredients"]}
    for name, qty2 in map2.items():
        assert map4[name] == pytest.approx(qty2 * 2)


def test_4_inventory_comparison_and_test_7_8_auth_favourites(client):
    """TEST 4, 6, 7, 8: Register/login, add inventory, compare quantities, shopping list, favourites."""
    reg = client.post(
        "/auth/register",
        json={
            "full_name": "Test Chef",
            "email": "testchef@smartkitchen.in",
            "password": "Password123",
            "confirm_password": "Password123",
        },
    )
    assert reg.status_code == 201
    token = reg.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Add 500g Rice & 2 pieces Tomato to inventory
    inv1 = client.post("/ingredients", json={"ingredient_name": "Rice", "category": "Grains", "quantity": 500, "unit": "grams"}, headers=headers)
    inv2 = client.post("/ingredients", json={"ingredient_name": "Tomato", "category": "Vegetables", "quantity": 2, "unit": "pieces"}, headers=headers)
    assert inv1.status_code == 201 and inv2.status_code == 201

    pulao = client.get("/recipes", params={"search": "Vegetable Pulao"}).json()["recipes"][0]
    calc = client.post("/recipes/calculate-quantities", json={"recipe_id": pulao["id"], "servings": 4}, headers=headers).json()
    by_name = {i["ingredient_name"]: i for i in calc["ingredients"]}
    assert by_name["Rice"]["status"] == "available"  # 400g req <= 500g avail
    assert by_name["Tomato"]["status"] == "available"  # 2 req <= 2 avail
    assert by_name["Carrot"]["status"] == "missing"

    # TEST 6: Generate shopping list from missing ingredients
    shop = client.post("/shopping-list", json={"recipe_id": pulao["id"], "servings": 4}, headers=headers)
    assert shop.status_code == 201
    assert shop.json()["added_count"] > 0

    # TEST 8: Save favourite recipe
    fav = client.post("/favourites", json={"recipe_id": pulao["id"]}, headers=headers)
    assert fav.status_code == 201
    favs = client.get("/favourites", headers=headers).json()
    assert any(f["recipe_id"] == pulao["id"] for f in favs)


def test_5_image_upload_endpoint(client):
    """TEST 5: Upload a valid image to /ai/detect-ingredients and receive structured confirmation response."""
    buf = io.BytesIO()
    Image.new("RGB", (128, 128), color=(220, 60, 40)).save(buf, format="JPEG")
    buf.seek(0)

    res = client.post(
        "/ai/detect-ingredients",
        files={"file": ("sample.jpg", buf, "image/jpeg")},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["requires_confirmation"] is True
    assert "detections" in data
    assert "model_available" in data
