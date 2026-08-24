import os
import uuid

import pytest
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from alembic import command
from app.config import settings
from app.database import get_db
from app.main import main

database_url = os.environ.get("DATABASE_URL") or str(settings.database_url)

engine = create_engine(
    database_url,
    connect_args={"check_same_thread": False}
    if database_url.startswith("sqlite")
    else {},
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


main.dependency_overrides[get_db] = override_get_db

alembic_cfg = Config("alembic.ini")
alembic_cfg.set_main_option("sqlalchemy.url", database_url)
command.upgrade(alembic_cfg, "head")

client = TestClient(main)


@pytest.fixture(scope="session")
def client_fixture() -> TestClient:
    return client


@pytest.fixture
def auth_headers(client_fixture: TestClient) -> dict[str, str]:
    username = f"test_{uuid.uuid4().hex[:8]}"
    email = f"{username}@example.com"
    password = "testpass"

    response = client_fixture.post(
        "/auth/register",
        json={"username": username, "email": email, "password": password},
    )
    assert response.status_code == 201, response.json()
    user_id = response.json()["id"]

    response = client_fixture.post(
        "/auth/login", json={"username": username, "password": password}
    )
    token = response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    yield headers

    with engine.begin() as conn:
        conn.execute(
            text("DELETE FROM transactions WHERE owner_id = :user_id"),
            {"user_id": user_id},
        )
        conn.execute(
            text("DELETE FROM users WHERE id = :user_id"),
            {"user_id": user_id},
        )
