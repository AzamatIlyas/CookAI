import os
import hashlib
import json
import re
from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

from fastapi import FastAPI, Depends, HTTPException, Query, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select, or_, delete, func, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload, joinedload

from .db import get_db
from .models import Recipe, Ingredient, Feedback, Favorite, User, UserSession, EmailVerificationToken, AuthAttempt, GuestTrial, GuestTrialRecipe, CookingHistory, ShoppingListItem
from .schemas import (
    RecommendationRequest, Recommendation, RecipeOut, FeedbackRequest, FeedbackOut,
    RecipeSearch, FavoriteRequest, AssistantRequest, AssistantResponse, RegisterRequest,
    LoginRequest, VerifyEmailRequest, ResendVerificationRequest, AuthMessage, AuthUserOut,
    RecommendationSearchOut, TrialStatusOut, CookingHelpRequest, CookingHelpOut, CookingHistoryOut,
    ShoppingListItemOut, ShoppingListReplace, ShoppingListAdd,
    AllergenCode, DietaryPreference,
)
from .auth import (
    SESSION_COOKIE, SESSION_DAYS, VERIFICATION_HOURS, email_is_configured,
    hash_password, verify_password, new_secret, token_hash, send_verification_email,
)
from .matching import rank_recipes
from .normalize import normalize_ingredient, closest_known_ingredient
from .ai import complete as ai_complete
from .seed import CATEGORIES
from .audience import router as audience_router

app = FastAPI(title="CookAI API", version="1.1.0")
app.include_router(audience_router)
origins = ["http://localhost:5173", "http://127.0.0.1:5173", "https://cook-ai-theta.vercel.app"]
for origin in os.getenv("FRONTEND_ORIGINS", "").split(","):
    origin = origin.strip().rstrip("/")
    if origin and origin not in origins:
        origins.append(origin)
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=True,
                   allow_methods=["GET", "POST", "PUT", "DELETE"], allow_headers=["Content-Type"])


def cookie_is_secure() -> bool:
    return os.getenv("COOKIE_SECURE", "false").lower() in {"1", "true", "yes"}


def cookie_samesite() -> str:
    # Vercel and Render are different sites; cross-site session cookies require None + Secure.
    return "none" if cookie_is_secure() else "lax"

DUMMY_PASSWORD_HASH = hash_password("CookAI dummy account password")
TRIAL_COOKIE = "cookai_trial"
TRIAL_DAYS = 30
TRIAL_SEARCH_LIMIT = 3
TRIAL_HELP_LIMIT = 3


def clean_ai_answer(text: str) -> str:
    """Remove Markdown asterisk markers before AI text reaches clients."""
    text = re.sub(r"(?m)^\s*\*\s+", "• ", text)
    return text.replace("*", "")


def enforce_auth_rate_limit(db: Session, action: str, email: str, limit: int, seconds: int):
    now = datetime.now(timezone.utc)
    key_hash = hashlib.sha256(email.encode("utf-8")).hexdigest()
    cutoff = now - timedelta(seconds=seconds)
    db.execute(delete(AuthAttempt).where(AuthAttempt.created_at < now - timedelta(days=1)))
    attempts = db.scalar(select(func.count()).select_from(AuthAttempt).where(
        AuthAttempt.action == action, AuthAttempt.key_hash == key_hash, AuthAttempt.created_at >= cutoff,
    )) or 0
    if attempts >= limit:
        db.commit()
        raise HTTPException(429, "Too many attempts. Please wait and try again.")
    db.add(AuthAttempt(action=action, key_hash=key_hash, created_at=now))
    db.commit()
    return key_hash


def create_session_for(user: User, db: Session, response: Response):
    raw_token = new_secret()
    now = datetime.now(timezone.utc)
    db.add(UserSession(token_hash=token_hash(raw_token), user_id=user.id, expires_at=now + timedelta(days=SESSION_DAYS)))
    db.commit()
    response.set_cookie(
        key=SESSION_COOKIE, value=raw_token, max_age=SESSION_DAYS * 24 * 60 * 60,
        httponly=True, secure=cookie_is_secure(), samesite=cookie_samesite(), path="/",
    )


def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    raw_token = request.cookies.get(SESSION_COOKIE)
    if not raw_token:
        raise HTTPException(401, "Please sign in.")
    session = db.scalar(select(UserSession).options(joinedload(UserSession.user)).where(
        UserSession.token_hash == token_hash(raw_token), UserSession.revoked_at.is_(None),
    ))
    if not session or session.expires_at <= datetime.now(timezone.utc) or not session.user.email_verified_at:
        raise HTTPException(401, "Please sign in again.")
    return session.user


def get_optional_user(request: Request, db: Session = Depends(get_db)) -> User | None:
    raw_token = request.cookies.get(SESSION_COOKIE)
    if not raw_token:
        return None
    session = db.scalar(select(UserSession).options(joinedload(UserSession.user)).where(
        UserSession.token_hash == token_hash(raw_token), UserSession.revoked_at.is_(None),
    ))
    if not session or session.expires_at <= datetime.now(timezone.utc) or not session.user.email_verified_at:
        return None
    return session.user


