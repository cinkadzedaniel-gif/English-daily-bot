from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

LEVELS = {
    "A1": "A1 — Beginner",
    "A2": "A2 — Elementary",
    "B1": "B1 — Intermediate",
    "B2": "B2 — Upper-Intermediate",
    "C1": "C1 — Advanced"
}


DAILY_GOALS = {
    "5": "5 хвилин",
    "10": "10 хвилин",
    "20": "20 хвилин",
    "30": "30 + хвилин"
}


def lest_regsrt():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text = "🚀 Зареєструватися", callback_data="register")]
        ]
    )

def start():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text = "➡️ Почати", callback_data="start")]
        ]
    )

def goal_keyb():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🎯 Для себе", callback_data="forme"),
             InlineKeyboardButton(text="🎓 Для навчання", callback_data="forstudy")
             ],
             [InlineKeyboardButton(text="💼 Для роботи", callback_data="forwork"),
              InlineKeyboardButton(text = "✈️ Для подорожей", callback_data="fortravel")],
            [
              InlineKeyboardButton(text="🌍 Для переїзду", callback_data="formove"),
              InlineKeyboardButton(text="💬 Інше", callback_data="another")  
            ],
        ]
    )


def level_eng():
    return InlineKeyboardMarkup(
        inline_keyboard= [
            [InlineKeyboardButton(text ="📝 Пройти тест", callback_data="dotest"), 
             InlineKeyboardButton(text = "📚 Я знаю свій рівень", callback_data="iknown")]
        ]
    )


def level_keyb():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=level,
                    callback_data=f"level_{code}"
                )
            ]
            for code, level in LEVELS.items()
        ]
    )

def daily_goal_keyb():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=value,
                    callback_data=f"daily_{key}"
                )
            ]
            for key, value in DAILY_GOALS.items()
        ]
    )


def confirm_registration_keyb():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="✅ Підтвердити",
                    callback_data="confirm_registration"
                )
            ],
            [
                InlineKeyboardButton(
                    text="✏️ Змінити дані",
                    callback_data="edit_registration"
                )
            ],
            [
                InlineKeyboardButton(
                    text="❌ Скасувати",
                    callback_data="cancel_registration"
                )
            ]
        ]
    )

