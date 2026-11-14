# Technical notes

## Architecture

- **Frontend:** React 18, Vite, TypeScript, React Router, Tailwind CSS. `/a/*` and `/b/*` share the journey implementation and API types; each version has a separate entry component. Version B imports the common flow and its own `changes.ts` only.
- **Backend:** FastAPI with Pydantic validation and SQLAlchemy 2 ORM. Alembic creates the PostgreSQL schema and loads the 12 starter recipes after the current schema is ready.
- **Database:** PostgreSQL 16. Docker Compose starts `db`, `backend`, and `frontend`; the backend applies migrations before serving.
- **Images:** locally hosted original SVG placeholder illustrations, referenced with `/images/...` paths.

## Data model

- `recipes`: ID, name, category, local image path, preparation time, servings, estimated calories per serving.
- `ingredients`: recipe, ingredient name, quantity, pantry-staple flag, display order.
- `recipe_equipment`: equipment used by each recipe.
- `steps`: recipe, step number, instructions, optional illustration, time hint, and temperature.
- `feedback`: attempt UUID, recipe, outcome, variant, optional comment and difficulty. A unique constraint on `attempt_id` prevents duplicate records.
- `favorites`: anonymous browser UUID and recipe ID, unique together; favorites survive browser restarts and are stored in PostgreSQL.

## API

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/health` | Service health (`status: ok`) |
| POST | `/api/recommendations` | Return up to three ranked recipes for ingredients, with optional equipment and maximum-time constraints |
| GET | `/api/recipes` | Search by name/category and filter or sort by category, time, and estimated calories |
| GET | `/api/recipes/{id}` | Return recipe ingredients and ordered steps |
| GET/POST/DELETE | `/api/favorites...` | List, save, or remove recipes for an anonymous browser ID |
| GET | `/api/categories` | Return supported meal categories |
| POST | `/api/assistant` | Answer cooking questions using the recipe catalog, optionally through an OpenAI-compatible chat-completions API |
| POST | `/api/feedback` | Save or return feedback for an attempt UUID |

## Matching and pantry rules

Ingredient normalization lowercases, trims, collapses whitespace, applies the requested simple plural rules and chicken synonyms, then maps the specified Russian aliases to English. User input and recipe ingredients use the same pure normalization function. Salt, pepper, water, and vegetable oil are marked `is_staple`; they are excluded from matching and missing-item calculations and listed on recipe details as assumed pantry staples.

Match percentage is `round(available required ingredients / total non-staple required ingredients × 100)`. Results sort by descending match percentage, then fewer missing ingredients, then shorter preparation time. With no optional constraints, the 12-recipe catalog returns three results even when every result scores zero. Version B can filter by stove, pots, frying pans, ovens, microwaves, air fryers, or maximum preparation time (15, 30, or 45 minutes). Strict filters can return fewer than three or no recipes; the UI explains how to broaden them instead of showing incompatible recipes. Calorie values are approximate estimates for two servings, not verified nutrition facts.

## Run locally

From the repository root, copy `.env.example` to `.env` and set `DATABASE_URL` to the target PostgreSQL URL. The example defaults to the local Compose database; remote hosts may require SSL query parameters such as `sslmode=require`. Run `docker compose up --build`; the backend runs `alembic upgrade head` against that URL before serving requests. Use a database/schema reserved for CookAI: migrations create six application tables and seed the 12 recipes. Then open `http://localhost:5173` or `http://localhost:5173/b`. Health is available at `http://localhost:8000/api/health`.

For backend tests, from `backend/` run `pytest`. For frontend checks, from `frontend/` run `npm run build` and `npm test`. The screenshot script is `scripts/capture_screenshots.ts`; it expects the Compose services to be running and a Playwright Chromium installation.

Version B discovery includes breakfast, lunch, dinner, and snack categories; text search; maximum-time and maximum-calorie filters; and sorting by time, calories, or name. Recipe details also include a cooking step timer and a persistent local shopping checklist that collects missing ingredients. Calories remain estimates. Anonymous favorites use an ID stored in browser local storage; clearing browser storage loses the link to those server-side records. For real user accounts and cross-device favorites, add authentication in a later iteration. The assistant uses the configured OpenAI-compatible provider (`OPENAI_API_KEY`, `OPENAI_BASE_URL`, and `OPENAI_MODEL`) when configured and otherwise returns deterministic catalog suggestions. The current `.env.example` uses Groq. It does not generate or claim verified nutritional facts.
