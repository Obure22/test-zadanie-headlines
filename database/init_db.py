from sqlalchemy.ext.asyncio import create_async_engine
from core.config import settings
from database.database import Base
from database.models import *

async def init_models():
    engine = create_async_engine(settings.DATABASE_URL, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await engine.dispose()
