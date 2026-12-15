from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from keyboards.inline import start, goal_keyb, level_eng, level_keyb, LEVELS, daily_goal_keyb, DAILY_GOALS, confirm_registration_keyb
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
import html
import database


reg_router = Router()

class Regist(StatesGroup):
    waiting_name = State()
    waiting_goal = State()
    waiting_methot_level = State()
    waiting_level = State()
    waitng_daily_goal = State()
    waiting_agree = State()

GOALS = {
    "forme": "🎯 Для себе",
    "forstudy": "🎓 Для навчання",
    "forwork": "💼 Для роботи",
    "fortravel": "✈️ Для подорожей",
    "formove": "🌍 Для переїзду",
    "another": "💬 Інше"
}


#goal = GOALS[callback.data]


@reg_router.callback_query(F.data == "register")
async def start_reg(call: CallbackQuery):
    REGISTRATION_START_TEXT = (
    "🎉 <b>Почнімо знайомство!</b>\n\n"
    "Радий, що ти вирішив вивчати англійську разом із Easy English!\n\n"
    "Зараз ми налаштуємо твій особистий профіль. "
    "Це займе лише декілька хвилин.\n\n"
    "Почнімо! 🚀"
)
    await call.message.edit_text(REGISTRATION_START_TEXT, parse_mode = "HTML", reply_markup = start())
    await call.answer()



@reg_router.callback_query(F.data == "start")
async def pochinmo(callback:CallbackQuery, state: FSMContext):
    ASK_NAME_TEXT = (
    "👤 <b>Як тебе звати?</b>\n\n"
    "Напиши своє ім'я, щоб ми могли звертатися до тебе під час навчання.\n\n"
    "<i>Наприклад: Олександр</i>\n\n"
    "✍️ Введи своє ім'я нижче."
)

    await callback.message.edit_text(ASK_NAME_TEXT, parse_mode = "HTML") 
    await state.set_state(Regist.waiting_name)
    await callback.answer()


def check_name(name: str) -> bool:
    name = name.strip()

    if len(name) < 2 or len(name) > 30:
        return False

    if not name.replace(" ", "").isalpha():
        return False

    return True


@reg_router.message(Regist.waiting_name)
async def waiting_name(message:Message, state: FSMContext):
    INVALID_NAME_TEXT = (
    "❌ <b>Схоже, це не зовсім ім'я.</b>\n\n"
    "Будь ласка, введи текстове ім'я довжиною від 2 до 30 символів."


)    
    ASK_GOAL_TEXT = (
    "Чудово! 😊\n\n"
    "Тепер розкажи, для чого ти хочеш вивчати англійську.\n\n"
    "Це допоможе нам краще підібрати навчальні матеріали "
    "саме для твоїх цілей."
  )

    name = message.text.strip() if message.text else ""

    if not check_name(name):
        await message.answer(INVALID_NAME_TEXT, parse_mode="HTML")
        await state.set_state(Regist.waiting_name)
        return

    await state.update_data(name = message.text)

    await message.answer(ASK_GOAL_TEXT, parse_mode="Markdown", reply_markup=goal_keyb())
    await state.set_state(Regist.waiting_goal)
    

@reg_router.callback_query(Regist.waiting_goal)
async def waiting_goal(callback: CallbackQuery, state:FSMContext):
    if callback.data not in GOALS:
        await callback.answer("Обери варіант зі списку.",show_alert=True); return
    goal = GOALS[callback.data]

    await state.update_data(goal=goal)

    GOAL_SELECTED_TEXT = (
    "✅ <b>Чудовий вибір!</b>\n\n"
    "Ми врахуємо твою мету під час навчання.\n\n"

    "🎓 <b>Який у тебе рівень англійської?</b>\n\n"
    "Не хвилюйся, якщо ти не знаєш відповіді!\n\n"
    "📝 <b>Пройти тест</b>\n"
    "Відповідай на запитання, і ми визначимо твій приблизний рівень.\n\n"
    "📚 <b>Обрати самостійно</b>\n"
    "Якщо ти вже знаєш свій рівень, просто вибери його зі списку.\n\n"
    "Обирай зручний для себе варіант! 😊"
)

    await callback.message.edit_text(GOAL_SELECTED_TEXT, parse_mode="HTML", reply_markup=level_eng())
    await state.set_state(Regist.waiting_methot_level)

    await callback.answer()    

@reg_router.callback_query(F.data == "iknown")
async def self_level_handler(
    callback: CallbackQuery,
    state: FSMContext
):
    await state.set_state(Regist.waiting_level)

    await callback.message.edit_text(
        "📚 Обери свій рівень англійської:",
        reply_markup=level_keyb()
    )

    await callback.answer()


