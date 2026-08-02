"""Simple JSON-file backed storage for expenses.

Kept deliberately simple (no ORM/database) per the assignment spec.
Not thread-safe / not meant for concurrent production use -- fine for
a take-home assignment and for tests, which point it at a temp file.
"""
import json
import uuid
from datetime import date
from pathlib import Path
from typing import Optional

from .models import Expense, ExpenseCreate


class ExpenseStore:
    def __init__(self, file_path: str | Path):
        self.file_path = Path(file_path)
        if not self.file_path.exists():
            self.file_path.parent.mkdir(parents=True, exist_ok=True)
            self._write([])

    # -- internal helpers ---------------------------------------------------
    def _read(self) -> list[dict]:
        if self.file_path.stat().st_size == 0:
            return []
        with open(self.file_path, "r") as f:
            return json.load(f)

    def _write(self, data: list[dict]) -> None:
        with open(self.file_path, "w") as f:
            json.dump(data, f, indent=2, default=str)

    # -- public API -----------------------------------------------------
    def add(self, expense_in: ExpenseCreate) -> Expense:
        data = self._read()
        new_expense = Expense(id=str(uuid.uuid4()), **expense_in.model_dump())
        record = new_expense.model_dump()
        record["date"] = record["date"].isoformat() if isinstance(record["date"], date) else record["date"]
        data.append(record)
        self._write(data)
        return new_expense

    def get_all(self, category: Optional[str] = None) -> list[Expense]:
        data = self._read()
        if category:
            data = [d for d in data if d["category"].lower() == category.lower()]
        return [Expense(**d) for d in data]

    def delete(self, expense_id: str) -> bool:
        data = self._read()
        filtered = [d for d in data if d["id"] != expense_id]
        if len(filtered) == len(data):
            return False
        self._write(filtered)
        return True

    def totals(self) -> tuple[float, dict[str, float]]:
        data = self._read()
        overall = sum(d["amount"] for d in data)
        by_category: dict[str, float] = {}
        for d in data:
            by_category[d["category"]] = by_category.get(d["category"], 0) + d["amount"]
        return round(overall, 2), {k: round(v, 2) for k, v in by_category.items()}
