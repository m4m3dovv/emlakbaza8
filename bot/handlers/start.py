from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

from bot.keyboards.main_menu import main_menu_keyboard
from services.auth import AuthService
from database.connection import async_session
from bot.handlers.registration import RegistrationStates

router = Router()


@router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    async with async_session() as db:
        user = await AuthService.get_user_by_telegram_id(db, message.from_user.id)
        if user and user.is_active and not user.is_blocked:
            await message.answer(
                f"👋 Xoş gəlmisiniz, <b>{user.full_name}</b>!\n\n🏠 Makler CRM sistemindəsiniz.",
                reply_markup=main_menu_keyboard()
            )
        else:
            await message.answer(
                "👋 Salam! Sistəmə xoş gəlmisiniz.\n\n"
                "Qeydiyyat üçün <b>ad və soyadınızı</b> daxil edin:"
            )
            await state.set_state(RegistrationStates.full_name)
