from aiogram import Router, F
from aiogram.types import Message
from database.connection import async_session
from services.stats import StatsService

router = Router()

@router.message(F.text == "📊 Statistikalar")
async def show_stats(message: Message):
    async with async_session() as db:
        stats_data = await StatsService.get_user_stats(db, message.from_user.id)
        
        text = (
            "📊 <b>Sizin Statistikalarınız</b>\n\n"
            f"✅ Aktiv elanlar: <b>{stats_data['active']}</b>\n"
            f"💰 Satılmış elanlar: <b>{stats_data['sold']}</b>\n"
            f"🏠 İcarəyə verilmiş: <b>{stats_data['rented']}</b>\n\n"
            f"💵 Ümumi portfel dəyəri: <b>{stats_data['total_value']:,.0f} AZN</b>\n"
        )
        await message.answer(text)
