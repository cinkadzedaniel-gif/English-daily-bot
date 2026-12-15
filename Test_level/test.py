import sqlite3
from datetime import datetime, timezone
from aiogram import Router, F
from aiogram.types import CallbackQuery, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from handlers.registation import Regist

from Test_level.inline_test import (
    A1_1, A1_2, A1_3,
    A2_1, A2_2, A2_3,
    B1_1, B1_2, B1_3,
    B2_1, B2_2, B2_3,
    C1_1, C1_2, C1_3,
)

level_router = Router()


class TestStates(StatesGroup):
    in_progress = State()
    finished = State()


LEVELS_ORDER = ["A1", "A2", "B1", "B2", "C1"]

LEVEL_NAMES = {
    "A1": "A1 — Beginner",
    "A2": "A2 — Elementary",
    "B1": "B1 — Intermediate",
    "B2": "B2 — Upper-Intermediate",
    "C1": "C1 — Advanced",
}

# Питання з файлу question: (текст питання, функція-клавіатура)
QUESTIONS = {
    "A1": [
        ("<b>1. Choose the correct answer</b>\n\nI ___ a student.", A1_1),
        ("<b>2. Choose the correct answer</b>\n\n___ you like coffee?", A1_2),
        ("<b>3. Choose the correct answer</b>\n\nThere ___ two books on the table.", A1_3),
    ],
    "A2": [
        ("<b>4. Choose the correct answer</b>\n\nYesterday, I ___ to the cinema.", A2_1),
        ("<b>5. Choose the correct answer</b>\n\nMy brother is ___ than me.", A2_2),
        ("<b>6. Choose the correct answer</b>\n\nWe ___ TV when our parents came home.", A2_3),
    ],
    "B1": [
        ("<b>7. Choose the correct answer</b>\n\nIf I ___ enough money, I will buy a new laptop.", B1_1),
        ("<b>8. Choose the correct answer</b>\n\nShe has lived in London ___ 2020.", B1_2),
        ("<b>9. Read the text and answer the question</b>\n\nTom wanted to become a doctor, but after volunteering "
         "at a technology centre, he became interested in programming. "
         "He decided to study computer science at university.\n\n"
         "Why did Tom become interested in programming?", B1_3),
    ],
    "B2": [
        ("<b>10. Choose the correct answer</b>\n\nBy the time we arrived, the film ___.", B2_1),
        ("<b>11. Choose the correct answer</b>\n\nDespite ___ tired, she continued working.", B2_2),
        ("<b>12. Choose the correct answer</b>\n\nIf I had known about the meeting, I ___ there.", B2_3),
    ],
    "C1": [
        ("<b>13. Choose the correct answer</b>\n\nHardly ___ the house when it started raining.", C1_1),
        ("<b>14. Choose the correct answer</b>\n\nThe proposal was rejected, not because it was impractical, "
         "___ because it was too expensive.", C1_2),
        ("<b>15. Read the text and answer the question</b>\n\n"
         "Although the new policy was initially welcomed as a practical "
         "solution, its long-term consequences proved more complicated "
         "than expected. Critics argued that it addressed the symptoms "
         "rather than the underlying causes of the problem.\n\n"
         "What is the main criticism of the policy?", C1_3),
    ],
}


def get_db_connection():
    from database import DB_PATH
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS test_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            username TEXT,
            level TEXT NOT NULL,
            score INTEGER NOT NULL,
            passed_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def save_result(user_id, username, level, score):
    conn = get_db_connection()
    conn.execute(
        "INSERT INTO test_results (user_id, username, level, score, passed_at) VALUES (?, ?, ?, ?, ?)",
        (user_id, username, level, score, datetime.now(timezone.utc).isoformat())
    )
    conn.commit()
    conn.close()


# Ініціалізуємо БД при завантаженні модуля
init_db()


async def show_question(callback: CallbackQuery, state: FSMContext, level: str, question_idx: int):
    """Показати питання для заданого рівня та індексу."""
    text, markup_func = QUESTIONS[level][question_idx]
    await state.update_data(
        current_level=level,
        question_idx=question_idx,
    )
    keyboard=markup_func()
    keyboard.inline_keyboard.append([InlineKeyboardButton(text="🏠 У меню",callback_data="menu:home")])
    await callback.message.edit_text(
        text,
        parse_mode="HTML",
        reply_markup=keyboard,
    )


@level_router.callback_query(F.data == "dotest")
async def start_test(callback: CallbackQuery, state: FSMContext):
    """Запуск тесту: скидання стану та перше питання A1."""
    prior_state = await state.get_state()
    await state.set_state(TestStates.in_progress)
    await state.update_data(
        current_level="A1",
        question_idx=0,
        level_bals=0,
        total_bals=0,
        additional_used=False,
        last_confirmed_level=None,
        completed_levels=[],
        registration_assessment=prior_state == Regist.waiting_methot_level.state and not (await state.get_data()).get("level_update_mode",False),
        level_update_mode=(await state.get_data()).get("level_update_mode",False),
    )
    await show_question(callback, state, "A1", 0)
    await callback.answer()


