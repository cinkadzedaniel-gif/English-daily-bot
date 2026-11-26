from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


def main_keyb():
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text="📚 Навчання"),
                KeyboardButton(text="📝 Тестування")
            ],
            [
                KeyboardButton(text="🔄 Повторення"),
                KeyboardButton(text="📊 Прогрес")
            ],
            [
                KeyboardButton(text="⚙️ Налаштування")
            ]
        ],
        resize_keyboard=True
    )