# VisionInspect AI

AI-powered manufacturing defect detection and quality inspection platform.

**Milestone 1** delivers project initialization, database schema, JWT authentication with RBAC, image upload workflow, MVTec AD dataset seeding, and a basic inspection dashboard.

## Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Python, FastAPI |
| Frontend | React.js (Next.js 14), Tailwind CSS |
| Database | PostgreSQL |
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
                                  /uploads (local)
                                  (S3-ready structure)
```

### Backend Structure

```
backend/
├── app/
│   ├── core/          # Config, security, DB session, auth deps
│   ├── models/        # SQLAlchemy ORM (users, roles, products, inspections, defects)
│   ├── schemas/       # Pydantic request/response models
│   ├── routers/       # API route handlers
│   ├── services/      # Business logic
│   └── main.py        # FastAPI app entry point
├── alembic/           # Database migrations
├── scripts/           # MVTec dataset loader
└── uploads/           # Stored inspection images
```

### Database Schema

- **roles** — RBAC roles (`quality_engineer`, `factory_supervisor`, `admin`)
- **users** — Accounts with hashed passwords and role FK
- **products** — Manufactured items (seeded with MVTec AD categories)
- **inspections** — Image uploads with status (`pending` / `passed` / `failed`)
- **defects** — AI defect metadata (schema ready for Milestone 2)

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

Good images are seeded as `passed`, defective images as `failed`.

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

### Query Parameters for `GET /inspections`

- `status` — `pending`, `passed`, or `failed`
- `product_id` — Filter by product
- `user_id` — Filter by uploader (supervisors only)

### RBAC Rules

| Role | Permissions |
|------|-------------|
| `quality_engineer` | Upload images, view own inspections |
| `factory_supervisor` | View all inspections, team overview, list users |
| `admin` | Same as supervisor (extensible) |

## Testing

An HTTP test file is provided at `tests/api.http` for use with VS Code REST Client or similar tools. It covers auth, admin, and inspection endpoints.

Interactive API docs are available at [http://localhost:8000/docs](http://localhost:8000/docs) when the backend is running.

## Environment Variables

### Backend (`backend/.env`)

| Variable | Description |
|----------|-------------|
| `DATABASE_URL` | PostgreSQL connection string |
| `JWT_SECRET_KEY` | Secret for signing JWTs |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access token TTL (default 30) |
| `REFRESH_TOKEN_EXPIRE_DAYS` | Refresh token TTL (default 7) |
| `CORS_ORIGINS` | Comma-separated allowed origins |
| `UPLOAD_DIR` | Local upload directory |
| `MAX_UPLOAD_SIZE_MB` | Max file size (default 10) |
| `API_BASE_URL` | Base URL for image links |

### Frontend (`frontend/.env.local`)

| Variable | Description |
|----------|-------------|
| `NEXT_PUBLIC_API_URL` | Backend API URL |

## End-to-End Flow

1. **Sign up** at `/signup` as a quality engineer or factory supervisor
2. **Log in** at `/login`
3. **Upload** product images from the dashboard
4. **View** inspections in the card grid with status color coding
5. **Supervisors** access the Team Overview tab for all factory inspections

## Milestone 2 Preview

The `defects` table and inspection workflow are ready for AI defect detection integration. No ML models are implemented in Milestone 1.

## License

Academic / learning project.
