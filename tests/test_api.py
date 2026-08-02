"""Tests for the Smart Expense Tracker API.

Each test gets a fresh, isolated temp JSON file so tests don't
interfere with each other or with real data.
"""
import importlib
import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient


@pytest.fixture()
def client(tmp_path, monkeypatch):
    """Build a fresh app instance pointed at a temp data file for each test."""
    data_file = tmp_path / "expenses.json"
    monkeypatch.setenv("EXPENSES_DATA_FILE", str(data_file))

    # Ensure a clean import of the app module so it picks up the env var
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    if "src.main" in sys.modules:
        importlib.reload(sys.modules["src.main"])
    else:
        import src.main  # noqa: F401
    from src.main import app

    with TestClient(app) as c:
        yield c


def make_expense(**overrides):
    payload = {
        "title": "Lunch",
        "amount": 12.5,
        "category": "food",
        "date": "2026-07-30",
    }
    payload.update(overrides)
    return payload


def test_root_health_check(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_add_expense_returns_created_expense_with_id(client):
    resp = client.post("/expenses", json=make_expense())
    assert resp.status_code == 201
    body = resp.json()
    assert body["title"] == "Lunch"
    assert body["amount"] == 12.5
    assert body["category"] == "food"
    assert "id" in body and body["id"]


def test_add_expense_rejects_negative_amount(client):
    resp = client.post("/expenses", json=make_expense(amount=-5))
    assert resp.status_code == 422


def test_add_expense_rejects_blank_title(client):
    resp = client.post("/expenses", json=make_expense(title="   "))
    assert resp.status_code == 422


def test_list_expenses_empty_initially(client):
    resp = client.get("/expenses")
    assert resp.status_code == 200
    assert resp.json() == []


def test_list_expenses_returns_added_items(client):
    client.post("/expenses", json=make_expense(title="Lunch", category="food"))
    client.post("/expenses", json=make_expense(title="Bus ticket", category="travel", amount=3))
    resp = client.get("/expenses")
    assert resp.status_code == 200
    titles = {e["title"] for e in resp.json()}
    assert titles == {"Lunch", "Bus ticket"}


def test_filter_expenses_by_category(client):
    client.post("/expenses", json=make_expense(title="Lunch", category="food"))
    client.post("/expenses", json=make_expense(title="Coffee", category="food", amount=4))
    client.post("/expenses", json=make_expense(title="Bus ticket", category="travel", amount=3))

    resp = client.get("/expenses", params={"category": "food"})
    assert resp.status_code == 200
    results = resp.json()
    assert len(results) == 2
    assert all(e["category"] == "food" for e in results)


def test_filter_by_category_is_case_insensitive(client):
    client.post("/expenses", json=make_expense(title="Lunch", category="Food"))
    resp = client.get("/expenses", params={"category": "food"})
    assert len(resp.json()) == 1


def test_totals_overall_and_by_category(client):
    client.post("/expenses", json=make_expense(title="Lunch", category="food", amount=10))
    client.post("/expenses", json=make_expense(title="Coffee", category="food", amount=4))
    client.post("/expenses", json=make_expense(title="Bus ticket", category="travel", amount=3))

    resp = client.get("/expenses/totals")
    assert resp.status_code == 200
    body = resp.json()
    assert body["overall_total"] == 17
    by_cat = {c["category"]: c["total"] for c in body["by_category"]}
    assert by_cat == {"food": 14, "travel": 3}


def test_totals_with_no_expenses_is_zero(client):
    resp = client.get("/expenses/totals")
    assert resp.status_code == 200
    body = resp.json()
    assert body["overall_total"] == 0
    assert body["by_category"] == []


def test_delete_expense_removes_it(client):
    created = client.post("/expenses", json=make_expense()).json()
    expense_id = created["id"]

    del_resp = client.delete(f"/expenses/{expense_id}")
    assert del_resp.status_code == 200

    list_resp = client.get("/expenses")
    assert list_resp.json() == []


def test_delete_nonexistent_expense_returns_404(client):
    resp = client.delete("/expenses/does-not-exist")
    assert resp.status_code == 404
