from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from bot.keyboards.main_menu import main_menu_keyboard
from database.connection import async_session
from services.auth import AuthService
from utils.validators import validate_pin

router = Router()

class ProfileStates(StatesGroup):
    new_pin = State()
    confirm_new_pin = State()

@router.message(F.text == "/change_pin")
async def change_pin_start(message: Message, state: FSMContext):
    await message.answer("🔐 Yeni 4 və ya 6 rəqəmli PIN daxil edin:")
    await state.set_state(ProfileStates.new_pin)

@router.message(ProfileStates.new_pin)
async def new_pin(message: Message, state: FSMContext):
    pin = message.text.strip()
    if not validate_pin(pin):
        await message.answer("❌ Düzgün PIN daxil edin (4 və ya 6 rəqəm):")
        return
    await state.update_data(new_pin=pin)
    await message.answer("🔐 Yeni PIN-i təkrar daxil edin:")
    await state.set_state(ProfileStates.confirm_new_pin)

@router.message(ProfileStates.confirm_new_pin)
async def confirm_new_pin(message: Message, state: FSMContext):
    data = await state.get_data()
    new_pin = data.get("new_pin")
    confirm = message.text.strip()
    
    if new_pin != confirm:
        await message.answer("❌ PIN-lər uyğun gəlmir. Yenidən cəhd edin:")
        await state.set_state(ProfileStates.new_pin)
        return
    
    async with async_session() as db:
        user = await AuthService.get_user_by_telegram_id(db, message.from_user.id)
        if user:
            from passlib.context import CryptContext
            pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
            user.pin_hash = pwd_context.hash(new_pin)
            await db.commit()
            await message.answer("✅ PIN uğurla dəyişdirildi!", reply_markup=main_menu_keyboard())
        else:
            await message.answer("❌ İstifadəçi tapılmadı.")
    
    await state.clear()
