# CookAI

Ingredient-based cooking ideas for everyday kitchens. CookAI includes two usability variants at `/a` and `/b`, backed by FastAPI and PostgreSQL. Version B adds saved favorites, a searchable recipe catalog with meal categories and filters, a persistent shopping list, step timers, and a conversational cooking assistant.

## Run

Copy `.env.example` to `.env`, then set `DATABASE_URL` to your PostgreSQL connection string and add an OpenAI API key to `OPENAI_API_KEY`. CookAI sends AI requests from the backend through OpenAI's Responses API using `gpt-6-luna` by default. API usage is billed separately from a ChatGPT subscription. Keep the key in `.env`; never put it in frontend code or commit it. Without a key, the assistant uses the local recipe catalog. Run `docker compose up --build`; Alembic applies pending migrations before the API starts. Use a database reserved for CookAI migrations. Open <http://localhost:5173> (the app redirects to Version A) or visit `/b` for Version B. The API health endpoint is <http://localhost:8000/api/health>.

## Docker code reload

The local `docker-compose.override.yml` is loaded automatically by `docker compose`. It mounts the frontend and backend source folders into their containers and enables Vite and Uvicorn reload, so saving a source file updates the running app without rebuilding the images. Run `docker compose up --build` once after adding this configuration; afterward, ordinary code changes reload automatically. Changes to dependencies still require rebuilding the relevant service.

## Accounts and email verification

Guests can run three recipe searches and ask CookAI for help with up to three cooking steps; after that, new searches and recipe browsing require an account. Trial usage is kept in an HttpOnly browser cookie and expires after 30 days. For each search, deterministic ingredient matching calculates the match percentage, then OpenAI can rerank the best catalog candidates. During cooking, users can ask AI about the current recipe step; it receives that recipe's ingredients and source instruction, and it must not invent recipe quantities or timings. If the AI service is unavailable, CookAI falls back to deterministic matching and the source instruction.

For local development, set `APP_ENV=development`; registration auto-verifies the account and signs in without sending email. Before deployment, set `APP_ENV=production`, then configure `MAIL_HOST`, `MAIL_PORT`, `MAIL_USERNAME`, `MAIL_PASSWORD`, and `MAIL_FROM` with an SMTP account. Production registration requires a single-use email verification link that expires after 24 hours. Keep `APP_BASE_URL=http://localhost:5173` and `COOKIE_SECURE=false` locally. The frontend defaults to the production API at `https://cookai-dii5.onrender.com/api`; set `VITE_API_BASE` on Vercel to override it if needed. The backend allows `https://cook-ai-theta.vercel.app` by default. On Render, set `FRONTEND_ORIGINS=https://cook-ai-theta.vercel.app`, `APP_BASE_URL=https://cook-ai-theta.vercel.app`, and `COOKIE_SECURE=true`; cross-site session cookies then use `SameSite=None; Secure`. Never commit `.env` or share SMTP passwords.

## Images

The recipe and cooking-step illustrations in `frontend/public/images/` are original local SVG placeholders. Replace them with recipe photographs before a photo-led release.

More details: see [full feature requirements](docs/FULL_FEATURE_REQUIREMENTS.md), [MVP scope](docs/MVP_SCOPE.md), [technical notes](docs/TECHNICAL.md), and [A/B test plan](docs/AB_TEST_PLAN.md).
