from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def property_type_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🏢 Bina Mənzili", callback_data="add_bina")],
        [InlineKeyboardButton(text="🏡 Həyət Evi", callback_data="add_heyet")],
        [InlineKeyboardButton(text="🌍 Torpaq Sahəsi", callback_data="add_torpaq")],
        [InlineKeyboardButton(text="🏬 Obyekt", callback_data="add_obyekt")],
        [InlineKeyboardButton(text="🏘 Villa", callback_data="add_villa")],
    ])
