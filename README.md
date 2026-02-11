# ZeCore Supplier Portal — Backend

Centralized supplier purchase order tracking and delivery plan submission.

## Requirements

- Python 3.11+
- PostgreSQL 15+

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Copy the example env and adjust values:

```bash
cp .env.example .env
```

Create the database:

```bash
createdb zecore_supplier
```

Run migrations:

```bash
alembic upgrade head
```

Seed the initial admin user (password: `admin`):

```bash
python -m app.utils.seed
```

## Running

```bash
uvicorn app.main:app --reload
```

API docs available at `http://localhost:8000/docs`.

## Project structure

```
app/
  main.py              Application entrypoint
  core/                Config, security helpers
  db/                  SQLAlchemy session and base
  models/              ORM models
  schemas/             Pydantic request/response schemas
  services/            Business logic
  repositories/        Data access layer
  api/routes/          HTTP route handlers
  integrations/        External system connectors (ZeCore sync)
  utils/               Helpers, seed script
alembic/               Database migrations
```

## Architecture decisions

- **Clean layering**: Routes depend on Services, Services depend on Repositories. No ORM models leak into API responses.
- **Async throughout**: async SQLAlchemy sessions, async route handlers.
- **Delivery plan validation**: enforced at the service layer — quantity cap, date rules, 48-hour submission window, tolerance placeholder.
- **ZeCore sync**: placeholder integration with background job scaffold via APScheduler.
