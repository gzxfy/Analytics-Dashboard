from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, AwareDatetime
from typing import Annotated, Literal

PositiveInt = Annotated[int, Field(ge=1, le=2**31 - 1)]

class EventCreate(BaseModel):
    platform: str = Field(max_length=50)
    topic: str = Field(max_length=50)
    sentiment: str = Field(max_length=50)


class EventRead(EventCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime


class QuizEventCreate(BaseModel):
    event_id: PositiveInt
    event_type: Literal["quiz_completed"]
    user_id: PositiveInt
    quiz_id: PositiveInt | None = None
    attempt_number: PositiveInt
    attempt_id: PositiveInt
    score: float = Field(ge=0, allow_inf_nan=False, le=100)
    completed_at: AwareDatetime