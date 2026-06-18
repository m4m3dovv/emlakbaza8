from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from database.connection import async_session
from services.search import SearchService

router = Router()

@router.message(F.text == "🔎 Axtarış")
async def search_prompt(message: Message, state: FSMContext):
    await message.answer("🔎 Axtarış mətnini yazın (məs: Yasamal 3 otaq 120000):")
    await state.set_state("search:query")

@router.message(lambda m: m.text and not m.text.startswith("/") and len(m.text) > 3)
async def smart_search(message: Message, state: FSMContext):
    async with async_session() as db:
        results = await SearchService.smart_search(db, message.text, user_id=message.from_user.id)
        if not results:
            await message.answer("🔍 Nəticə tapılmadı.")
            return
        text = "🔎 Nəticələr:\n\n"
        for p in results[:8]:
            text += f"#{p.id} • {p.qiymet:,.0f} AZN • {p.rayon}\n"
        await message.answer(text)
