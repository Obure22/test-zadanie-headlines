from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import update
from database.models import User, Headline, Subscription
import datetime

async def get_user(session: AsyncSession, user_id: int):
    result = await session.execute(select(User).where(User.id == user_id))
    return result.scalars().first()

async def create_user(session: AsyncSession, user_id: int, username: str):
    user = User(id=user_id, username=username)
    session.add(user)
    await session.commit()
    return user

async def save_headlines(session: AsyncSession, headlines_data: list[dict]):
    new_headlines = []
    for hd in headlines_data:
        result = await session.execute(select(Headline).where(Headline.link == hd["link"]))
        if not result.scalars().first():
            headline = Headline(source=hd["source"], title=hd["title"], link=hd["link"])
            session.add(headline)
            new_headlines.append(headline)
    if new_headlines:
        await session.commit()
    return new_headlines

async def get_recent_headlines(session: AsyncSession, source: str, limit: int = 5):
    query = select(Headline).order_by(Headline.published_at.desc())
    if source and source != "all":
        query = query.where(Headline.source == source)
    query = query.limit(limit)
    result = await session.execute(query)
    return result.scalars().all()

async def get_subscriptions(session: AsyncSession, user_id: int):
    result = await session.execute(select(Subscription).where(Subscription.user_id == user_id, Subscription.is_active == True))
    return result.scalars().all()

async def toggle_subscription(session: AsyncSession, user_id: int, source: str, active: bool):
    result = await session.execute(select(Subscription).where(Subscription.user_id == user_id, Subscription.source == source))
    sub = result.scalars().first()
    if sub:
        sub.is_active = active
    else:
        sub = Subscription(user_id=user_id, source=source, is_active=active)
        session.add(sub)
    await session.commit()
    return sub

async def get_all_active_subscriptions(session: AsyncSession):
    result = await session.execute(select(Subscription).where(Subscription.is_active == True))
    return result.scalars().all()
    
async def update_user_settings(session: AsyncSession, user_id: int, default_source: str = None, headlines_count: int = None):
    user = await get_user(session, user_id)
    if not user:
        return None
    if default_source:
        user.default_source = default_source
    if headlines_count:
        user.headlines_count = headlines_count
    await session.commit()
    return user
