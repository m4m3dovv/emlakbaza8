from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def filter_keyboard() -> InlineKeyboardMarkup:
    """Axtarış filtr klaviaturası."""
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🏢 Bina/Mənzil", callback_data="filter_bina"),
            InlineKeyboardButton(text="🏡 Həyət evi",   callback_data="filter_heyet"),
        ],
        [
            InlineKeyboardButton(text="🌿 Torpaq",      callback_data="filter_torpaq"),
            InlineKeyboardButton(text="🏪 Obyekt",      callback_data="filter_obyekt"),
        ],
        [
            InlineKeyboardButton(text="💰 Satılır",     callback_data="filter_status_satilir"),
            InlineKeyboardButton(text="🔑 İcarə",       callback_data="filter_status_icare"),
        ],
        [
            InlineKeyboardButton(text="❌ Filtri sıfırla", callback_data="filter_reset"),
        ],
    ])


def price_range_keyboard() -> InlineKeyboardMarkup:
    """Qiymət aralığı seçimi."""
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="0–50k",    callback_data="price_0_50000"),
            InlineKeyboardButton(text="50–100k",  callback_data="price_50000_100000"),
            InlineKeyboardButton(text="100–200k", callback_data="price_100000_200000"),
        ],
        [
            InlineKeyboardButton(text="200–500k", callback_data="price_200000_500000"),
            InlineKeyboardButton(text="500k+",    callback_data="price_500000_0"),
        ],
        [
            InlineKeyboardButton(text="✅ Hamısı", callback_data="price_all"),
        ],
    ])