@reg_router.callback_query(
    Regist.waiting_level,
    F.data.startswith("level_")
)
async def level_handler(
    callback: CallbackQuery,
    state: FSMContext
):
    ASK_DAILY_GOAL_TEXT = (
    "🎯 <b>Обери свою щоденну ціль!</b>\n\n"
    "Скільки часу ти готовий приділяти англійській щодня?\n\n"
    "Навіть 5 хвилин щодня можуть допомогти сформувати "
    "корисну звичку.\n\n"
    "Обери комфортний для себе темп! 😊"
)
    # Отримуємо код рівня з callback_data
    level_code = callback.data.replace("level_", "")

    # Перевіряємо, чи існує такий рівень
    if level_code not in LEVELS:
        await callback.answer(
            "Невідомий рівень. Спробуй ще раз.",
            show_alert=True
        )
        return

    # Зберігаємо вибраний рівень
    await state.update_data(level=level_code)


    # Переходимо до наступного кроку реєстрації
    await state.set_state(Regist.waitng_daily_goal)

    await callback.message.edit_text(
        ASK_DAILY_GOAL_TEXT, parse_mode="HTML", reply_markup=daily_goal_keyb()
    )

    await callback.answer()


@reg_router.callback_query(
    Regist.waitng_daily_goal,
    F.data.startswith("daily_")
)
async def daily_goal_handler(
    callback: CallbackQuery,
    state: FSMContext
):
    # Отримуємо вибраний час
    daily_goal = callback.data.replace("daily_", "")

    # Перевіряємо правильність вибору
    if daily_goal not in DAILY_GOALS:
        await callback.answer(
            "Невірний варіант. Спробуй ще раз.",
            show_alert=True
        )
        return

    # Зберігаємо щоденну ціль
    await state.update_data(daily_goal=daily_goal)

    # Отримуємо всі дані реєстрації
    data = await state.get_data()
    
    REGISTRATION_CONFIRM_TEXT = (
    "🎉 <b>Майже готово!</b>\n\n"
    "Перевір свої дані:\n\n"
    "👤 Ім'я: <b>{name}</b>\n"
    "🎯 Мета: <b>{goal}</b>\n"
    "📚 Рівень: <b>{level}</b>\n"
    "⏰ Щоденна ціль: <b>{daily_goal}</b>\n\n"
    "Усе правильно?"
)

    # Формуємо підсумок
    text = REGISTRATION_CONFIRM_TEXT.format(
        name=data["name"],
        goal=data["goal"],
        level=LEVELS[data["level"]],
        daily_goal=DAILY_GOALS[daily_goal]
    )

    # Переходимо до підтвердження
    await state.set_state(Regist.waiting_agree)

    await callback.message.answer(
        text,
        reply_markup=confirm_registration_keyb(),
        parse_mode="HTML"
    )

    await callback.answer()





REGISTRATION_SUCCESS_TEXT = (
    "🎉 <b>Вітаємо, {name}!</b>\n\n"
    "Ти успішно зареєструвався в <b>Easy English</b>!\n\n"
    "Тепер час покращувати свою англійську "
    "крок за кроком. 🚀\n\n"
    "Натискай на потрібний розділ меню та починай навчання!"
)


@reg_router.callback_query(
    Regist.waiting_agree,
    F.data == "confirm_registration"
)
async def confirm_registration_handler(
    callback: CallbackQuery,
    state: FSMContext
):
    # Отримуємо всі дані користувача
    data = await state.get_data()

    # Отримуємо ім'я
    name = html.escape(data["name"])
    goal = data.get("goal", "Для себе")
    level = data.get("level", "A1")
    daily_goal = int(data.get("daily_goal", "10"))
    database.save_profile(callback.from_user.id, data["name"], goal, level, daily_goal)

    # Формуємо повідомлення
    text = REGISTRATION_SUCCESS_TEXT.format(name=name)

    # Завершуємо FSM
    await state.clear()

    # Відправляємо повідомлення та показуємо меню
    from routers.menu import menu_kb
    await callback.message.answer(
        text,
        reply_markup=menu_kb(),
        parse_mode="HTML"
    )

    await callback.answer("Реєстрацію завершено!")



@reg_router.callback_query(
    Regist.waiting_agree,
    F.data == "cancel_registration"
)
async def cancel_registration_handler(
    callback: CallbackQuery,
    state: FSMContext
):
    await state.clear()

    await callback.message.edit_text(
        "❌ Реєстрацію скасовано.\n\n"
        "Якщо захочеш почати знову, натисни /start."
    )

    await callback.answer()


@reg_router.callback_query(
    Regist.waiting_agree,
    F.data == "edit_registration"
)
async def edit_registration_handler(
    callback: CallbackQuery,
    state: FSMContext
):
    await state.clear()

    await state.set_state(Regist.waiting_name)

    await callback.message.edit_text(
        "✏️ Почнімо заповнення даних заново.\n\n"
        "Як тебе звати?"
    )

    await callback.answer()
