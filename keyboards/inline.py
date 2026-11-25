from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def lest_regsrt():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text = "🚀 Зареєструватися", callback_data="register")]
        ]
    )