def queue_verification(user: User, db: Session):
    raw_token = new_secret()
    db.execute(delete(EmailVerificationToken).where(EmailVerificationToken.user_id == user.id))
    db.add(EmailVerificationToken(token_hash=token_hash(raw_token), user_id=user.id,
                                  expires_at=datetime.now(timezone.utc) + timedelta(hours=VERIFICATION_HOURS)))
    return raw_token


def guest_trial_from_request(request: Request, response: Response, db: Session) -> GuestTrial:
    raw_token = request.cookies.get(TRIAL_COOKIE)
    trial = db.get(GuestTrial, token_hash(raw_token)) if raw_token else None
    now = datetime.now(timezone.utc)
    if trial:
        expires_at = trial.expires_at
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)
        if expires_at > now:
            return trial
    raw_token = new_secret()
    trial = GuestTrial(token_hash=token_hash(raw_token), search_count=0, help_count=0,
                       created_at=now, expires_at=now + timedelta(days=TRIAL_DAYS))
    db.add(trial)
    db.commit()
    response.set_cookie(
        key=TRIAL_COOKIE, value=raw_token, max_age=TRIAL_DAYS * 24 * 60 * 60,
        httponly=True, secure=cookie_is_secure(), samesite=cookie_samesite(), path="/",
    )
    return trial


def consume_trial(db: Session, trial: GuestTrial, action: str) -> int:
    now = datetime.now(timezone.utc)
    if action == "search":
        field, maximum = GuestTrial.search_count, TRIAL_SEARCH_LIMIT
    else:
        field, maximum = GuestTrial.help_count, TRIAL_HELP_LIMIT
    next_count = db.execute(update(GuestTrial).where(
        GuestTrial.token_hash == trial.token_hash, GuestTrial.expires_at > now, field < maximum,
    ).values({field.key: field + 1}).returning(field)).scalar_one_or_none()
    if next_count is None:
        db.rollback()
        raise HTTPException(402, "Your free trial is used. Create an account to continue.")
    db.commit()
    return maximum - next_count


def require_recipe_in_trial(db: Session, trial: GuestTrial, recipe_id: str):
    access = db.scalar(select(GuestTrialRecipe.id).where(
        GuestTrialRecipe.guest_token_hash == trial.token_hash,
        GuestTrialRecipe.recipe_id == recipe_id,
    ))
    if not access:
        raise HTTPException(402, "Your free trial is used. Create an account to continue.")
    return True


def claim_guest_history(request: Request, user: User, db: Session):
    raw_token = request.cookies.get(TRIAL_COOKIE)
    if not raw_token:
        return
    guest_hash = token_hash(raw_token)
    db.execute(update(CookingHistory).where(
        CookingHistory.guest_token_hash == guest_hash,
    ).values(user_id=user.id, guest_token_hash=None))
    db.commit()


def record_cooking_history(feedback: Feedback, request: Request, response: Response,
                           user: User | None, db: Session):
    if feedback.outcome != "cooked":
        return
    previous = db.scalar(select(CookingHistory).where(CookingHistory.feedback_id == feedback.id))
    if previous:
        if user and previous.guest_token_hash:
            previous.user_id = user.id
            previous.guest_token_hash = None
            db.commit()
        return
    if user:
        owner = {"user_id": user.id, "guest_token_hash": None}
    else:
        trial = guest_trial_from_request(request, response, db)
        owner = {"user_id": None, "guest_token_hash": trial.token_hash}
    db.add(CookingHistory(feedback_id=feedback.id, recipe_id=feedback.recipe_id,
                          cooked_at=datetime.now(timezone.utc), **owner))
    db.commit()


def remember_trial_recipes(db: Session, trial: GuestTrial | None, recipe_ids: list[str]):
    if not trial or not recipe_ids:
        return
    ids = set(recipe_ids)
    existing = set(db.scalars(select(GuestTrialRecipe.recipe_id).where(
        GuestTrialRecipe.guest_token_hash == trial.token_hash,
        GuestTrialRecipe.recipe_id.in_(ids),
    )).all())
    db.add_all(GuestTrialRecipe(guest_token_hash=trial.token_hash, recipe_id=recipe_id)
               for recipe_id in ids - existing)
    db.commit()


