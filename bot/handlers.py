from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from database.repository import get_recent_headlines, get_subscriptions, toggle_subscription, get_all_active_subscriptions, update_user_settings
from database.models import User
from scraper.engine import scrape_and_store

router = Router()

@router.message(CommandStart())
async def cmd_start(message: Message, db_user: User):
    text = (
        "Добро пожаловать в Агрегатор Новостей!\n\n"
        "Доступные команды:\n"
        "/news - Получить последние новости\n"
        "/settings - Настройки источников и количества\n"
        "/subscriptions - Управление авто-рассылкой новостей"
    )
    await message.answer(text)

@router.message(Command("news"))
async def cmd_news(message: Message, db_user: User, session):
   
    source = db_user.default_source
    limit = db_user.headlines_count
    
    
    headlines = await get_recent_headlines(session, source, limit)
    if not headlines:
        await message.answer("Сейчас свежих новостей нет. Попробуйте позже!")
        return
        
    response = "**Последние новости**\n\n"
    for hl in headlines:
       
        response += f"• {hl.title} ([{hl.source}]({hl.link}))\n"
        
    await message.answer(response, disable_web_page_preview=True, parse_mode="Markdown")

@router.message(Command("settings"))
async def cmd_settings(message: Message, db_user: User):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Источник: Все", callback_data="set_all")],
        [InlineKeyboardButton(text="Коммерсантъ", callback_data="set_kommersant.ru")],
        [InlineKeyboardButton(text="Лента.ру", callback_data="set_lenta.ru")],
        [InlineKeyboardButton(text="РБК", callback_data="set_rbc.ru")],
        [
            InlineKeyboardButton(text="3", callback_data="count_3"),
            InlineKeyboardButton(text="5", callback_data="count_5"),
            InlineKeyboardButton(text="10", callback_data="count_10")
        ]
    ])
    await message.answer(
        f"Ваши настройки\n"
        f"Источник по умолчанию: {db_user.default_source}\n"
        f"Количество новостей: {db_user.headlines_count}\n\n"
        f"Нажмите кнопку ниже для изменения:", 
        reply_markup=kb
    )

@router.callback_query(F.data.startswith("set_"))
async def handle_set_source(callback_query: CallbackQuery, session, db_user: User):
    new_source = callback_query.data.replace("set_", "")
    await update_user_settings(session, db_user.id, default_source=new_source)
    await callback_query.message.edit_text(f"Источник по умолчанию изменен на: {new_source}")
    await callback_query.answer()

@router.callback_query(F.data.startswith("count_"))
async def handle_set_count(callback_query: CallbackQuery, session, db_user: User):
    new_count = int(callback_query.data.replace("count_", ""))
    await update_user_settings(session, db_user.id, headlines_count=new_count)
    await callback_query.message.edit_text(f"Количество новостей изменено на: {new_count}")
    await callback_query.answer()

@router.message(Command("subscriptions"))
async def cmd_subscriptions(message: Message, db_user: User, session):
    subs = await get_subscriptions(session, db_user.id)
    active_sources = [sub.source for sub in subs]
    
    def get_btn(label, source):
        status = "✅" if source in active_sources else "❌"
        return InlineKeyboardButton(text=f"{status} {label}", callback_data=f"sub_{source}")
        
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [get_btn("Все источники", "all")],
        [get_btn("Коммерсантъ", "kommersant.ru")],
        [get_btn("Лента.ру", "lenta.ru")],
        [get_btn("РБК", "rbc.ru")]
    ])
    await message.answer("Управление подписками на фоновую рассылку:", reply_markup=kb)

@router.callback_query(F.data.startswith("sub_"))
async def handle_sub_toggle(callback_query: CallbackQuery, session, db_user: User):
    source = callback_query.data.replace("sub_", "")
    subs = await get_subscriptions(session, db_user.id)
    active_sources = [s.source for s in subs]
    
    new_status = not (source in active_sources)
    await toggle_subscription(session, db_user.id, source, new_status)
    
    
    subs = await get_subscriptions(session, db_user.id)
    active_sources = [s.source for s in subs]
    def get_btn(label, src):
        status = "✅" if src in active_sources else "❌"
        return InlineKeyboardButton(text=f"{status} {label}", callback_data=f"sub_{src}")
        
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [get_btn("Все источники", "all")],
        [get_btn("Коммерсантъ", "kommersant.ru")],
        [get_btn("Лента.ру", "lenta.ru")],
        [get_btn("РБК", "rbc.ru")]
    ])
    
    await callback_query.message.edit_reply_markup(reply_markup=kb)
    await callback_query.answer("Подписки обновлены!")
