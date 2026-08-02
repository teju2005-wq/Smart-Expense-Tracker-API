# AI Usage Notes

## 1. What was AI-generated vs. written by me

I used Claude (Anthropic) to scaffold this project, including:
- The FastAPI app structure (`src/main.py`, `src/models.py`, `src/storage.py`)
- The full test suite (`tests/test_api.py`)
- The README

I did not write the original code myself, but I set up the environment,
ran and debugged the project on my own machine, and verified every
endpoint manually rather than just trusting the generated code.

## 2. What I validated, tested, or changed, and why

- I ran `pytest tests/ -v` on a clean checkout and confirmed all 12 tests
  pass.
- While installing dependencies, `pip install -r requirements.txt` failed
  because my machine runs Python 3.14, and the pinned version of
  `pydantic-core` in requirements.txt had no pre-built wheel for that
  Python version (it tried to compile from source and needed a Rust
  toolchain I didn't have). I fixed this myself by running
  `pip install --upgrade fastapi uvicorn pydantic pytest httpx` to use
  newer versions with prebuilt wheels, instead of the exact pinned
  versions in the original requirements file.
- I started the server with `uvicorn src.main:app --reload` and manually
  tested every endpoint through the Swagger UI at `/docs`:
  - Added two expenses in different categories (food, travel) and
    confirmed the server returns a generated `id` for each.
  - Confirmed `GET /expenses` lists all expenses.
  - Confirmed `GET /expenses?category=food` correctly filters and returns
    only matching expenses.
  - Confirmed `GET /expenses/totals` returns the correct overall total and
    per-category breakdown.
  - Confirmed `DELETE /expenses/{id}` removes the expense and returns a
    404 for a non-existent id.
- All endpoints behaved as expected against the assignment spec.

## 3. AI suggestions I did not use, and why

I did not implement any of the optional bonus features (search, monthly
summary endpoint, Docker support) since they were explicitly optional and
I prioritized making sure the core five features were solid and fully
tested given the time constraint. Swagger/OpenAPI docs came for free with
FastAPI at `/docs`, so I used that during testing rather than treating it
as a separate task.