async def ai_rank_candidates(candidates: list[dict], ingredients: list[str], equipment: list[str] | None,
                             max_time: int | None, category: str | None,
                             max_calories: int | None, allergens_to_avoid: list[str] | None = None,
                             dietary_preferences: list[str] | None = None) -> tuple[list[dict], bool]:
    if not candidates or not os.getenv("OPENAI_API_KEY"):
        return candidates[:3], False
    ranked_candidates = candidates[:24]
    allowed = {item["id"]: item for item in ranked_candidates}
    summary = [{"id": item["id"], "name": item["name"], "category": item["category"],
                "match_percent": item["match_percent"], "have": item["available_ingredients"],
                "missing": item["missing_ingredients"], "minutes": item["prep_time_minutes"],
                "calories": item["calories_per_serving"]} for item in ranked_candidates]
    schema = {"type": "json_schema", "json_schema": {"name": "recipe_ranking", "strict": True,
              "schema": {"type": "object", "properties": {"recipe_ids": {"type": "array", "items": {"type": "string"}}},
                         "required": ["recipe_ids"], "additionalProperties": False}}}
    answer = await ai_complete([
        {"role": "system", "content": "You are CookAI's recipe matching engine. Select the three most useful recipes for the user's pantry and preferences. Prefer high ingredient match and fewer missing ingredients; honor the requested category, time, and equipment already represented in candidates. Do not invent recipes or facts. Return only JSON with recipe_ids, using IDs from the provided candidates."},
        {"role": "user", "content": json.dumps({"ingredients": ingredients, "equipment": equipment,
             "max_time_minutes": max_time, "max_calories": max_calories, "category": category,
             "allergens_to_avoid": allergens_to_avoid or [], "dietary_preferences": dietary_preferences or [],
             "candidates": summary}, ensure_ascii=False)},
    ], max_tokens=1000, response_format=schema)
    if answer:
        try:
            ids = json.loads(answer).get("recipe_ids", [])
            selected = []
            for recipe_id in ids:
                if recipe_id in allowed and recipe_id not in {item["id"] for item in selected}:
                    selected.append(allowed[recipe_id])
                if len(selected) == 3:
                    break
            if selected:
                seen = {item["id"] for item in selected}
                selected.extend(item for item in candidates if item["id"] not in seen)
                return selected[:3], True
        except (json.JSONDecodeError, AttributeError, TypeError):
            pass
    return candidates[:3], False


@app.post("/api/auth/register", response_model=AuthMessage, status_code=202)
def register(body: RegisterRequest, request: Request, response: Response, db: Session = Depends(get_db)):
    development = os.getenv("APP_ENV", "production").lower() in {"dev", "development"}
    if not development and not email_is_configured():
        raise HTTPException(503, "Email verification is not configured. Set the SMTP values in .env first.")
    email = str(body.email).strip().lower()
    enforce_auth_rate_limit(db, "register", email, 5, 60 * 60)
    user = db.scalar(select(User).where(User.email == email))
    if user:
        if development and not user.email_verified_at:
            user.email_verified_at = datetime.now(timezone.utc)
            db.commit()
            return {"message": "This development account is now verified. Sign in to continue."}
        if development:
            raise HTTPException(409, "An account with this email already exists. Sign in instead.")
        return {"message": "If this address can be registered, a verification email will be sent."}
    user = User(id=str(uuid4()), email=email, password_hash=hash_password(body.password),
                email_verified_at=datetime.now(timezone.utc) if development else None,
                created_at=datetime.now(timezone.utc))
    db.add(user)
    try:
        db.flush()
    except IntegrityError:
        db.rollback()
        if development:
            raise HTTPException(409, "An account with this email already exists. Sign in instead.")
        return {"message": "If this address can be registered, a verification email will be sent."}
    if development:
        db.commit()
        claim_guest_history(request, user, db)
        create_session_for(user, db, response)
        return {"message": "Development account created and signed in. Email sending is disabled locally.",
                "user": {"id": user.id, "email": user.email}}
    raw_token = None if user.email_verified_at else queue_verification(user, db)
    db.commit()
    if raw_token:
        try:
            send_verification_email(email, raw_token)
        except (OSError, ValueError, RuntimeError):
            raise HTTPException(503, "We couldn't send the verification email. Check SMTP settings and request a new link.")
    return {"message": "If this address can be registered, a verification email will be sent."}


@app.post("/api/auth/resend-verification", response_model=AuthMessage, status_code=202)
def resend_verification(body: ResendVerificationRequest, db: Session = Depends(get_db)):
    development = os.getenv("APP_ENV", "production").lower() in {"dev", "development"}
    if not development and not email_is_configured():
        raise HTTPException(503, "Email verification is not configured. Set the SMTP values in .env first.")
    email = str(body.email).strip().lower()
    enforce_auth_rate_limit(db, "resend", email, 3, 60 * 60)
    user = db.scalar(select(User).where(User.email == email))
    if user and not user.email_verified_at:
        if development:
            user.email_verified_at = datetime.now(timezone.utc)
            db.commit()
            return {"message": "Email verification is disabled in local development. Sign in to continue."}
        raw_token = queue_verification(user, db)
        db.commit()
        try:
            send_verification_email(email, raw_token)
        except (OSError, ValueError, RuntimeError):
            raise HTTPException(503, "We couldn't send the verification email. Check SMTP settings and try again.")
    return {"message": "If this address has an unverified account, a new verification email will be sent."}


@app.post("/api/auth/verify-email", response_model=AuthUserOut)
def verify_email(body: VerifyEmailRequest, request: Request, response: Response, db: Session = Depends(get_db)):
    now = datetime.now(timezone.utc)
    user_id = db.execute(update(EmailVerificationToken).where(
        EmailVerificationToken.token_hash == token_hash(body.token),
        EmailVerificationToken.used_at.is_(None), EmailVerificationToken.expires_at > now,
    ).values(used_at=now).returning(EmailVerificationToken.user_id)).scalar_one_or_none()
    if not user_id:
        db.rollback()
        raise HTTPException(400, "This verification link is invalid or expired. Request a new one.")
    user = db.get(User, user_id)
    if not user:
        db.rollback()
        raise HTTPException(400, "This verification link is invalid or expired. Request a new one.")
    user.email_verified_at = now
    db.commit()
    claim_guest_history(request, user, db)
    create_session_for(user, db, response)
    return {"id": user.id, "email": user.email}


