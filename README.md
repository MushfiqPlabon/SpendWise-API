# SpendWise-API

FastAPI backend for tracking expenses and income. Built for learning real-world API patterns: JWT auth, SQLAlchemy ORM, PostgreSQL, Alembic migrations, and pytest.

## Tech Stack

- **Framework:** FastAPI
- **ORM:** SQLAlchemy 2.0
- **Database:** PostgreSQL (production) / SQLite (local)
- **Auth:** JWT with `python-jose[cryptography]` and `bcrypt`
- **Validation:** Pydantic v2
- **Migrations:** Alembic
- **Testing:** Pytest
- **Package Manager:** `pip`

## Setup

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` and set `DATABASE_URL` to your database connection string.

## Database

The app reads `DATABASE_URL` from the environment. No other config needed.

- PostgreSQL: `postgresql://user:password@host:5432/dbname`
- SQLite: `sqlite:///./spendwise.db`

After changing the database, run migrations:

```bash
alembic upgrade head
```

To load demo data into a fresh database:

```bash
python scripts/seed.py
```

Credentials: `demo` / `demopass`

## Running

```bash
uvicorn app:main --reload
```

Server starts on `http://localhost:8000`. Swagger UI at `/docs`. ReDoc at `/redoc`.

## Live Demo

Deployed on Render: https://spendwise-api-9b2o.onrender.com

API docs: https://spendwise-api-9b2o.onrender.com/docs

## Testing

Tests run against whatever `DATABASE_URL` is configured. Each test creates a random test user and cleans up only that user's data.

```bash
pytest
```

## API Endpoints

### Authentication

| Method | Path | Description |
|--------|------|-------------|
| POST | `/auth/register` | Register a new user |
| POST | `/auth/login` | Login and receive JWT token |

### Transactions

All transaction routes require JWT authentication via `Authorization: Bearer <token>`.

| Method | Path | Description |
|--------|------|-------------|
| POST | `/transactions` | Create a transaction |
| GET | `/transactions` | List all owned transactions |
| GET | `/transactions/{id}` | Get a specific transaction |
| PUT | `/transactions/{id}` | Update a transaction |
| DELETE | `/transactions/{id}` | Delete a transaction |
| GET | `/transactions/filter` | Filter transactions by type, category, minimum_amount, maximum_amount |

## Project Structure

```
app/
├── main.py
├── config.py
├── database.py
├── models.py
├── schemas.py
├── auth.py
├── routers/
│   ├── __init__.py
│   ├── auth.py
│   └── transactions.py
└── tests/
    ├── __init__.py
    └── test_api.py
```
