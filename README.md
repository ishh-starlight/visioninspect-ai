# VisionInspect AI

AI-powered manufacturing defect detection and quality inspection platform.

**Milestone 1** delivered project initialization, database schema, JWT authentication with RBAC, image upload workflow, MVTec AD dataset seeding, and the initial inspection dashboard.

**Milestone 2** completes the AI defect detection pipeline integration:
- YOLOv8 object detection model loading (`/models/defect_detector.pt`) trained on all 15 MVTec AD categories.
- Automatic splitting of combined 73 class names into `product_category` and `defect_type`.
- End-to-end AI prediction API endpoint (`POST /inspections/{id}/predict`).
- Dynamic frontend bounding box overlay with color-coded confidence badges and dashboard summary snippets.

## AI Model & Performance (Milestone 2)

| Metric | Value |
|--------|-------|
| **Architecture** | YOLOv8n (Ultralytics) |
| **Dataset** | Full MVTec AD Dataset (15 product categories) |
| **Total Classes** | 73 defect classes |
| **mAP @ 50** | `0.62` |
| **mAP @ 50–95** | `0.41` |
| **Precision** | `0.59` |
| **Recall** | `0.62` |
| **Inference Speed** | `~6ms` / image |

> [!NOTE]
> **Class Naming Convention**: Class labels follow `{category}_{defect_type}` (e.g. `screw_scratch_neck`, `leather_fold`, `bottle_broken_large`, `cable_bent_wire`). On detection, class names are split on the first underscore into `product_category` and `defect_type` and stored as separate database fields.

> [!TIP]
> **Data Scarcity Note**: Certain defect categories in the MVTec AD dataset have fewer training samples. Variable confidence levels across rare defect types are expected due to class imbalance.

## Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Python, FastAPI, Ultralytics YOLOv8, PyTorch, Pillow |
| Frontend | React.js (Next.js 14), Tailwind CSS, TypeScript |
| Database | PostgreSQL (production) / SQLite (dev testing), Alembic |
| Auth | JWT (access + refresh tokens), bcrypt |
| Containerization | Docker, Docker Compose |

## Architecture Overview

```
┌─────────────┐     REST/JWT      ┌──────────────┐     SQLAlchemy     ┌────────────┐
│  Next.js    │ ◄──────────────► │   FastAPI    │ ◄────────────────► │ PostgreSQL │
│  Frontend   │   :3000 / :8000   │   Backend    │                    │    :5432   │
└─────────────┘                   └──────────────┘                    └────────────┘
                                         │
                                         ▼
                               /models/defect_detector.pt (YOLOv8)
                               /uploads (local images)
```

### Backend Structure

```
backend/
├── app/
│   ├── core/          # Config, security, DB session, auth deps
│   ├── models/        # SQLAlchemy ORM (users, roles, products, inspections, defects)
│   ├── schemas/       # Pydantic request/response models
│   ├── routers/       # API route handlers
│   ├── services/      # Business logic (defect_detection.py, inspection_service.py)
│   └── main.py        # FastAPI app entry point
├── alembic/           # Database migrations
├── scripts/           # MVTec dataset loader & verification scripts
└── uploads/           # Stored inspection images
```

### Database Schema

- **roles** — RBAC roles (`quality_engineer`, `factory_supervisor`, `admin`)
- **users** — Accounts with hashed passwords and role FK
- **products** — Manufactured items (seeded with MVTec AD categories)
- **inspections** — Image uploads with status (`pending` / `passed` / `needs_review` / `failed`)
- **defects** — AI defect metadata (product category, defect type, pixel bounding boxes, confidence score)

## Quick Start (Docker Compose)

```bash
# Clone and start all services
docker compose up --build

# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API docs: http://localhost:8000/docs
```

On first startup, Alembic runs migrations and the backend seeds default roles and products.

## Local Development (without Docker)

### Prerequisites

- Python 3.12+
- Node.js 20+
- PostgreSQL 16+

### Backend

```bash
cd backend
python -m venv venv
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # edit DATABASE_URL and JWT_SECRET_KEY

# Create database
createdb visioninspect   # or via psql

# Run migrations
alembic upgrade head

# Start server
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

Open [http://localhost:3000](http://localhost:3000).

## MVTec AD Dataset

The [MVTec Anomaly Detection dataset](https://www.mvtec.com/company/research/datasets/mvtec-ad) provides real industrial defect images. Registration is required to download.

1. Register and download from the official site
2. Extract the archive to `data/mvtec_ad/` so categories appear as:
   ```
   data/mvtec_ad/
   ├── bottle/
   │   └── test/
   │       ├── good/
   │       └── defective/
   ├── screw/
   └── ...
   ```
3. Run the seed script:

```bash
cd backend
python scripts/load_mvtec_dataset.py --limit 10 --user-email engineer@example.com
```

## API Endpoints

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/health` | — | Health check |
| POST | `/auth/signup` | — | Register new user |
| POST | `/auth/login` | — | Login, receive JWT tokens |
| GET | `/auth/me` | JWT | Current user profile |
| GET | `/admin/users` | Supervisor/Admin | List all users |
| GET | `/products` | JWT | List products |
| POST | `/inspections/upload` | JWT | Upload single image |
| POST | `/inspections/upload-batch` | JWT | Upload multiple images |
| GET | `/inspections` | JWT | List inspections (filtered) |
| GET | `/inspections/{id}` | JWT | Inspection detail |
| POST | `/inspections/{id}/predict` | JWT | Run AI defect detection on inspection image |

### Inspection Status Logic

When `POST /inspections/{id}/predict` is invoked:
- Detections with confidence score $\ge 0.70$ $\rightarrow$ Status updated to `failed`
- Detections with confidence score between $0.50$ and $0.70$ $\rightarrow$ Status updated to `needs_review`
- No detections $\ge 0.50$ $\rightarrow$ Status updated to `passed`

### Bounding Box Confidence Color Coding (Frontend)

- **Green** ($\ge 0.80$): High confidence detection
- **Yellow** ($0.50 - 0.80$): Medium confidence detection
- **Red** ($< 0.50$): Low confidence detection

## Testing

Verify model loading and class list:
```bash
python backend/scripts/test_model_load.py
```

Run end-to-end AI detection pipeline test:
```bash
python backend/scripts/run_e2e_test.py
```

Interactive API docs are available at [http://localhost:8000/docs](http://localhost:8000/docs) when the backend is running.

## Milestone 2 Completion Summary

Milestone 2 successfully integrates the YOLOv8 model into VisionInspect AI:
- [x] Model weight loading verified (`defect_detector.pt`, 73 classes)
- [x] Class parsing implemented (`{category}_{defect_type}`)
- [x] End-to-end `POST /inspections/{id}/predict` endpoint active
- [x] Bounding box UI overlay with pixel coordinate scaling and confidence color-coding
- [x] Inspection card summary badges added to dashboard
- [x] End-to-end pipeline tested and verified

## License

Academic / learning project.

