# 🍳 SMART KITCHEN

**AI-Powered Ingredient-to-Recipe Recommendation & Smart Cooking Assistant**

SMART KITCHEN helps users turn ingredients they already have at home into delicious meals—featuring Karnataka, South Indian, and North Indian recipes, smart quantity scaling, pantry expiry tracking, YOLO-based photo ingredient scanning, budget filtering, weekly meal planning, automated shopping lists, and English / ಕನ್ನಡ (Kannada) language support.

---

## Key Features

1. **What Can I Make? (Core Recommendation Engine)**:
   - Normalizes ingredient names & English/Kannada aliases (`Tomatoes` = `Tomato` = `ಟೊಮೇಟೊ`).
   - Separates essential/required ingredients from optional ingredients (never shows 100% if any required item is missing).
   - Categorizes into **Section A: You Can Make Now**, **Section B: Almost Ready**, and **Section C: More Food Ideas**.
   - Sorts by Best Match, Fastest Cooking, Fewest Missing, Lowest Estimated Cost, and Most Popular.
2. **Smart Quantity Calculator**:
   - Scales ingredient quantities dynamically for any number of servings (e.g., 2 → 4 people).
   - Compares against your MySQL pantry inventory with **GREEN** (Available), **ORANGE** (Need more), and **RED** (Missing) indicators.
   - Supports unit conversions (`kg ↔ g`, `L ↔ ml ↔ cups ↔ tbsp ↔ tsp`) and approximate density/piece conversions with transparent notices.
3. **AI Image Ingredient Recognition (OpenCV + Ultralytics YOLO)**:
   - Upload photos or capture from webcam, inspect confidence scores, edit/remove uncertain detections, and confirm before adding.
   - See [YOLO Model & Limitations](#yolo-image-recognition-setup--limitations) below.
4. **30+ Authentic Indian & Karnataka Recipes**:
   - Karnataka: *Bisi Bele Bath, Ragi Mudde, Akki Rotti, Puliyogare, Vegetable Palav, Neer Dosa, Maddur Vada, Jolada Rotti*.
   - South Indian: *Idli, Dosa, Upma, Tomato Rice, Lemon Rice, Sambar, Curd Rice, Vegetable Uttapam*.
   - North Indian & Everyday: *Chapati, Paneer Curry, Chole, Aloo Paratha, Vegetable Pulao, Dal Rice, Jeera Rice, Aloo Gobi, Poha, Masala Omelette, Vegetable Khichdi, Egg Fried Rice, Tomato Onion Egg Bhurji, Potato Rice Stir Fry, Potato Egg Rice Bowl*.
5. **AI Cooking Assistant**: Conversational assistant powered by the local recipe DB and recommendation engine (no paid API key required).
6. **Budget Suggestions, Shopping List, Weekly Meal Planner, Expiry Alerts, Nutrition Estimates, & Kannada UI**.

---

## Project Structure (`D:\SMART-KITCHEN`)

```
SMART-KITCHEN/
├── frontend/          # React + Vite + Axios + Recharts + Lucide UI
├── backend/           # FastAPI + SQLAlchemy + JWT + Pydantic API
├── ai/                # YOLO ingredient detection & recipe recommendation engine
├── database/          # MySQL schema.sql & seed_data.py
├── tests/             # End-to-end API workflow tests (pytest)
├── uploads/           # Validated uploaded photos
├── start_backend.ps1  # Windows 11 PowerShell backend launcher
├── start_frontend.ps1 # Windows 11 PowerShell frontend launcher
├── .env.example       # Environment variable template
└── README.md
```

---

## Windows 11 Setup & Execution (PowerShell)

### 1. Configure Environment Variables

Open PowerShell in `D:\SMART-KITCHEN`:

```powershell
cd D:\SMART-KITCHEN
Copy-Item .env.example .env
```

Edit `.env` and set your MySQL username/password (`MYSQL_USER`, `MYSQL_PASSWORD`, `DATABASE_URL`) and a strong `JWT_SECRET_KEY`.

### 2. Configure MySQL Database (`smart_kitchen`)

Ensure MySQL Server is running on Windows 11, then create the schema:

```powershell
mysql -u root -p < D:\SMART-KITCHEN\database\schema.sql
```

### 3. Backend Setup & Seed Data

```powershell
cd D:\SMART-KITCHEN
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
python -m database.seed_data
uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

Or use the convenience script:
```powershell
.\start_backend.ps1
```

- **Backend API**: http://127.0.0.1:8000
- **Interactive Swagger Docs**: http://127.0.0.1:8000/docs

### 4. Frontend Setup (New PowerShell Window)

```powershell
cd D:\SMART-KITCHEN\frontend
npm install
npm run dev
```

Or use:
```powershell
cd D:\SMART-KITCHEN
.\start_frontend.ps1
```

- **Frontend App**: http://localhost:5173

---

## YOLO Image Recognition Setup & Limitations

- The endpoint `POST /ai/detect-ingredients` uses **OpenCV** (`opencv-python-headless`) and **Ultralytics YOLO** (`ultralytics`).
- By default, `YOLO_MODEL_PATH=yolov8n.pt` loads standard COCO weights (Ultralytics downloads `yolov8n.pt` on first run if internet access is available, or you can place `yolov8n.pt` in `D:\SMART-KITCHEN`).
- **Limitation**: Default COCO weights recognize general objects and a limited set of food classes (`banana`, `apple`, `orange`, `broccoli`, `carrot`). For broad Indian pantry recognition (`onion`, `tomato`, `potato`, `green chilli`, `garlic`, `rice`), train or download a custom food-ingredient YOLO `.pt` model and point `YOLO_MODEL_PATH` in `.env` to that file.
- If YOLO or its weights are unavailable offline, the API cleanly reports `model_available: false` with instructions, and manual ingredient entry remains fully operational.

---

## Running Automated Workflow Tests

With your Python virtual environment activated in `D:\SMART-KITCHEN`:

```powershell
.\venv\Scripts\Activate.ps1
pytest tests\test_workflows.py -v
```