@app.post("/api/auth/login", response_model=AuthUserOut)
def login(body: LoginRequest, request: Request, response: Response, db: Session = Depends(get_db)):
    email = str(body.email).strip().lower()
    rate_key = enforce_auth_rate_limit(db, "login", email, 10, 15 * 60)
    user = db.scalar(select(User).where(User.email == email))
    password_ok = verify_password(body.password, user.password_hash if user else DUMMY_PASSWORD_HASH)
    if not user or not password_ok:
        raise HTTPException(401, "Email or password is incorrect.")
    if not user.email_verified_at:
        raise HTTPException(403, "Confirm your email address before signing in.")
    db.execute(delete(AuthAttempt).where(AuthAttempt.action == "login", AuthAttempt.key_hash == rate_key))
    claim_guest_history(request, user, db)
    create_session_for(user, db, response)
    return {"id": user.id, "email": user.email}


@app.get("/api/auth/me", response_model=AuthUserOut)
def auth_me(user: User = Depends(get_current_user)):
    return {"id": user.id, "email": user.email}


@app.post("/api/auth/logout", response_model=AuthMessage)
def logout(request: Request, response: Response, db: Session = Depends(get_db)):
    raw_token = request.cookies.get(SESSION_COOKIE)
    if raw_token:
        session = db.get(UserSession, token_hash(raw_token))
        if session and not session.revoked_at:
            session.revoked_at = datetime.now(timezone.utc)
            db.commit()
    response.delete_cookie(key=SESSION_COOKIE, path="/", httponly=True,
                           secure=cookie_is_secure(), samesite=cookie_samesite())
    return {"message": "Signed out."}


def recipe_query():
    return select(Recipe).options(
        selectinload(Recipe.ingredients), selectinload(Recipe.steps), selectinload(Recipe.equipment)
    )


def recipe_data(recipes):
    return [{
        "id": r.id, "name": r.name, "category": r.category, "cuisine": r.cuisine,
        "source_name": r.source_name, "source_url": r.source_url, "youtube_url": r.youtube_url,
        "image_url": r.image_url,
        "prep_time_minutes": r.prep_time_minutes, "servings": r.servings,
        "servings_is_estimated": r.servings_is_estimated, "equipment_known": r.equipment_known,
        "calories_per_serving": r.calories_per_serving,
        "equipment_required": [e.name for e in r.equipment],
        "ingredients": [{"name": i.name, "is_staple": i.is_staple} for i in r.ingredients],
    } for r in recipes]


@app.get("/api/health")
def health():
    return {"status": "ok", "assistant": "ai" if os.getenv("OPENAI_API_KEY") else "catalog"}


@app.get("/")
def root():
    return {"status": "ok", "service": "CookAI API", "health": "/api/health"}


@app.get("/api/trial/status", response_model=TrialStatusOut)
def trial_status(request: Request, response: Response, db: Session = Depends(get_db),
                 user: User | None = Depends(get_optional_user)):
    if user:
        return {"trial_limit": TRIAL_SEARCH_LIMIT, "searches_remaining": None,
                "ai_help_remaining": None, "requires_account": False}
    trial = guest_trial_from_request(request, response, db)
    return {"trial_limit": TRIAL_SEARCH_LIMIT,
            "searches_remaining": max(0, TRIAL_SEARCH_LIMIT - trial.search_count),
            "ai_help_remaining": max(0, TRIAL_HELP_LIMIT - trial.help_count),
            "requires_account": trial.search_count >= TRIAL_SEARCH_LIMIT}


@app.get("/api/categories")
def categories(db: Session = Depends(get_db)):
    values = db.scalars(select(Recipe.category).distinct()).all()
    return sorted({value.strip().casefold() for value in values if value and value.strip()})


@app.get("/api/ingredients", response_model=list[str])
def ingredient_suggestions(q: str = Query(default="", max_length=80),
                           limit: int = Query(default=8, ge=1, le=20),
                           db: Session = Depends(get_db)):
    term = q.strip()
    if len(term) < 2:
        return []
    names = db.scalars(select(Ingredient.name).distinct().order_by(Ingredient.name)).all()
    needle = term.casefold()
    matching = [name for name in names if needle in name.casefold()]
    if len(matching) < limit:
        matching_norms = {normalize_ingredient(name) for name in matching}
        fuzzy = closest_known_ingredient(term, set(names))
        if fuzzy and fuzzy not in matching_norms:
            matching.extend(name for name in names if normalize_ingredient(name) == fuzzy)
    return matching[:limit]


