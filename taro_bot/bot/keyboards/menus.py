from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton


def main_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🃏 Расклад", callback_data="menu_spread"),
            InlineKeyboardButton(text="🔮 Спросить Луну", callback_data="menu_ask"),
        ],
        [
            InlineKeyboardButton(text="🌟 Нумерология", callback_data="menu_numerology"),
            InlineKeyboardButton(text="♈ Знак зодиака", callback_data="menu_astro"),
        ],
        [
            InlineKeyboardButton(text="📖 История раскладов", callback_data="menu_history"),
            InlineKeyboardButton(text="👤 Мой профиль", callback_data="menu_profile"),
        ],
        [
            InlineKeyboardButton(text="🧹 Очистить диалог", callback_data="menu_clear"),
        ]
    ])


def spread_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🃏 Карта дня", callback_data="spread_one_card")],
        [InlineKeyboardButton(text="🌙 Прошлое · Настоящее · Будущее", callback_data="spread_three_card")],
        [InlineKeyboardButton(text="💕 Расклад на отношения", callback_data="spread_relationship")],
        [InlineKeyboardButton(text="✝️ Кельтский крест", callback_data="spread_celtic_cross")],
        [InlineKeyboardButton(text="🗓️ Год вперёд", callback_data="spread_year_ahead")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="menu_back")],
    ])


def back_button() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🏠 Главное меню", callback_data="menu_back")]
    ])


def skip_button() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Пропустить", callback_data="skip")]
    ])
