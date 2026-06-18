from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

def main_menu_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🏠 Ana Səhifə")],
            [KeyboardButton(text="➕ Əmlak əlavə et"), KeyboardButton(text="🔎 Axtarış")],
            [KeyboardButton(text="🏢 Bina Mənzilləri"), KeyboardButton(text="🏡 Həyət Evləri")],
            [KeyboardButton(text="🌍 Torpaq Sahələri"), KeyboardButton(text="🏬 Obyektlər")],
            [KeyboardButton(text="🏘 Villalar"), KeyboardButton(text="⭐ Seçilmişlər")],
            [KeyboardButton(text="📊 Statistikalar"), KeyboardButton(text="👤 Profil")],
            [KeyboardButton(text="📋 Sahiblər"), KeyboardButton(text="⚙️ Parametrlər")],
        ],
        resize_keyboard=True
    )