@level_router.callback_query(TestStates.in_progress, F.data.in_(["1", "2"]))
async def process_answer(callback: CallbackQuery, state: FSMContext):
    """Обробка відповіді на питання та логіка переходу між рівнями."""
    data = await state.get_data()
    level = data["current_level"]
    question_idx = data["question_idx"]
    level_bals = data.get("level_bals", 0)
    total_bals = data.get("total_bals", 0)

    # Перевіряємо відповідь (callback_data="1" — правильна, "2" — неправильна)
    if callback.data == "1":
        level_bals += 1
        total_bals += 1
        await callback.answer("Correct! ✅")
    else:
        await callback.answer("Incorrect! ❌")

    await state.update_data(
        level_bals=level_bals,
        total_bals=total_bals,
    )

    # --- Логіка залежно від номера питання рівня ---
    if question_idx == 0:
        # Перше питання рівня пройдено — переходимо до другого
        await state.update_data(question_idx=1)
        await show_question(callback, state, level, 1)

    elif question_idx == 1:
        # Друге питання рівня — вирішуємо про цей рівень
        if level_bals == 2:
            # 2 правильні з 2 — рівень пройдено без додаткового питання
            await finish_level(callback, state, level, passed=True)
        elif level_bals == 1:
            # 1 правильна з 2 — показуємо додаткове питання
            await state.update_data(question_idx=2, additional_used=True)
            await show_question(callback, state, level, 2)
        else:
            # 0 правильних з 2 — рівень не зараховано, тест закінчується
            await finish_test(callback, state)

    elif question_idx == 2:
        # Додаткове питання (третє)
        if level_bals >= 2:
            await finish_level(callback, state, level, passed=True)
        else:
            await finish_test(callback, state)


async def finish_level(callback: CallbackQuery, state: FSMContext, level: str, passed: bool):
    """Завершення одного рівня та перехід до наступного або фіналу."""
    data = await state.get_data()
    completed_levels = data.get("completed_levels", [])
    last_confirmed_level = data.get("last_confirmed_level")

    if passed:
        completed_levels.append(level)
        last_confirmed_level = level

    await state.update_data(
        completed_levels=completed_levels,
        last_confirmed_level=last_confirmed_level,
    )

    # Перехід до наступного рівня
    current_idx = LEVELS_ORDER.index(level)
    if current_idx + 1 < len(LEVELS_ORDER):
        next_level = LEVELS_ORDER[current_idx + 1]
        await state.update_data(
            current_level=next_level,
            question_idx=0,
            level_bals=0,
            additional_used=False,
        )
        await show_question(callback, state, next_level, 0)
    else:
        # Усі рівні пройдені (було C1)
        await finish_test(callback, state)


async def finish_test(callback: CallbackQuery, state: FSMContext):
    """Завершення тесту та показ фінального результату."""
    data = await state.get_data()
    last_confirmed_level = data.get("last_confirmed_level")
    total_bals = data.get("total_bals", 0)

    registration_flow = data.get("registration_assessment", False)
    await state.set_state(TestStates.finished)

    if last_confirmed_level:
        completed = data.get("completed_levels", [])
        levels_text = ", ".join(LEVEL_NAMES[l] for l in completed)
        result_text = (
            f"Ваш приблизний рівень англійської — <b>{last_confirmed_level}</b>.\n\n"
            f"Ви успішно виконали завдання рівнів {levels_text}.\n"
            f"Рекомендуємо почати навчання з рівня {last_confirmed_level}.\n\n"
            "Пам'ятайте: короткий тест дає орієнтовний результат, "
            "а не офіційну сертифікацію."
        )
    else:
        result_text = (
            "Ви не пройшли рівень A1.\n\n"
            "Почніть з базових знань англійської мови.\n\n"
            "Пам'ятайте: короткий тест дає орієнтовний результат, "
            "а не офіційну сертифікацію."
        )

    # Зберігаємо результат в SQLite
    user = callback.from_user
    save_result(
        user_id=user.id,
        username=user.username or user.first_name or "Невідомий",
        level=last_confirmed_level or "Не пройдено",
        score=total_bals,
    )

    await callback.message.edit_text(result_text, parse_mode="HTML")
    await callback.answer()
    if data.get("level_update_mode"):
        level=last_confirmed_level or "A1"
        from database import connect
        with connect() as db: db.execute("UPDATE users SET level=? WHERE user_id=?",(level,callback.from_user.id))
        await state.clear()
        await callback.message.answer(f"📚 Рівень оновлено: {level}",reply_markup=__import__("routers.menu",fromlist=["menu_kb"]).menu_kb())
    elif registration_flow:
        level = last_confirmed_level or "A1"
        await state.update_data(level=level)
        await state.set_state(Regist.waitng_daily_goal)
        from keyboards.inline import daily_goal_keyb
        await callback.message.answer("🎯 Обери свою щоденну ціль:", reply_markup=daily_goal_keyb())
