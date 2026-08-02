"""Smart Expense Tracker API.

Endpoints:
  POST   /expenses            add a new expense
  GET    /expenses            list expenses (optional ?category= filter)
  GET    /expenses/totals     overall total + totals broken down by category
  DELETE /expenses/{id}       delete an expense by id
"""
import os
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse

from .models import CategoryTotal, Expense, ExpenseCreate, TotalsResponse
from .storage import ExpenseStore

DATA_FILE = os.environ.get("EXPENSES_DATA_FILE", str(Path(__file__).resolve().parent.parent / "data" / "expenses.json"))

app = FastAPI(
    title="Smart Expense Tracker API",
    description="A small REST API for tracking personal expenses.",
    version="1.0.0",
)

store = ExpenseStore(DATA_FILE)


@app.get("/", tags=["health"])
def root():
    return {"status": "ok", "service": "smart-expense-tracker"}


@app.post("/expenses", response_model=Expense, status_code=201, tags=["expenses"])
def add_expense(expense: ExpenseCreate):
    """Add a new expense. The server assigns the id."""
    return store.add(expense)


@app.get("/expenses", response_model=list[Expense], tags=["expenses"])
def list_expenses(category: str | None = Query(default=None, description="Filter by category")):
    """List all expenses, optionally filtered by category."""
    return store.get_all(category=category)


@app.get("/expenses/totals", response_model=TotalsResponse, tags=["expenses"])
def get_totals():
    """Return the overall total and a breakdown of totals by category."""
    overall, by_category = store.totals()
    return TotalsResponse(
        overall_total=overall,
        by_category=[CategoryTotal(category=c, total=t) for c, t in by_category.items()],
    )


@app.delete("/expenses/{expense_id}", status_code=200, tags=["expenses"])
def delete_expense(expense_id: str):
    """Delete an expense by id."""
    deleted = store.delete(expense_id)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Expense with id '{expense_id}' not found")
    return JSONResponse(content={"message": f"Expense '{expense_id}' deleted"})