@app.post("/api/recommendations", response_model=RecommendationSearchOut)
async def recommendations(body: RecommendationRequest, request: Request, response: Response,
                          db: Session = Depends(get_db), user: User | None = Depends(get_optional_user)):
    trial = None
    trial_remaining = None
    help_remaining = None
    if user:
        enforce_auth_rate_limit(db, "ai-search", user.id, 20, 60 * 60)
    else:
        trial = guest_trial_from_request(request, response, db)
        help_remaining = max(0, TRIAL_HELP_LIMIT - trial.help_count)
    recipes = db.scalars(recipe_query()).all()
    data = recipe_data(recipes)
    known_names = {ingredient.name for recipe in recipes for ingredient in recipe.ingredients}
    known_normalized = {normalize_ingredient(name) for name in known_names}
    search_ingredients = []
    corrections = []
    for ingredient in body.ingredients:
        normalized = normalize_ingredient(ingredient)
        corrected = closest_known_ingredient(ingredient, known_names) if normalized not in known_normalized else None
        if corrected:
            matching_name = next((name for name in sorted(known_names) if normalize_ingredient(name) == corrected), corrected)
            corrections.append({"entered": ingredient, "matched": matching_name})
            search_ingredients.append(matching_name)
        else:
            search_ingredients.append(ingredient)
    candidates = rank_recipes(data, search_ingredients, body.equipment_available, body.max_prep_time_minutes,
                              body.category, body.max_calories, limit=30,
                              allergens_to_avoid=body.allergens_to_avoid,
                              dietary_preferences=body.dietary_preferences)
    candidates = [item for item in candidates if item["match_percent"] > 0]
    if not candidates:
        known = known_normalized
        submitted = {normalize_ingredient(value) for value in search_ingredients if value.strip()}
        if submitted.isdisjoint(known):
            raise HTTPException(422, "No matching ingredients were found in our recipe catalog.")
        return {"recipes": [], "ai_used": False,
                "trial_remaining": max(0, TRIAL_SEARCH_LIMIT - trial.search_count) if trial else None,
                "trial_help_remaining": help_remaining, "corrected_ingredients": corrections}
    if trial:
        trial_remaining = consume_trial(db, trial, "search")
    ranked, ai_used = await ai_rank_candidates(candidates, search_ingredients, body.equipment_available,
                                                body.max_prep_time_minutes, body.category, body.max_calories,
                                                body.allergens_to_avoid, body.dietary_preferences)
    remember_trial_recipes(db, trial, [item["id"] for item in ranked])
    return {"recipes": ranked, "ai_used": ai_used, "trial_remaining": trial_remaining,
            "trial_help_remaining": help_remaining, "corrected_ingredients": corrections}


