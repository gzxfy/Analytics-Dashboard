from fastapi import APIRouter, Depends, Query, Request, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
import time, os, hmac, hashlib
from sqlalchemy.dialects.postgresql import insert
from backend.services.ingestion import save_event
from backend.models.db import get_session
from backend.models.models import Event, QuizEvent
from backend.models.schemas import EventCreate, EventRead, QuizEventCreate
from pydantic import ValidationError

SECRET_KEY = os.environ["WEBHOOK_SECRET"]
router = APIRouter()


@router.post("/events")
async def recieve_events(event: EventCreate, session: AsyncSession = Depends(get_session),):
    
    request_data = event.model_dump()

    # Demo events and HTTP events share the same commit-and-count behavior.
    await save_event(session, request_data)

    return {"status": "success", "event": request_data}

@router.get("/events")
async def list_events(
    session: AsyncSession = Depends(get_session),
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
):
    result = await session.execute(
        select(Event).order_by(Event.id).limit(limit).offset(offset)
    )

    database_events = result.scalars().all()
    return {"events": [
        EventRead.model_validate(event).model_dump()
        for event in database_events
    ]}

@router.post("/webhooks/study-events")
async def receive_study_event(request: Request, session: AsyncSession = Depends(get_session)):
    # raw bytes of the body
    body_bytes = await request.body()

    # read the headers
    timestamp = request.headers.get("X-Webhook-Timestamp")
    signature = request.headers.get("X-Webhook-Signature")

    if timestamp is None or signature is None:
        raise HTTPException(status_code=401, detail="Missing required headers")
    try:
        timestamp = int(timestamp)
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid timestamp")
    # reject the old or future requests: Replay protection
    if abs(time.time() - int(timestamp)) > 300:
        raise HTTPException(status_code=401, detail="Timestamp is too old")

    # recompute fingerprint
    message = f"{timestamp}.".encode() + body_bytes
    expected = "sha256=" + hmac.new(SECRET_KEY.encode(), message, hashlib.sha256).hexdigest()

    # compare signature
    if not hmac.compare_digest(signature, expected):
        raise HTTPException(status_code=401, detail="Invalid signature")

    try:
        event = QuizEventCreate.model_validate_json(body_bytes)
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=e.errors())
    
    # prepare the insert statement
    statement = (
        insert(QuizEvent)
        .values(**event.model_dump())
        .on_conflict_do_nothing(index_elements=["event_id"])
        .returning(QuizEvent.event_id)
    )
    inserted_id = (await session.execute(statement)).scalar_one_or_none()
    await session.commit()

    if inserted_id is None:
        return {"message": "already exists", "event_id": event.event_id}
    
    return {"message": "webhook received", "event_id": inserted_id}
