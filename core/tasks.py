import datetime
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from aiogram import Bot
from scraper.engine import asyncio, scrape_and_store
from database.database import AsyncSessionLocal
from database.repository import get_all_active_subscriptions

async def background_task(bot: Bot):

    new_headlines = await scrape_and_store()
    if not new_headlines:
        return
        

    by_source = {}
    for hl in new_headlines:
        if hl.source not in by_source:
            by_source[hl.source] = []
        by_source[hl.source].append(hl)
        
    
    async with AsyncSessionLocal() as session:
        subs = await get_all_active_subscriptions(session)
        
    for sub in subs:
        messages_to_send = []
        if sub.source == "all":
            for hl in new_headlines:
                messages_to_send.append(f"• {hl.title} ([{hl.source}]({hl.link}))")
        else:
            if sub.source in by_source:
                for hl in by_source[sub.source]:
                    messages_to_send.append(f"• {hl.title} ([{hl.source}]({hl.link}))")
                    
        if messages_to_send:
            text = "**Свежие новости по вашим подпискам!**\n\n" + "\n".join(messages_to_send)
            try:
                await bot.send_message(sub.user_id, text, parse_mode="Markdown", disable_web_page_preview=True)
            except Exception as e:
                print("Failed to send update to user:", sub.user_id, "Error:", e)

def setup_scheduler(bot: Bot):
    scheduler = AsyncIOScheduler()
    
    scheduler.add_job(background_task, 'interval', minutes=30, args=[bot], next_run_time=datetime.datetime.now())
    scheduler.start()
    return scheduler
