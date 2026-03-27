from scraper.sources import fetch_all_sources
from database.database import AsyncSessionLocal
from database.repository import save_headlines
import asyncio

async def scrape_and_store():
    headlines = await fetch_all_sources()
    if not headlines:
        return []
    
    async with AsyncSessionLocal() as session:
        new_headlines = await save_headlines(session, headlines)
        return new_headlines
