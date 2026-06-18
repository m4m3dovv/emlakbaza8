from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from bot.keyboards.main_menu import main_menu_keyboard
from services.auth import AuthService
from database.connection import async_session
from utils.validators import validate_phone, format_phone, validate_pin

router = Router()


class RegistrationStates(StatesGroup):
    full_name = State()
    phone = State()
    company = State()
    pin = State()
    confirm_pin = State()


@router.message(RegistrationStates.full_name)
async def reg_full_name(message: Message, state: FSMContext):
    name = message.text.strip()
    if len(name) < 3:
        await message.answer("❌ Ad ən az 3 hərf olmalıdır:")
        return
    await state.update_data(full_name=name)
    await message.answer("📱 Telefon nömrənizi daxil edin (məs: 0501234567 və ya +994501234567):")
    await state.set_state(RegistrationStates.phone)


@router.message(RegistrationStates.phone)
async def reg_phone(message: Message, state: FSMContext):
    phone = message.text.strip()
    if not validate_phone(phone):
        await message.answer("❌ Telefon nömrəsi düzgün deyil. Yenidən daxil edin:")
        return

    formatted = format_phone(phone)

    async with async_session() as db:
        existing = await AuthService.get_user_by_phone(db, formatted)
        if existing:
            await message.answer("⚠️ Bu telefon nömrəsi artıq qeydiyyatdan keçib.\n/start yazaraq daxil ola bilərsiniz.")
            return

    await state.update_data(phone=formatted)
    await message.answer("🏢 Şirkət adınızı daxil edin (istəyə bağlı, yoxdursa '-'):")
    await state.set_state(RegistrationStates.company)


@router.message(RegistrationStates.company)
async def reg_company(message: Message, state: FSMContext):
    company = None if message.text.strip() == "-" else message.text.strip()
    await state.update_data(company=company)
    await message.answer("🔐 4 və ya 6 rəqəmli PIN daxil edin:")
    await state.set_state(RegistrationStates.pin)


@router.message(RegistrationStates.pin)
async def reg_pin(message: Message, state: FSMContext):
    pin = message.text.strip()
    if not validate_pin(pin):
        await message.answer("❌ PIN 4 və ya 6 rəqəm olmalıdır:")
        return
    await state.update_data(pin=pin)
    await message.answer("🔐 PIN-i təkrar daxil edin:")
    await state.set_state(RegistrationStates.confirm_pin)


@router.message(RegistrationStates.confirm_pin)
async def reg_confirm_pin(message: Message, state: FSMContext):
    data = await state.get_data()
    if data.get("pin") != message.text.strip():
        await message.answer("❌ PIN-lər uyğun gəlmir. Yenidən PIN daxil edin:")
        await state.set_state(RegistrationStates.pin)
        return

    async with async_session() as db:
        try:
            user = await AuthService.register_user(
                db,
                message.from_user.id,
                data["full_name"],
                data["phone"],
                data["pin"],
                data.get("company")
            )
            await message.answer(
                f"✅ Qeydiyyat tamamlandı!\n\n"
                f"👤 Ad: <b>{user.full_name}</b>\n"
                f"📱 Telefon: <b>{user.phone}</b>\n\n"
                f"🏠 Makler CRM-ə xoş gəlmisiniz!",
                reply_markup=main_menu_keyboard()
            )
            await state.clear()
        except Exception as e:
            await message.answer(f"❌ Qeydiyyat zamanı xəta baş verdi: {str(e)}\nYenidən cəhd edin /start")
            await state.clear()
