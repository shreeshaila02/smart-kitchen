"""AI Image Ingredient Recognition route with safe file validation and YOLO inference."""

import uuid
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile, status

from ai.ingredient_detection import detect_ingredients_from_image
from backend.config import settings

router = APIRouter(prefix="/ai", tags=["AI Image Recognition"])


@router.post("/detect-ingredients")
async def detect_ingredients(file: UploadFile = File(...)):
    """
    Upload an ingredient photo for YOLO + OpenCV analysis.
    Validates file extension and maximum size; returns detections requiring user confirmation.
    """
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No image file was provided.",
        )

    ext = Path(file.filename).suffix.lower()
    if ext not in settings.ALLOWED_IMAGE_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type '{ext}'. Allowed formats: {', '.join(settings.ALLOWED_IMAGE_EXTENSIONS)}",
        )

    content = await file.read()
    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if len(content) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty.",
        )
    if len(content) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Image exceeds maximum allowed size of {settings.MAX_UPLOAD_SIZE_MB} MB.",
        )

    safe_filename = f"{uuid.uuid4().hex}{ext}"
    dest_path = settings.UPLOAD_DIR / safe_filename
    with open(dest_path, "wb") as f:
        f.write(content)

    result = detect_ingredients_from_image(
        image_path=dest_path,
        model_path=settings.YOLO_MODEL_PATH,
        confidence_threshold=settings.YOLO_CONFIDENCE_THRESHOLD,
    )
    result["uploaded_file"] = safe_filename
    return result
