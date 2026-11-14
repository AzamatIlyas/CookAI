# CookAI

Ingredient-based cooking ideas for everyday kitchens. CookAI includes two usability variants at `/a` and `/b`, backed by FastAPI and PostgreSQL. Version B adds saved favorites, a searchable recipe catalog with meal categories and filters, a persistent shopping list, step timers, and a conversational cooking assistant.

## Run

Copy `.env.example` to `.env`, then set `DATABASE_URL` to your PostgreSQL connection string. The default points to the local Compose database; for a remote database, use its host, credentials, and any required SSL options. The example configures Groq's OpenAI-compatible API; set `OPENAI_API_KEY` to a Groq API key to enable live AI replies. `OPENAI_MODEL` and `OPENAI_BASE_URL` can select another compatible provider. Without a key, the assistant uses the local recipe catalog. Run `docker compose up --build`; Alembic applies pending migrations before the API starts. Use a database reserved for CookAI migrations. Open <http://localhost:5173> (the app redirects to Version A) or visit `/b` for Version B. The API health endpoint is <http://localhost:8000/api/health>.

## Images

The recipe and cooking-step illustrations in `frontend/public/images/` are original local SVG placeholders. Replace them with recipe photographs before a photo-led release.

More details: see [full feature requirements](docs/FULL_FEATURE_REQUIREMENTS.md), [MVP scope](docs/MVP_SCOPE.md), [technical notes](docs/TECHNICAL.md), and [A/B test plan](docs/AB_TEST_PLAN.md).
