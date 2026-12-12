from hashlib import sha256
from time import monotonic
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, ConfigDict, UUID4
from sqlalchemy import text
from sqlalchemy.orm import Session

from .db import get_db

router = APIRouter()
_next_cleanup = 0.0


class Activity(BaseModel):
    model_config = ConfigDict(extra="forbid")
    browser: UUID4
    variant: Literal["A", "B", "-"]
    action: Literal["view", "heartbeat", "search", "ai"]


# One row per browser, version and hour. Concurrent tabs share the same browser.
_RECORD = text("""
    INSERT INTO visitor_activity AS a
        (hour, browser_hash, variant, last_seen, views, searches, ai_requests)
    VALUES (date_trunc('hour', now()), :browser, :variant, now(), :views, :searches, :ai)
    ON CONFLICT (hour, browser_hash, variant) DO UPDATE SET
        last_seen = greatest(a.last_seen, excluded.last_seen),
        views = a.views + excluded.views,
        searches = a.searches + excluded.searches,
        ai_requests = a.ai_requests + excluded.ai_requests
    WHERE excluded.views + excluded.searches + excluded.ai_requests > 0
       OR a.last_seen < now() - interval '20 seconds'
""")


@router.post("/api/activity", status_code=204, include_in_schema=False)
def record_activity(body: Activity, request: Request, db: Session = Depends(get_db)):
    global _next_cleanup
    if request.headers.get("origin") != "https://cook-ai-theta.vercel.app":
        raise HTTPException(403, "Unknown site")
    db.execute(_RECORD, {
        "browser": sha256(body.browser.bytes).hexdigest(),
        "variant": body.variant,
        "views": int(body.action == "view"),
        "searches": int(body.action == "search"),
        "ai": int(body.action == "ai"),
    })
    now = monotonic()
    cleanup = now >= _next_cleanup
    if cleanup:
        db.execute(text("DELETE FROM visitor_activity WHERE hour < now() - interval '8 days'"))
    db.commit()
    if cleanup:
        _next_cleanup = now + 3600
