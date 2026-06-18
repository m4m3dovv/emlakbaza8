from typing import Callable, Dict, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery, TelegramObject

from database.connection import get_session_factory
from services.auth import AuthService


class AuthMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any]
    ) -> Any:
        telegram_id = None
        if isinstance(event, (Message, CallbackQuery)):
            telegram_id = event.from_user.id

        async with get_session_factory()() as session:
            data["session"] = session

            # Skip full auth check for /start and registration flow
            if isinstance(event, Message) and event.text:
                if event.text.startswith("/start"):
                    return await handler(event, data)

            if telegram_id:
                user = await AuthService.get_user_by_telegram_id(session, telegram_id)
                data["user"] = user if (user and not user.is_blocked) else None
            else:
                data["user"] = None

            return await handler(event, data)
