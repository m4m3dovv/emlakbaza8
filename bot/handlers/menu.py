from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from bot.keyboards.main_menu import main_menu_keyboard
from bot.keyboards.property_types import property_type_keyboard
from database.connection import async_session
from services.property import PropertyService
from models.property import PropertyType

router = Router()

@router.message(F.text == "🏠 Ana Səhifə")
async def home(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("🏠 Əsas menyuya qayıtdınız.", reply_markup=main_menu_keyboard())

@router.message(F.text == "➕ Əmlak əlavə et")
async def add_property(message: Message):
    await message.answer("📋 Əmlak növünü seçin:", reply_markup=property_type_keyboard())

@router.message(F.text.in_(["🏢 Bina Mənzilləri", "🏡 Həyət Evləri", "🌍 Torpaq Sahələri", "🏬 Obyektlər", "🏘 Villalar"]))
async def list_by_type(message: Message):
    type_map = {
        "🏢 Bina Mənzilləri": PropertyType.BINAMANZIL,
        "🏡 Həyət Evləri": PropertyType.HEYET_EVI,
        "🌍 Torpaq Sahələri": PropertyType.TORPAQ,
        "🏬 Obyektlər": PropertyType.OBYEKT,
        "🏘 Villalar": PropertyType.VILLA,
    }
    prop_type = type_map.get(message.text)
    
    async with async_session() as db:
        props = await PropertyService.get_properties_by_user(db, message.from_user.id)
        filtered = [p for p in props if p.property_type == prop_type][:8]
        
        if not filtered:
            await message.answer("📭 Bu bölmədə əmlak yoxdur.")
            return
        
        text = f"{message.text}:\n\n"
        for p in filtered:
            text += f"#{p.id} • {p.rayon} • {p.qiymet:,.0f} AZN\n{p.unvan[:40]}\n\n"
        await message.answer(text)
