import asyncio
import logging
import sys
from aiogram import Bot, Dispatcher
from core.config import settings
from bot.middlewares import DbSessionMiddleware
from bot.handlers import router
from core.tasks import setup_scheduler
from database.init_db import init_models

async def main():
    await init_models()
    
    if settings.BOT_TOKEN == "DEFAULT_TOKEN":
        print("Please set your BOT_TOKEN in .env or environment variable!")
        return

    bot = Bot(token=settings.BOT_TOKEN)
    dp = Dispatcher()
    
 
    dp.message.middleware(DbSessionMiddleware())
    dp.callback_query.middleware(DbSessionMiddleware())
    
   
    dp.include_router(router)
    
    
    setup_scheduler(bot)
    
    print("Starting bot...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)
    asyncio.run(main())
