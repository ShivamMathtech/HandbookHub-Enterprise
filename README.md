# HandbookHub Enterprise

![HandbookHub UI reference](docs/ui-reference.png)

A complete handbook publishing and reading platform where users can:

- register and sign in securely
- browse, search, and filter published handbooks
- open PDF handbooks in an embedded reader
- save reading progress and continue from the last page
- bookmark, favorite, and rate books from 1 to 5 stars
- add private notes
- view a personalized library and activity summary
- let administrators create, edit, publish, upload, and retire handbooks

## Architecture

- **Web:** Next.js App Router, TypeScript, responsive CSS
- **API:** FastAPI, async SQLAlchemy, Pydantic v2
- **Database:** PostgreSQL
- **Cache / rate-limit foundation:** Redis
- **Storage:** local volume abstraction, ready to replace with S3-compatible storage
- **Auth:** short-lived access JWT + rotating-style refresh token endpoint, RBAC
- **Ops:** Docker Compose, Alembic migrations, health checks, structured request IDs, CI workflow

## Fastest local start

1. Install Docker Desktop.
2. Copy the environment file:

```bash
cp .env.example .env
```

3. Start everything:

```bash
docker compose up --build
```

4. Open:

- Web app: http://localhost:3000
- Admin studio: http://localhost:3000/admin (admin account)
- API docs: http://localhost:8000/docs
- API health: http://localhost:8000/health

### Seeded accounts

- Admin: `admin@handbookhub.local` / `Admin@12345`
- Reader: `reader@handbookhub.local` / `Reader@12345`

Change these credentials before any public deployment.

The startup seed creates five real 14-page sample PDFs, so the reader works immediately. The admin account can publish additional handbooks and upload your own PDF files from the Admin Studio.

## Native development

### Backend

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp ../.env.example ../.env
alembic upgrade head
python -m app.seed
uvicorn app.main:app --reload --port 8000
```

A native backend still needs PostgreSQL and Redis. Running those two services through Docker is the simplest option:

```bash
docker compose up postgres redis -d
```

Use localhost URLs in `.env` when the API runs outside Docker:

```env
DATABASE_URL=postgresql+asyncpg://handbookhub:handbookhub_dev_password@localhost:5432/handbookhub
DATABASE_URL_SYNC=postgresql+psycopg://handbookhub:handbookhub_dev_password@localhost:5432/handbookhub
REDIS_URL=redis://localhost:6379/0
```

### Frontend

```bash
cd frontend
npm install
cp .env.local.example .env.local
npm run dev
```

## Important API routes

| Method | Route | Purpose |
|---|---|---|
| POST | `/api/v1/auth/register` | Create reader account |
| POST | `/api/v1/auth/login` | Sign in |
| POST | `/api/v1/auth/refresh` | Refresh access token |
| GET | `/api/v1/handbooks` | Public catalog |
| GET | `/api/v1/handbooks/{slug}` | Handbook details |
| GET | `/api/v1/handbooks/{id}/file` | Stream PDF |
| GET | `/api/v1/library/me` | Personalized library |
| PUT | `/api/v1/library/{id}/progress` | Save reading progress |
| PUT | `/api/v1/library/{id}/rating` | Set 1-5 star rating |
| PUT | `/api/v1/library/{id}/favorite` | Toggle favorite |
| PUT | `/api/v1/library/{id}/bookmark` | Toggle bookmark |
| PUT | `/api/v1/library/{id}/note` | Save personal note |
| POST | `/api/v1/admin/handbooks` | Admin creates handbook |
| POST | `/api/v1/admin/handbooks/{id}/upload` | Admin uploads PDF |

## Production hardening checklist

- replace `SECRET_KEY` and seeded passwords
- put the API behind HTTPS and a reverse proxy or API gateway
- move file storage to S3, MinIO, or another durable object store
- use a managed PostgreSQL service with automated backups and replicas
- use a managed Redis service
- add email verification, password reset, MFA for admins, and audit-log export
- configure centralized logs, traces, metrics, alerting, and vulnerability scans
- run migrations as a separate deployment job
- restrict CORS to trusted domains
- store secrets in a secret manager, never in source control

## Repository layout

```text
handbookhub-enterprise/
├── backend/          FastAPI service, migrations, tests, local storage
├── frontend/         Next.js web application
├── docs/             architecture and operational notes
├── .github/workflows CI checks
└── docker-compose.yml
```
