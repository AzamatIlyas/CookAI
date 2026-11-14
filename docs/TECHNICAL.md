# Technical notes

## Architecture

- **Frontend:** React 18, Vite, TypeScript, React Router, Tailwind CSS. `/a/*` and `/b/*` share the journey implementation and API types; each version has a separate entry component. Version B imports the common flow and its own `changes.ts` only.
- **Backend:** FastAPI with Pydantic validation and SQLAlchemy 2 ORM. Alembic creates the PostgreSQL schema and loads 12 starter recipes.
- **Database:** PostgreSQL 16. Docker Compose starts `db`, `backend`, and `frontend`; the backend applies migrations before serving.
- **Images:** locally hosted original SVG placeholder illustrations, referenced with `/images/...` paths.

## Data model

- `recipes`: ID, name, local image path, preparation time.
- `ingredients`: recipe, ingredient name, pantry-staple flag, display order.
- `steps`: recipe, step number, instructions, optional illustration, time hint, and temperature.
- `feedback`: attempt UUID, recipe, outcome, variant, optional comment and difficulty. A unique constraint on `attempt_id` prevents duplicate records.

## API

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/health` | Service health (`status: ok`) |
| POST | `/api/recommendations` | Return three ranked recipes for a nonempty ingredient list |
| GET | `/api/recipes/{id}` | Return recipe ingredients and ordered steps |
| POST | `/api/feedback` | Save or return feedback for an attempt UUID |

## Matching and pantry rules

Ingredient normalization lowercases, trims, collapses whitespace, applies the requested simple plural rules and chicken synonyms, then maps the specified Russian aliases to English. User input and recipe ingredients use the same pure normalization function. Salt, pepper, water, and vegetable oil are marked `is_staple`; they are excluded from matching and missing-item calculations and listed on recipe details as assumed pantry staples.

Match percentage is `round(available required ingredients / total non-staple required ingredients × 100)`. Results sort by descending match percentage, then fewer missing ingredients, then shorter preparation time. The catalog contains 12 recipes, so the API can always fill three results even when every result scores zero.

## Run locally

From the repository root, run `docker compose up --build`, then open `http://localhost:5173` or `http://localhost:5173/b`. Health is available at `http://localhost:8000/api/health`.

For backend tests, from `backend/` run `pytest`. For frontend checks, from `frontend/` run `npm run build` and `npm test`. The screenshot script is `scripts/capture_screenshots.ts`; it expects the Compose services to be running and a Playwright Chromium installation.
