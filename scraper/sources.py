import aiohttp
import xml.etree.ElementTree as ET
import asyncio
import random

async def fetch_kommersant():
    url = "https://www.kommersant.ru/rss/news.xml"
    headlines = []
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=10) as response:
                if response.status == 200:
                    text = await response.text()
                    root = ET.fromstring(text)
                    for item in root.findall(".//item")[:15]:
                        title = item.find("title")
                        link = item.find("link")
                        if title is not None and link is not None:
                            headlines.append({
                                "source": "kommersant.ru",
                                "title": title.text,
                                "link": link.text
                            })
    except Exception as e:
        print(f"Error fetching Kommersant: {e}")
    return headlines

async def fetch_lenta():
    url = "https://lenta.ru/rss/news"
    headlines = []
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=10) as response:
                if response.status == 200:
                    text = await response.text()
                    root = ET.fromstring(text)
                    for item in root.findall(".//item")[:15]:
                        title = item.find("title")
                        link = item.find("link")
                        if title is not None and link is not None:
                            headlines.append({
                                "source": "lenta.ru",
                                "title": title.text,
                                "link": link.text
                            })
    except Exception as e:
        print(f"Error fetching Lenta: {e}")
    return headlines

async def fetch_rbc():
    url = "https://rssexport.rbc.ru/rbcnews/news/30/full.rss"
    headlines = []
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=10) as response:
                if response.status == 200:
                    text = await response.text()
                    root = ET.fromstring(text)
                    for item in root.findall(".//item")[:15]:
                        title = item.find("title")
                        link = item.find("link")
                        if title is not None and link is not None:
                            headlines.append({
                                "source": "rbc.ru",
                                "title": title.text,
                                "link": link.text
                            })
    except Exception as e:
        print(f"Error fetching RBC: {e}")
    return headlines

async def fetch_all_sources():
    results = await asyncio.gather(
        fetch_kommersant(),
        fetch_lenta(),
        fetch_rbc(),
        return_exceptions=True
    )
    all_headlines = []
    for r in results:
        if isinstance(r, list):
            all_headlines.extend(r)
    random.shuffle(all_headlines)
    return all_headlines
