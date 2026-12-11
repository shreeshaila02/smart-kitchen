"""
AI Ingredient Detection Module using OpenCV and Ultralytics YOLO.

Honesty & Limitations:
- Uses real OpenCV preprocessing and Ultralytics YOLO object detection.
- Standard COCO weights (`yolov8n.pt`) only recognize a small subset of food classes
  (e.g., banana, apple, orange, broccoli, carrot, hot dog, pizza, donut, cake, sandwich).
- For broad Indian kitchen ingredients (onion, tomato, potato, rice, chilli, spices),
  configure `YOLO_MODEL_PATH` in `.env` to point to a custom food-trained YOLO `.pt` model.
- If `ultralytics`, `cv2`, or the model weights are unavailable, this module clearly reports
  `model_available = False` with installation instructions and never fabricates fake detections.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

# Map COCO / common food-dataset YOLO class labels to Smart Kitchen canonical ingredient names
YOLO_LABEL_TO_INGREDIENT: Dict[str, str] = {
    "banana": "Banana",
    "apple": "Apple",
    "orange": "Orange",
    "broccoli": "Broccoli",
    "carrot": "Carrot",
    "tomato": "Tomato",
    "onion": "Onion",
    "potato": "Potato",
    "egg": "Egg",
    "garlic": "Garlic",
    "ginger": "Ginger",
    "chilli": "Green Chilli",
    "green chilli": "Green Chilli",
    "chili": "Green Chilli",
    "capsicum": "Capsicum",
    "bell pepper": "Capsicum",
    "cucumber": "Cucumber",
    "lemon": "Lemon",
    "lime": "Lemon",
    "cauliflower": "Cauliflower",
    "cabbage": "Cabbage",
    "peas": "Green Peas",
    "green peas": "Green Peas",
    "brinjal": "Brinjal",
    "eggplant": "Brinjal",
    "rice": "Rice",
    "paneer": "Paneer",
    "milk": "Milk",
    "butter": "Butter",
    "cheese": "Paneer",
    "chicken": "Chicken",
    "coconut": "Coconut",
    "coriander": "Coriander Leaves",
}

_cached_model = None
_cached_model_path: Optional[str] = None


def _load_yolo_model(model_path: str):
    """Attempt to import ultralytics and load the configured YOLO model."""
    global _cached_model, _cached_model_path
    if _cached_model is not None and _cached_model_path == model_path:
        return _cached_model, None

    try:
        import cv2  # noqa: F401
    except ImportError:
        return None, (
            "OpenCV (opencv-python-headless) is not installed. "
            "Install dependencies via: pip install -r backend/requirements.txt"
        )

    try:
        from ultralytics import YOLO
    except ImportError:
        return None, (
            "Ultralytics YOLO package is not installed. "
            "Install via: pip install ultralytics"
        )

    weights_path = Path(model_path)
    # Only load if weights exist locally or if it's a standard yolov8*.pt model Ultralytics can resolve
    try:
        model = YOLO(str(weights_path))
        _cached_model = model
        _cached_model_path = model_path
        return model, None
    except Exception as exc:
        return None, (
            f"Could not load YOLO weights '{model_path}': {exc}. "
            "Place yolov8n.pt or a custom food-ingredient YOLO model in D:\\SMART-KITCHEN "
            "and set YOLO_MODEL_PATH in .env. Manual ingredient entry remains fully available."
        )


def detect_ingredients_from_image(
    image_path: str | Path,
    model_path: str = "yolov8n.pt",
    confidence_threshold: float = 0.25,
) -> Dict[str, Any]:
    """
    Run OpenCV preprocessing + YOLO object detection on an uploaded image.
    Returns structured detections requiring explicit user confirmation before saving.
    """
    path = Path(image_path)
    if not path.exists():
        return {
            "model_available": False,
            "requires_confirmation": True,
            "model_name": model_path,
            "detections": [],
            "raw_detections": [],
            "message": "Uploaded image file could not be found on disk.",
            "limitations": "",
        }

    try:
        import cv2
    except ImportError:
        return {
            "model_available": False,
            "requires_confirmation": True,
            "model_name": model_path,
            "detections": [],
            "raw_detections": [],
            "message": "OpenCV is not installed in the Python environment. Please install requirements or enter ingredients manually.",
            "limitations": "Image recognition requires opencv-python-headless and ultralytics.",
        }

    img = cv2.imread(str(path))
    if img is None:
        return {
            "model_available": False,
            "requires_confirmation": True,
            "model_name": model_path,
            "detections": [],
            "raw_detections": [],
            "message": "Unable to decode the uploaded image. Please upload a valid JPG, PNG, or WebP photo.",
            "limitations": "",
        }

    height, width = img.shape[:2]
    # Resize oversized images for faster, consistent inference
    max_dim = 1280
    if max(height, width) > max_dim:
        scale = max_dim / float(max(height, width))
        img = cv2.resize(img, (int(width * scale), int(height * scale)), interpolation=cv2.INTER_AREA)

    model, load_error = _load_yolo_model(model_path)
    if model is None:
        return {
            "model_available": False,
            "requires_confirmation": True,
            "model_name": model_path,
            "detections": [],
            "raw_detections": [],
            "message": load_error,
            "limitations": (
                "YOLO model weights are not loaded. You can continue adding ingredients manually "
                "or download/train a food YOLO model and configure YOLO_MODEL_PATH in .env."
            ),
        }

    try:
        results = model.predict(source=img, conf=confidence_threshold, verbose=False)
    except Exception as exc:
        logger.exception("YOLO inference error")
        return {
            "model_available": False,
            "requires_confirmation": True,
            "model_name": model_path,
            "detections": [],
            "raw_detections": [],
            "message": f"YOLO inference failed: {exc}",
            "limitations": "Please use manual ingredient entry if the model cannot run in this environment.",
        }

    aggregated: Dict[str, Dict[str, Any]] = {}
    raw_detections: List[Dict[str, Any]] = []

    for result in results:
        names = result.names or {}
        if result.boxes is None:
            continue
        for box in result.boxes:
            cls_id = int(box.cls[0].item())
            conf = round(float(box.conf[0].item()), 3)
            raw_label = str(names.get(cls_id, f"class_{cls_id}")).strip()
            coords = [round(float(v), 1) for v in box.xyxy[0].tolist()]

            raw_detections.append({
                "label": raw_label,
                "confidence": conf,
                "bbox": coords,
            })

            mapped_name = YOLO_LABEL_TO_INGREDIENT.get(raw_label.lower())
            if mapped_name:
                existing = aggregated.get(mapped_name)
                if not existing or conf > existing["confidence"]:
                    aggregated[mapped_name] = {
                        "ingredient_name": mapped_name,
                        "detected_label": raw_label,
                        "confidence": conf,
                        "is_uncertain": conf < 0.5,
                        "bbox": coords,
                    }

    detections = sorted(aggregated.values(), key=lambda d: d["confidence"], reverse=True)

    limitation_note = (
        "Default COCO YOLO weights (yolov8n.pt) detect general objects and a limited set of produce "
        "(banana, apple, orange, broccoli, carrot). For Indian pantry items (onion, tomato, potato, spices), "
        "use a custom food-trained YOLO model via YOLO_MODEL_PATH in .env. Always confirm or edit detections before adding."
    )

    if not detections:
        msg = (
            "YOLO analyzed the image, but no supported food ingredients were confidently recognized. "
            "Please confirm or add your ingredients manually below."
        )
    else:
        msg = (
            f"Detected {len(detections)} supported ingredient(s). "
            "Please review, edit, or remove uncertain items before confirming."
        )

    return {
        "model_available": True,
        "requires_confirmation": True,
        "model_name": Path(model_path).name,
        "image_dimensions": {"width": width, "height": height},
        "detections": detections,
        "raw_detections": raw_detections,
        "message": msg,
        "limitations": limitation_note,
    }
