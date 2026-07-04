from collections import defaultdict
from typing import List, Optional

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["POST", "OPTIONS"],
    allow_headers=["*"],
)

API_KEY = "ak_tg0h7xl94nn11odlawwyh1sp"
EMAIL = "26ds1000040@ds.study.iitm.ac.in"


class Event(BaseModel):
    user: str
    amount: float
    ts: Optional[int] = None


class AnalyticsRequest(BaseModel):
    events: List[Event]


@app.post("/analytics")
async def analytics(
    body: AnalyticsRequest,
    x_api_key: Optional[str] = Header(default=None, alias="X-API-Key"),
):
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="invalid or missing API key")

    events = body.events
    total_events = len(events)
    unique_users = len({e.user for e in events})

    positive_totals = defaultdict(float)
    revenue = 0.0
    for e in events:
        if e.amount > 0:
            revenue += e.amount
            positive_totals[e.user] += e.amount

    top_user = None
    if positive_totals:
        top_user = max(positive_totals.items(), key=lambda kv: kv[1])[0]

    return {
        "email": EMAIL,
        "total_events": total_events,
        "unique_users": unique_users,
        "revenue": revenue,
        "top_user": top_user,
    }


@app.get("/")
async def root():
    return {"status": "ok", "service": "analytics-api"}
