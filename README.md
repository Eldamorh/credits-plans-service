# Credit/Plans API (FastAPI, async SQLAlchemy, MySQL)

## Quick start

1. Put provided CSV files into `/app/seed/` as `users.csv`, `credits.csv`, `payments.csv`, `plans.csv`, `dictionary.csv`.
2. `docker compose up --build`
3. Open Swagger UI: http://localhost:8000/docs
4. Use header `X-API-Key: dev-secret` for all requests (configurable via `API_KEY`).

## Endpoints

- `GET /api/v1/credits/user_credits/{user_id}` — per-credit info for a user: closed vs open, sums, overdue.
- `POST /api/v1/plans/plans_insert` — upload an `.xlsx` file with columns (UA or EN):
  - **Місяць плану** / `period` / `month`
  - **Категорія** (`Видача` / `Збір`) / `category`
  - **Сума** / `sum` / `amount`

- `GET /api/v1/plans/plans_performance?as_of=YYYY-MM-DD` — plan vs actual for the month of `as_of`.
- `GET /api/v1/plans/year_performance?year=YYYY` — month-by-month rollup for the year, with plan completion and shares-of-year.


