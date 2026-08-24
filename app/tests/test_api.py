from fastapi.testclient import TestClient


def test_create_transaction(client_fixture: TestClient, auth_headers: dict[str, str]):
    payload = {
        "title": "Groceries",
        "amount": 50.0,
        "type": "expense",
        "category": "Food",
        "date": "2024-01-15",
    }
    response = client_fixture.post("/transactions/", json=payload, headers=auth_headers)
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == payload["title"]
    assert data["amount"] == payload["amount"]
    assert isinstance(data["owner_id"], int)
    assert data["owner_id"] > 0


def test_get_all_transactions(client_fixture: TestClient, auth_headers: dict[str, str]):
    salary = {
        "title": "Salary",
        "amount": 5000.0,
        "type": "income",
        "category": "Job",
        "date": "2024-01-01",
    }
    rent = {
        "title": "Rent",
        "amount": 1500.0,
        "type": "expense",
        "category": "Housing",
        "date": "2024-01-02",
    }
    client_fixture.post("/transactions/", json=salary, headers=auth_headers)
    client_fixture.post("/transactions/", json=rent, headers=auth_headers)

    response = client_fixture.get("/transactions/", headers=auth_headers)
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_get_transaction_by_id(
    client_fixture: TestClient, auth_headers: dict[str, str]
):
    coffee = {
        "title": "Coffee",
        "amount": 4.5,
        "type": "expense",
        "category": "Food",
        "date": "2024-01-10",
    }
    create_resp = client_fixture.post(
        "/transactions/", json=coffee, headers=auth_headers
    )
    txn_id = create_resp.json()["id"]

    response = client_fixture.get(f"/transactions/{txn_id}", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["title"] == coffee["title"]

    response = client_fixture.get("/transactions/9999", headers=auth_headers)
    assert response.status_code == 404


def test_update_transaction(client_fixture: TestClient, auth_headers: dict[str, str]):
    create_payload = {
        "title": "Old Title",
        "amount": 100.0,
        "type": "expense",
        "category": "Test",
        "date": "2024-01-05",
    }
    create_resp = client_fixture.post(
        "/transactions/", json=create_payload, headers=auth_headers
    )
    txn_id = create_resp.json()["id"]

    update_payload = {"title": "New Title", "amount": 200.0}
    response = client_fixture.put(
        f"/transactions/{txn_id}", json=update_payload, headers=auth_headers
    )
    assert response.status_code == 200
    assert response.json()["title"] == update_payload["title"]
    assert response.json()["amount"] == update_payload["amount"]

    response = client_fixture.put(
        "/transactions/9999", json={"title": "X"}, headers=auth_headers
    )
    assert response.status_code == 404


def test_delete_transaction(client_fixture: TestClient, auth_headers: dict[str, str]):
    create_payload = {
        "title": "ToDelete",
        "amount": 10.0,
        "type": "expense",
        "category": "Test",
        "date": "2024-01-08",
    }
    create_resp = client_fixture.post(
        "/transactions/", json=create_payload, headers=auth_headers
    )
    txn_id = create_resp.json()["id"]

    response = client_fixture.delete(f"/transactions/{txn_id}", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["message"] == "Transaction deleted successfully"

    response = client_fixture.delete("/transactions/9999", headers=auth_headers)
    assert response.status_code == 404
