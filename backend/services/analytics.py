from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from backend.models.models import Event, QuizEvent

async def get_total_events(session: AsyncSession, platform: str | None = None) -> int:
    # Describe, Execute, and Extract 
    statement = select(func.count()).select_from(Event)
    if platform is not None:
        statement = statement.where(Event.platform == platform)
    result = await session.execute(statement)
    return result.scalar_one()

async def get_topic_count(session: AsyncSession, platform: str | None = None) -> dict[str, int]:
    statement = select(Event.topic, func.count()).select_from(Event).group_by(Event.topic)
    if platform is not None:
        statement = statement.where(Event.platform == platform)
    result = await session.execute(statement)
    return {topic: count for topic, count in result.fetchall()}

async def get_platform_count(session: AsyncSession, platform: str | None = None) -> dict[str, int]:
    statement = select(Event.platform, func.count()).select_from(Event).group_by(Event.platform)
    if platform is not None:
        statement = statement.where(Event.platform == platform)
    result = await session.execute(statement)
    return {platform: count for platform, count in result.fetchall()}

async def get_sentiment_count(session: AsyncSession, platform: str | None = None) -> dict[str, int]:
    statement = select(Event.sentiment, func.count()).select_from(Event).group_by(Event.sentiment)
    if platform is not None:
        statement = statement.where(Event.platform == platform)
    result = await session.execute(statement)
    return {sentiment: count for sentiment, count in result.fetchall()}

async def get_persistent_analytics(session: AsyncSession, platform: str | None = None) -> dict[str, int | dict[str, int]]:
    total_events = await get_total_events(session, platform=platform)
    topic_counts = await get_topic_count(session, platform=platform)
    platform_counts = await get_platform_count(session, platform=platform)
    sentiment_counts = await get_sentiment_count(session, platform=platform)

    return {
        "total_events": total_events,
        "topic_counts": topic_counts,
        "platform_counts": platform_counts,
        "sentiment_counts": sentiment_counts,
    }

# QuizEvent Analytics
async def get_average_score(session: AsyncSession) -> float | None:
    statement = select(func.avg(QuizEvent.score))
    result = await session.execute(statement)
    average = result.scalar_one()           # None when the table is empty
    return round(average, 2) if average is not None else None

async def get_user_progress(session: AsyncSession) -> list[dict]:
    statement = select(QuizEvent.user_id, QuizEvent.score).order_by(QuizEvent.user_id, QuizEvent.completed_at)
    result = await session.execute(statement)

    scores_by_user: dict[int, list[float]] = {}
    for user_id, score in result.fetchall():
        scores_by_user.setdefault(user_id, []).append(score) 

    return [
        {
            "user_id": user_id,
            "first": scores[0],
            "latest": scores[-1],
            "count": len(scores),
            "average": round(sum(scores) / len(scores), 2),
            "improvement": scores[-1] - scores[0],
        }
        for user_id, scores in scores_by_user.items()
    ]