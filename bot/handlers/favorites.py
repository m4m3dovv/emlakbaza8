from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from database.connection import async_session
from services.search import SearchService
from models.property import Property
from sqlalchemy import select

router = Router()

@router.message(F.text.regexp(r"^/favorites$"))
async def show_favorites(message: Message):
    # For now, use a simple demo: show user's featured
    async with async_session() as db:
        result = await db.execute(
            select(Property).where(
                Property.user_id == message.from_user.id,
                Property.is_featured == True
            ).limit(15)
        )
        props = result.scalars().all()
        
        if not props:
            await message.answer("⭐ Seçilmiş əmlak yoxdur.\nƏmlak detallarında ⭐ düyməsindən əlavə edin.")
            return
        
        text = "⭐ <b>Seçilmişləriniz</b>\n\n"
        for p in props:
            text += f"#{p.id} • {p.qiymet:,.0f} AZN • {p.rayon}\n"
        
        await message.answer(text)

@router.callback_query(F.data.startswith("fav_"))
async def toggle_favorite(callback: CallbackQuery):
    prop_id = int(callback.data.split("_")[1])
    # TODO: Implement add/remove favorite using Favorite model
    await callback.answer("⭐ Seçilmişlərə əlavə edildi (demo)")
