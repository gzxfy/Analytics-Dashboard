from datetime import datetime

from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column

from backend.models.db import Base

class Event(Base):
    __tablename__ = "events"

    id: Mapped[int] = mapped_column(primary_key=True)
    platform: Mapped[str] = mapped_column(String(50), nullable=False)
    topic: Mapped[str] = mapped_column(String(50), nullable=False)
    sentiment: Mapped[str] = mapped_column(String(50), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )


class QuizEvent(Base):
    __tablename__ = "quiz_completed_events"

    event_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=False)
    event_type: Mapped[str] = mapped_column()
    user_id: Mapped[int] = mapped_column(nullable=False)
    quiz_id: Mapped[int | None] = mapped_column()
    attempt_number: Mapped[int] = mapped_column()
    attempt_id: Mapped[int | None] = mapped_column()
    score: Mapped[float] = mapped_column()
    completed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)