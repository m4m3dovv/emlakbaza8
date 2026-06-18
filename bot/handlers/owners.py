from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from sqlalchemy import select
from database.connection import async_session
from services.owner import OwnerService
from models.owner import Owner
from models.property import Property

router = Router()

@router.message(F.text == "📋 Sahiblər")
async def show_owners(message: Message):
    async with async_session() as db:
        owners = await OwnerService.get_all_owners(db)
        text = "📋 Sahiblər:\n\n"
        kb = []
        for owner in owners[:15]:
            text += f"👤 {owner.full_name} • {owner.primary_phone}\n"
            kb.append([InlineKeyboardButton(text=owner.full_name[:30], callback_data=f"owner_{owner.id}")])
        
        await message.answer(text, reply_markup=InlineKeyboardMarkup(inline_keyboard=kb))

@router.callback_query(F.data.startswith("owner_"))
async def owner_detail(callback: CallbackQuery):
    owner_id = int(callback.data.split("_")[1])
    async with async_session() as db:
        owner = await db.get(Owner, owner_id)
        props = await db.execute(select(Property).where(Property.owner_id == owner_id))
        props_list = props.scalars().all()
        
        text = f"👤 {owner.full_name}\n📞 {owner.primary_phone}\n📦 {len(props_list)} əmlak"
        await callback.message.answer(text)
        await callback.answer()