@app.get("/api/recipes", response_model=list[Recommendation])
def browse_recipes(
    request: Request,
    response: Response,
    q: str | None = Query(default=None, max_length=100),
    category: str | None = Query(default=None, max_length=40),
    max_prep_time_minutes: int | None = Query(default=None, ge=1, le=240),
    max_calories: int | None = Query(default=None, ge=50, le=5000),
    allergens_to_avoid: list[AllergenCode] = Query(default=[]),
    dietary_preferences: list[DietaryPreference] = Query(default=[]),
    sort_by: str = Query(default="time", pattern="^(match|time|calories|name)$"),
    limit: int = Query(default=100, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    user: User | None = Depends(get_optional_user),
):
    if not user:
        trial = guest_trial_from_request(request, response, db)
        if trial.search_count >= TRIAL_SEARCH_LIMIT:
            raise HTTPException(402, "Your free trial is used. Create an account to continue browsing recipes.")
    stmt = recipe_query()
    if category:
        valid_categories = {value.casefold() for value in db.scalars(select(Recipe.category).distinct()).all()}
        if category.casefold() not in valid_categories:
            raise HTTPException(422, "Choose a valid recipe category.")
        stmt = stmt.where(func.lower(func.trim(Recipe.category)) == category.strip().casefold())
    if q and q.strip():
        pattern = f"%{q.strip()}%"
        normalized = normalize_ingredient(q)
        patterns = {pattern, f"%{normalized}%"}
        stmt = stmt.where(or_(Recipe.name.ilike(pattern), Recipe.category.ilike(pattern),
                              *[Recipe.ingredients.any(Ingredient.name.ilike(value)) for value in patterns]))
    if max_prep_time_minutes is not None:
        stmt = stmt.where(Recipe.prep_time_minutes <= max_prep_time_minutes)
    if max_calories is not None:
        stmt = stmt.where(Recipe.calories_per_serving <= max_calories)
    recipes = db.scalars(stmt).all()
    favorite_ids = set()
    if user:
        favorite_ids = set(db.scalars(select(Favorite.recipe_id).where(Favorite.user_id == user.id)).all())
    result = rank_recipes(recipe_data(recipes), [], sort_by=sort_by, limit=None,
                          allergens_to_avoid=allergens_to_avoid, dietary_preferences=dietary_preferences)
    result = result[offset:offset + limit]
    return [{**item, "is_favorite": item["id"] in favorite_ids} for item in result]


@app.get("/api/recipes/{recipe_id}", response_model=RecipeOut)
def recipe(recipe_id: str, request: Request, response: Response, db: Session = Depends(get_db),
           user: User | None = Depends(get_optional_user)):
    trial = None if user else guest_trial_from_request(request, response, db)
    item = db.scalar(recipe_query().where(Recipe.id == recipe_id))
    if not item:
        raise HTTPException(404, "Recipe not found.")
    if trial:
        access = db.scalar(select(GuestTrialRecipe.id).where(
            GuestTrialRecipe.guest_token_hash == trial.token_hash,
            GuestTrialRecipe.recipe_id == recipe_id,
        ))
        if not access:
            if trial.search_count >= TRIAL_SEARCH_LIMIT:
                raise HTTPException(402, "Your free trial is used. Create an account to continue.")
            consume_trial(db, trial, "search")
            remember_trial_recipes(db, trial, [recipe_id])
    return {"id": item.id, "name": item.name, "category": item.category, "cuisine": item.cuisine,
        "source_name": item.source_name, "source_url": item.source_url, "youtube_url": item.youtube_url,
        "image_url": item.image_url,
        "prep_time_minutes": item.prep_time_minutes, "servings": item.servings,
        "servings_is_estimated": item.servings_is_estimated, "equipment_known": item.equipment_known,
        "calories_per_serving": item.calories_per_serving,
        "equipment_required": [e.name for e in item.equipment],
        "ingredients": item.ingredients, "steps": item.steps}


@app.post("/api/recipes/{recipe_id}/cooking-help", response_model=CookingHelpOut)
async def cooking_help(recipe_id: str, body: CookingHelpRequest, request: Request, response: Response,
                       db: Session = Depends(get_db), user: User | None = Depends(get_optional_user)):
    trial = None
    help_remaining = None
    if user:
        enforce_auth_rate_limit(db, "ai-help", user.id, 30, 60 * 60)
    else:
        trial = guest_trial_from_request(request, response, db)
    item = db.scalar(recipe_query().where(Recipe.id == recipe_id))
    if not item:
        raise HTTPException(404, "Recipe not found.")
    if body.step_number > len(item.steps):
        raise HTTPException(422, "That cooking step does not exist.")
    if trial:
        if trial.search_count >= TRIAL_SEARCH_LIMIT:
            require_recipe_in_trial(db, trial, recipe_id)
        help_remaining = consume_trial(db, trial, "help")
    step = item.steps[body.step_number - 1]
    answer = await ai_complete([
        {"role": "system", "content": f"You are CookAI's friendly beginner cooking guide. Answer questions about the selected recipe step or ingredient substitutions in simple language, always in {'natural, idiomatic Russian with correct grammar, cases, and agreement; proofread before replying' if body.language == 'ru' else 'clear natural English with correct grammar; proofread before replying'}, regardless of the question language. Use only the recipe, the listed ingredients, and the user's pantry items. For a substitution, suggest only a practical option that uses an item the user listed; label it as optional, mention likely taste or texture changes, and say when there is no good match. Never claim a swap is identical. Do not invent times, temperatures, or quantities. If food safety matters, give conservative advice. Keep the answer complete and concise. Use short paragraphs or bullets; do not use Markdown tables or raw Markdown markers."},
        {"role": "user", "content": json.dumps({"recipe": item.name, "step_number": body.step_number,
             "source_step": step.text,
             "ingredients": [{"name": ingredient.name, "quantity": ingredient.quantity} for ingredient in item.ingredients],
             "user_has": body.available_ingredients, "question": body.question}, ensure_ascii=False)},
    ], max_tokens=600)
    if answer:
        answer = clean_ai_answer(answer)
    ai_used = bool(answer)
    if not answer:
        russian = body.language == "ru"
        if "substitut" in body.question.lower() or "замен" in body.question.lower():
            answer = ("Сейчас подсказки ИИ недоступны, поэтому я не буду угадывать замену. Проверьте, подходит ли один из ваших продуктов по вкусу и способу приготовления. Если подходящего варианта нет, пропустите ингредиент только если рецепт это допускает, или выберите другое блюдо." if russian else
                      "AI swap suggestions are unavailable right now, so I will not guess at a replacement. Check whether one of your ingredients works with this recipe's flavor and cooking method; if not, leave it out only if the recipe allows it, or choose another recipe.")
        else:
            answer = ("Посмотрите инструкцию этого шага на экране и выполняйте её по частям. Если действие кажется непонятным, уточните его перед тем, как продолжить." if russian else
                      f"For this step, the recipe says: {step.text} If anything is unclear, break the task into smaller actions and check each one before moving on.")
    return {"answer": answer[:2000], "ai_used": ai_used, "trial_help_remaining": help_remaining}


@app.get("/api/favorites", response_model=list[Recommendation])
def list_favorites(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    recipes = db.scalars(recipe_query().join(Favorite).where(Favorite.user_id == user.id)).all()
    return [{**item, "match_percent": 100, "available_ingredients": [], "missing_ingredients": [],
             "is_favorite": True} for item in recipe_data(recipes)]


@app.post("/api/favorites", status_code=201)
def add_favorite(body: FavoriteRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not db.get(Recipe, body.recipe_id):
        raise HTTPException(404, "Recipe not found.")
    existing = db.scalar(select(Favorite).where(Favorite.user_id == user.id, Favorite.recipe_id == body.recipe_id))
    if existing:
        return {"saved": True, "recipe_id": body.recipe_id}
    db.add(Favorite(user_id=user.id, recipe_id=body.recipe_id))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
    return {"saved": True, "recipe_id": body.recipe_id}


@app.delete("/api/favorites/{recipe_id}")
def remove_favorite(recipe_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    favorite = db.scalar(select(Favorite).where(Favorite.user_id == user.id, Favorite.recipe_id == recipe_id))
    if favorite:
        db.delete(favorite)
        db.commit()
    return {"saved": False, "recipe_id": recipe_id}


def shopping_list_data(db: Session, user_id: str):
    items = db.scalars(select(ShoppingListItem).where(ShoppingListItem.user_id == user_id)
                       .order_by(ShoppingListItem.position, ShoppingListItem.id)).all()
    return [{"id": item.id, "name": item.name, "quantity": item.quantity, "checked": item.checked}
            for item in items]


@app.get("/api/shopping-list", response_model=list[ShoppingListItemOut])
def get_shopping_list(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return shopping_list_data(db, user.id)


@app.put("/api/shopping-list", response_model=list[ShoppingListItemOut])
def replace_shopping_list(body: ShoppingListReplace, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db.execute(delete(ShoppingListItem).where(ShoppingListItem.user_id == user.id))
    seen = set()
    for position, item in enumerate(body.items):
        normalized_name = " ".join(item.name.casefold().split())
        if normalized_name in seen:
            continue
        seen.add(normalized_name)
        db.add(ShoppingListItem(user_id=user.id, name=item.name, normalized_name=normalized_name,
                                quantity=item.quantity, checked=item.checked, position=position))
    db.commit()
    return shopping_list_data(db, user.id)


@app.post("/api/shopping-list/items", response_model=list[ShoppingListItemOut])
def add_shopping_list_items(body: ShoppingListAdd, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    existing = db.scalars(select(ShoppingListItem).where(ShoppingListItem.user_id == user.id)
                          .order_by(ShoppingListItem.position, ShoppingListItem.id)).all()
    names = {item.normalized_name for item in existing}
    for position, item in enumerate(body.items, start=len(existing)):
        normalized_name = " ".join(item.name.casefold().split())
        if normalized_name in names:
            continue
        if len(names) >= 200:
            raise HTTPException(422, "Shopping list can contain at most 200 items.")
        names.add(normalized_name)
        db.add(ShoppingListItem(user_id=user.id, name=item.name, normalized_name=normalized_name,
                                quantity=item.quantity, checked=item.checked, position=position))
    db.commit()
    return shopping_list_data(db, user.id)


@app.get("/api/history", response_model=list[CookingHistoryOut])
def cooking_history(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.execute(select(CookingHistory, Recipe).join(Recipe, Recipe.id == CookingHistory.recipe_id)
                      .where(CookingHistory.user_id == user.id)
                      .order_by(CookingHistory.cooked_at.desc()).limit(100)).all()
    return [{"id": history.id, "recipe_id": recipe.id, "recipe_name": recipe.name,
             "category": recipe.category, "image_url": recipe.image_url,
             "youtube_url": recipe.youtube_url, "source_url": recipe.source_url,
             "prep_time_minutes": recipe.prep_time_minutes,
             "calories_per_serving": recipe.calories_per_serving,
             "cooked_at": history.cooked_at} for history, recipe in rows]


@app.post("/api/feedback", response_model=FeedbackOut)
def feedback(body: FeedbackRequest, request: Request, response: Response,
             db: Session = Depends(get_db), user: User | None = Depends(get_optional_user)):
    prior = db.scalar(select(Feedback).where(Feedback.attempt_id == body.attempt_id))
    if prior:
        record_cooking_history(prior, request, response, user, db)
        return prior
    if not db.get(Recipe, body.recipe_id):
        raise HTTPException(404, "Recipe not found.")
    item = Feedback(**body.model_dump())
    db.add(item)
    try:
        db.commit()
        db.refresh(item)
        record_cooking_history(item, request, response, user, db)
    except IntegrityError:
        db.rollback()
        prior = db.scalar(select(Feedback).where(Feedback.attempt_id == body.attempt_id))
        if prior is not None:
            return prior
        raise
    return item


def catalog_reply(message: str, ingredients: list[str], recipes: list[dict], language: str = "en") -> AssistantResponse:
    russian = language == "ru"
    russian_recipe_names = {
        "chicken-rice": "Курица с рисом", "tomato-chicken-rice": "Рис с курицей и томатами",
        "chicken-veg-stir-fry": "Курица с овощами на сковороде", "cheesy-scramble": "Яичница-скрэмбл с томатами и сыром",
        "potato-egg-hash": "Картофель с яйцом", "garlic-cheese-pasta": "Сливочная паста с чесноком и сыром",
        "tomato-egg-rice": "Рис с томатами и яйцом", "potato-cheese-bake": "Картофельная запеканка с сыром",
        "chicken-pasta": "Паста с курицей в одной сковороде", "garlic-fried-rice": "Жареный рис с чесноком и яйцом",
        "cheese-potato-patties": "Картофельные котлеты с сыром", "tomato-cheese-pasta": "Паста с томатами и сыром",
    }
    if recipes:
        cards = recipes[:3]
        def recipe_details(recipe: dict) -> str:
            minutes = recipe["prep_time_minutes"]
            calories = recipe["calories_per_serving"]
            time_text = f"{minutes} {'мин' if russian else 'min'}" if minutes is not None else ("время не указано" if russian else "time not provided")
            calorie_text = (f"около {calories} ккал на порцию" if russian else f"about {calories} kcal per serving") if calories is not None else ("калорийность не указана" if russian else "nutrition not provided")
            name = russian_recipe_names.get(recipe["id"], recipe["name"]) if russian else recipe["name"]
            return f"{name} ({time_text}, {calorie_text})"

        names = ", ".join(recipe_details(recipe) for recipe in cards)
        reply = (f"По вашим продуктам подойдут: {names}. Откройте каталог, чтобы посмотреть состав и шаги приготовления." if russian
                 else f"Based on your ingredients, these recipes could work: {names}. Open a recipe to see its ingredients and cooking steps.")
        return AssistantResponse(reply=reply, mode="catalog", recipe_ids=[r["id"] for r in cards])
    if ingredients:
        reply = (f"Пока не нашёл рецепт по списку «{', '.join(ingredients[:8])}». Попробуйте добавить ещё один продукт или выбрать категорию в каталоге." if russian
                 else f"I couldn't find a recipe for {', '.join(ingredients[:8])}. Try adding another ingredient or choosing a category in the recipe catalog.")
        return AssistantResponse(reply=reply, mode="catalog")
    reply = ("Я помогу подобрать блюдо, оценить время и калорийность. Напишите, какие продукты у вас есть, сколько времени есть на готовку и что хочется приготовить." if russian
             else "I can help find a dish and check cooking times or calories. Tell me which ingredients you have, how much time you have, or what you would like to cook.")
    return AssistantResponse(reply=reply, mode="catalog")


@app.post("/api/assistant", response_model=AssistantResponse)
async def assistant(body: AssistantRequest, request: Request, response: Response, db: Session = Depends(get_db),
                    user: User | None = Depends(get_optional_user)):
    trial = None
    trial_remaining = None
    if user:
        enforce_auth_rate_limit(db, "ai-chat", user.id, 20, 60 * 60)
    else:
        trial = guest_trial_from_request(request, response, db)
        trial_remaining = consume_trial(db, trial, "search")
    data = recipe_data(db.scalars(recipe_query()).all())
    ranked = rank_recipes(data, body.ingredients, category=body.category, max_prep_time_minutes=body.max_prep_time_minutes,
                          allergens_to_avoid=body.allergens_to_avoid, dietary_preferences=body.dietary_preferences)
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        result = catalog_reply(body.message, body.ingredients, ranked, body.language)
        result.trial_remaining = trial_remaining
        remember_trial_recipes(db, trial, result.recipe_ids)
        return result
    catalog = [{"id": r["id"], "name": r["name"], "category": r["category"],
                "minutes": r["prep_time_minutes"], "calories_per_serving": r["calories_per_serving"],
                "ingredients": [i["name"] for i in r["ingredients"] if not i["is_staple"]],
                "equipment": r["equipment_required"]} for r in ranked[:12]]
    messages = [
        {"role": "system", "content": f"You are CookAI, a warm cooking assistant. Reply in {'natural, idiomatic Russian with correct grammar and cases; proofread before replying' if body.language == 'ru' else 'clear natural English with correct grammar; proofread before replying'}, regardless of the language used in the question. Use only the supplied recipe catalog for recipe facts. Use natural localized dish names instead of literal translations or awkward transliterations. Never invent nutrition facts, preparation times, quantities, or equipment. Calories are approximate when supplied; if a field is null, say that the source did not provide it. Give beginner-friendly practical answers and note food-safety concerns. If the catalog has no suitable option, say so."},
        {"role": "user", "content": f"Recipe catalog: {catalog}\nAvailable ingredients: {body.ingredients}\nTime limit: {body.max_prep_time_minutes}\nCategory: {body.category}\nAvoid allergens: {body.allergens_to_avoid}\nDietary preferences: {body.dietary_preferences}\nQuestion: {body.message}"},
    ]
    reply = await ai_complete(messages, max_tokens=500)
    if reply:
        result = AssistantResponse(reply=clean_ai_answer(reply)[:3000], mode="ai", recipe_ids=[r["id"] for r in ranked[:3]],
                                   trial_remaining=trial_remaining)
        remember_trial_recipes(db, trial, result.recipe_ids)
        return result
    else:
        fallback = catalog_reply(body.message, body.ingredients, ranked, body.language)
        fallback.reply = ("AI-помощник сейчас недоступен. " if body.language == "ru"
                         else "The AI assistant is temporarily unavailable. ") + fallback.reply
        fallback.trial_remaining = trial_remaining
        remember_trial_recipes(db, trial, fallback.recipe_ids)
        return fallback
