from typing import Callable, Dict, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import Message
from database.database import AsyncSessionLocal
from database.repository import create_user, get_user

class DbSessionMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message,
        data: Dict[str, Any],
    ) -> Any:
        async with AsyncSessionLocal() as session:
            data["session"] = session
            
        
            user = event.from_user
            if user:
                db_user = await get_user(session, user.id)
                if not db_user:
                    db_user = await create_user(session, user.id, user.username)
                data["db_user"] = db_user
            
            return await handler(event, data)
