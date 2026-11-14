# CookAI

Ingredient-based cooking ideas for everyday kitchens. This MVP includes two usability variants at `/a` and `/b`, backed by FastAPI and PostgreSQL.

## Run

Copy `.env.example` to `.env` if you want to customize the local database, then run `docker compose up --build`. Open <http://localhost:5173> (the app redirects to Version A) or visit `/b` for Version B. The API health endpoint is <http://localhost:8000/api/health>.

## Images

The recipe and cooking-step illustrations in `frontend/public/images/` are original local SVG placeholders. Replace them with recipe photographs before a photo-led release.

More details: see [MVP scope](docs/MVP_SCOPE.md), [technical notes](docs/TECHNICAL.md), and [A/B test plan](docs/AB_TEST_PLAN.md).
