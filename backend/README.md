# CivicSense AI — Backend

Production-ready **FastAPI** backend for the CivicSense AI civic-issue reporting platform.

---

## Architecture

```
backend/
├── app/
│   ├── main.py                  ← FastAPI app, middleware, exception handlers
│   ├── config/settings.py       ← Pydantic-settings (reads .env)
│   ├── database/connection.py   ← Async SQLAlchemy engine + session DI
│   ├── models/issue_model.py    ← ORM model (issues table)
│   ├── schemas/issue_schema.py  ← Pydantic request/response schemas
│   ├── routes/
│   │   ├── issues.py            ← /issues  CRUD + report endpoint
│   │   ├── map.py               ← /map/issues  coordinate projection
│   │   └── ai.py                ← /ai  inference status + test
│   ├── controllers/
│   │   ├── issue_controller.py  ← Upload → AI → DB pipeline
│   │   └── ai_controller.py     ← Model metadata
│   ├── services/
│   │   ├── issue_service.py     ← SQLAlchemy async CRUD
│   │   └── ai_service.py        ← YOLOv8 inference (+ mock fallback)
│   └── utils/file_utils.py      ← Pillow compress/resize, async save
├── uploads/                     ← Served statically at /uploads/*
├── models/                      ← Place YOLOv8 .pt weights here
├── requirements.txt
├── Dockerfile                   ← Multi-stage (builder → slim runtime)
├── docker-compose.yml           ← Postgres 16 + FastAPI (hot-reload)
└── .env.example                 ← Copy → .env and fill values
```

---

## Quick Start (Local — no Docker)

### 1. Prerequisites
- Python 3.12+
- PostgreSQL 14+ running locally **or** use Docker Compose

### 2. Create virtual environment & install dependencies

```bash
cd backend
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Configure environment

```bash
copy .env.example .env      # Windows
cp .env.example .env        # macOS / Linux
# Edit .env — set DATABASE_URL, SECRET_KEY, etc.
```

### 4. Start the dev server

```bash
uvicorn app.main:app --reload --port 8000
```

Open **http://localhost:8000/docs** for the interactive Swagger UI.

---

## Quick Start (Docker Compose)

```bash
cd backend
docker compose up --build
```

This starts:
- **PostgreSQL 16** on port `5432`
- **FastAPI** on port `8000` with hot-reload

---

## API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/issues/report` | Upload image + AI detect + save |
| `GET` | `/issues` | Paginated list (filters: type, severity, status) |
| `GET` | `/issues/stats` | Aggregate counts (dashboard) |
| `GET` | `/issues/{id}` | Single issue |
| `PATCH` | `/issues/{id}/status` | Update workflow status |
| `GET` | `/map/issues` | Coordinate list for map pins |
| `GET` | `/ai/status` | Model load status |
| `POST` | `/ai/test` | Run inference without storing |
| `GET` | `/health` | Liveness probe |

Full interactive docs: `http://localhost:8000/docs`

---

## AI Model

Place your trained YOLOv8 `.pt` weights at `models/civicsense_yolov8.pt`.

If the file is **absent**, the backend automatically enters **mock mode** — it returns deterministic, hash-based predictions so development works without a GPU or weights file.

### Severity Logic

| Confidence | Severity |
|-----------|----------|
| ≥ 0.85 | `high` |
| 0.60 – 0.85 | `medium` |
| < 0.60 | `low` |

---

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `postgresql+asyncpg://...` | Async PostgreSQL connection string |
| `UPLOAD_DIR` | `uploads` | Directory for saved images |
| `MODEL_PATH` | `models/civicsense_yolov8.pt` | Path to YOLOv8 weights |
| `SECRET_KEY` | *(required)* | App secret (JWT future use) |
| `MAX_FILE_SIZE_MB` | `10` | Upload size limit |
| `CORS_ORIGINS` | `["http://localhost:3000"]` | Allowed frontend origins |
| `RATE_LIMIT_REPORT` | `10/minute` | Rate limit for `/issues/report` |
| `DEBUG` | `false` | Enable SQLAlchemy query logging |

---

## Frontend Integration (Next.js)

Point your Next.js API calls to `http://localhost:8000` locally,
or your deployed backend URL in production via an environment variable:

```env
# .env.local in Next.js project
NEXT_PUBLIC_API_URL=http://localhost:8000
```

Example fetch in Next.js:
```ts
const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/issues`);
const data = await res.json();
```

---

## Production Deployment

1. Build the Docker image: `docker build -t civicsense-backend .`
2. Push to a registry (Docker Hub, ECR, GCR)
3. Deploy to **Railway**, **Render**, **Fly.io**, or **AWS ECS**
4. Set all environment variables in the platform dashboard
5. Point `DATABASE_URL` to a managed PostgreSQL (Supabase, Neon, RDS)
6. Update `CORS_ORIGINS` to include your Vercel frontend URL
