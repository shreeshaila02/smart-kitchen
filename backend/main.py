"""SMART KITCHEN FastAPI Application Entrypoint."""

from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from backend.config import settings
from backend.database import Base, SessionLocal, engine
from backend.routes import (
    ai_routes,
    assistant_routes,
    auth_routes,
    favourite_routes,
    ingredient_routes,
    meal_plan_routes,
    preference_routes,
    recipe_routes,
    shopping_routes,
)
from database.seed_data import seed_database

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database tables and seed starter Indian recipe catalog if empty."""
    try:
        Base.metadata.create_all(bind=engine)
        db = SessionLocal()
        try:
            stats = seed_database(db)
            logger.info("SMART KITCHEN database ready: %s", stats)
        finally:
            db.close()
    except Exception as exc:
        logger.warning("Database auto-init skipped or failed at startup: %s", exc)
    yield


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="AI-Powered Ingredient-to-Recipe Recommendation & Smart Cooking Assistant API",
    lifespan=lifespan,
)

allowed_origins = [
    settings.FRONTEND_ORIGIN,
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/uploads", StaticFiles(directory=str(settings.UPLOAD_DIR)), name="uploads")

app.include_router(auth_routes.router)
app.include_router(ingredient_routes.router)
app.include_router(recipe_routes.router)
app.include_router(ai_routes.router)
app.include_router(favourite_routes.router)
app.include_router(shopping_routes.router)
app.include_router(meal_plan_routes.router)
app.include_router(preference_routes.router)
app.include_router(assistant_routes.router)


@app.get("/", tags=["Health"])
def root():
    return {
        "application": "SMART KITCHEN",
        "status": "running",
        "docs_url": "/docs",
    }


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok"}
