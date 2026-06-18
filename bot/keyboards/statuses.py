from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def status_keyboard() -> InlineKeyboardMarkup:
    kb = [
        [InlineKeyboardButton(text="✅ Satılır", callback_data="status_satilir")],
        [InlineKeyboardButton(text="💰 Satılıb", callback_data="status_satilib")],
        [InlineKeyboardButton(text="📅 İcarəyə verilir", callback_data="status_icare_verilir")],
        [InlineKeyboardButton(text="📦 İcarəyə verilib", callback_data="status_icare_verilib")],
        [InlineKeyboardButton(text="🔒 Rezervdədir", callback_data="status_rezerv")],
        [InlineKeyboardButton(text="❌ Aktiv deyil", callback_data="status_aktiv_deyil")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)
