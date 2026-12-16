"""Main navigation, account settings and progress views."""
from datetime import datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
import database
from texts.uk import MENU, MENU_TITLE

router=Router()
def menu_kb(): return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=t,callback_data=f"menu:{k}")] for t,k in MENU])
def nav_kb(): return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🏠 У меню",callback_data="menu:home")]])
async def show_menu(target):
    await target.answer(MENU_TITLE,parse_mode="HTML",reply_markup=menu_kb()) if isinstance(target,Message) else await target.message.answer(MENU_TITLE,parse_mode="HTML",reply_markup=menu_kb())

@router.message(Command("menu"))
async def command_menu(m: Message,state:FSMContext):
    await state.clear(); await show_menu(m)
@router.message(Command("help"))
async def command_help(m: Message): await m.answer("Обери розділ у меню або скористайся /menu. /cancel — завершити поточну дію.",reply_markup=menu_kb())
@router.message(Command("cancel"))
async def command_cancel(m: Message,state:FSMContext):
    await state.clear(); await m.answer("Дію скасовано.",reply_markup=menu_kb())

@router.callback_query(F.data.startswith("menu:"))
async def menu_action(c:CallbackQuery,state:FSMContext):
    key=c.data.split(":",1)[1]; user=database.profile(c.from_user.id)
    await c.answer()
    if key=="home":
        await state.clear()
        if c.message.photo:
            await c.message.edit_caption(MENU_TITLE,parse_mode="HTML",reply_markup=menu_kb())
        else:
            await c.message.edit_text(MENU_TITLE,parse_mode="HTML",reply_markup=menu_kb())
        return
    if key in ("learn","test","review"):
        from routers.learning import launch
        await launch(c,state, "learning" if key=="learn" else key); return
    if key == "premium":
        from routers.premium import open_premium
        await open_premium(c); return
    if not user:
        await c.message.answer("Спершу заверши реєстрацію через /start.",reply_markup=nav_kb()); return
    if key=="progress":
        from services.learning import CONTENT, streak as calc_streak, percent
        with database.connect() as db:
            counts=db.execute("SELECT COUNT(*) n,COALESCE(SUM(correct),0) ok FROM attempts WHERE user_id=?",(c.from_user.id,)).fetchone()
            sess=db.execute("SELECT COUNT(*) n FROM sessions WHERE user_id=? AND finished_at IS NOT NULL",(c.from_user.id,)).fetchone()["n"]
            quiz_count=db.execute("SELECT COUNT(*) n FROM sessions WHERE user_id=? AND kind='test' AND finished_at IS NOT NULL",(c.from_user.id,)).fetchone()["n"]
            old_tests=db.execute("SELECT COUNT(*) n FROM test_results WHERE user_id=?",(c.from_user.id,)).fetchone()["n"]
            activity=db.execute("SELECT date FROM daily_activity WHERE user_id=? AND seconds>0 ORDER BY date DESC",(c.from_user.id,)).fetchall()
            recent=db.execute("SELECT kind,score,finished_at FROM sessions WHERE user_id=? AND finished_at IS NOT NULL ORDER BY id DESC LIMIT 5",(c.from_user.id,)).fetchall()
            old_recent=db.execute("SELECT 'level_test' kind,score,passed_at finished_at FROM test_results WHERE user_id=? ORDER BY id DESC LIMIT 5",(c.from_user.id,)).fetchall()
            all_attempts=db.execute("SELECT exercise_id,correct FROM attempts WHERE user_id=?",(c.from_user.id,)).fetchall()
        from datetime import date
        today=datetime.now(ZoneInfo(user["timezone"])).date()
        day_streak=calc_streak({date.fromisoformat(x["date"]) for x in activity},today)
        pct=percent(counts["ok"],counts["n"])
        wrong=counts["n"]-counts["ok"]
        totals={}
        topics={x["id"]:x["topic"] for x in CONTENT}
        for row in all_attempts:
            topic=topics.get(row["exercise_id"],"інше"); pair=totals.setdefault(topic,[0,0]); pair[0]+=row["correct"]; pair[1]+=1
        weak=sorted(totals,key=lambda t:totals[t][0]/totals[t][1])[:3]
        weakest=", ".join(x.replace("_"," ") for x in weak) or "ще немає даних"
        combined=sorted([*recent,*old_recent],key=lambda x:x["finished_at"],reverse=True)[:5]
        recent_text=" · ".join(f"{x['kind']} {x['score']}" for x in combined) or "поки немає"
        text=f"📊 {user['level']} · сесій {sess} · тестів {quiz_count+old_tests}\nВідповіді: ✅ {counts['ok']} · ❌ {wrong} · точність {pct}%\nСерія: {day_streak} дн.\nСлабкі теми: {weakest}\nОстанні результати: {recent_text}"
        await c.message.edit_text(text,reply_markup=nav_kb()); return
    if key in ("goals","settings"):
        opts=[[InlineKeyboardButton(text=f"🎯 Ціль: {user['minutes_per_day'] or 10} хв",callback_data="setting:goal")],
              [InlineKeyboardButton(text=f"📚 Рівень: {user['level']}",callback_data="setting:level")],
              [InlineKeyboardButton(text=f"⏰ Нагадування: {'увімкнено' if user['reminder_on'] else 'вимкнено'}",callback_data="setting:reminder")],
              [InlineKeyboardButton(text="🌐 Часовий пояс",callback_data="setting:timezone")],
              [InlineKeyboardButton(text="🧹 Скинути прогрес",callback_data="setting:reset")],
              [InlineKeyboardButton(text="🏠 У меню",callback_data="menu:home")]]
        goal_text=f"⚙️ Налаштування\nЧасовий пояс: {user['timezone']}"
        if key=="goals":
            today=datetime.now(ZoneInfo(user["timezone"])).date().isoformat()
            with database.connect() as db: activity=db.execute("SELECT seconds FROM daily_activity WHERE user_id=? AND date=?",(c.from_user.id,today)).fetchone()
            done=(activity["seconds"] if activity else 0)//60; target=user["minutes_per_day"] or 10
            bars=min(10,round(10*done/target)) if target else 0
            goal_text=f"🎯 Моя щоденна ціль\nСьогодні: {done}/{target} хв\n{'🟩'*bars}{'⬜'* (10-bars)}\nНагадування: {'увімкнено' if user['reminder_on'] else 'вимкнено'}"
        await c.message.edit_text(goal_text,reply_markup=InlineKeyboardMarkup(inline_keyboard=opts)); return

@router.callback_query(F.data.startswith("setting:"))
async def settings(c:CallbackQuery,state:FSMContext):
    action=c.data.split(":",1)[1]; await c.answer()
    if action=="goal":
        kb=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=f"{n} хв",callback_data=f"goal:{n}") for n in (10,15,20,30)],[InlineKeyboardButton(text="У меню",callback_data="menu:home")]])
        await c.message.edit_text("Обери денну ціль у хвилинах:",reply_markup=kb)
    elif action=="reminder":
        await state.set_state("wait_reminder"); await c.message.answer("Введи час нагадування у форматі HH:MM або 0, щоб вимкнути.",reply_markup=menu_kb())
    elif action=="timezone":
        await state.set_state("wait_timezone"); await c.message.answer("Введи часовий пояс, наприклад Europe/Kyiv.",reply_markup=menu_kb())
    elif action=="level":
        rows=[[InlineKeyboardButton(text=x,callback_data=f"setlevel:{x}")] for x in ("A1","A2","B1","B2","C1")]
        rows.append([InlineKeyboardButton(text="📝 Пройти тест рівня",callback_data="setting:retest")])
        rows.append([InlineKeyboardButton(text="У меню",callback_data="menu:home")])
        await c.message.edit_text("Обери рівень або пройди наявний тест:",reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))
    elif action=="retest":
        from handlers.registation import Regist
        await state.set_state(Regist.waiting_methot_level)
        await state.update_data(level_update_mode=True)
        kb=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="📝 Пройти тест рівня",callback_data="dotest")],[InlineKeyboardButton(text="🏠 У меню",callback_data="menu:home")]])
        await c.message.edit_text("Визначимо твій рівень за допомогою наявного тесту.",reply_markup=kb)
    elif action=="reset":
        kb=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="Так, скинути",callback_data="reset:yes"),InlineKeyboardButton(text="Скасувати",callback_data="menu:home")]])
        await c.message.edit_text("Видалити навчальні відповіді, сесії та повторення? Профіль залишиться.",reply_markup=kb)

@router.callback_query(F.data.startswith("goal:"))
async def save_goal(c:CallbackQuery):
    try: n=int(c.data.split(":",1)[1])
    except (ValueError,IndexError): await c.answer("Невірне значення цілі",show_alert=True); return
    if n not in (10,15,20,30): await c.answer("Обери ціль зі списку",show_alert=True); return
    with database.connect() as db: db.execute("UPDATE daily_goals SET minutes_per_day=? WHERE user_id=?",(n,c.from_user.id))
    await c.answer("Ціль оновлено"); await c.message.edit_text(f"🎯 Щоденна ціль: {n} хвилин",reply_markup=nav_kb())

@router.callback_query(F.data.startswith("setlevel:"))
async def save_level(c:CallbackQuery):
    level=c.data.split(":",1)[1]
    if level not in {"A1","A2","B1","B2","C1"}: await c.answer("Невідомий рівень",show_alert=True); return
    with database.connect() as db: db.execute("UPDATE users SET level=? WHERE user_id=?",(level,c.from_user.id))
    await c.answer("Рівень оновлено"); await c.message.edit_text(f"📚 Твій рівень: {level}",reply_markup=nav_kb())

@router.message(F.text)
async def setting_text(m:Message,state:FSMContext):
    current=await state.get_state()
    if current=="wait_timezone":
        try: ZoneInfo(m.text.strip())
        except (ZoneInfoNotFoundError,ValueError): await m.answer("Не знайшов такий часовий пояс. Спробуй ще раз, наприклад Europe/Kyiv.",reply_markup=menu_kb()); return
        with database.connect() as db: db.execute("UPDATE users SET timezone=? WHERE user_id=?",(m.text.strip(),m.from_user.id))
        await state.clear(); await m.answer("Часовий пояс збережено.",reply_markup=menu_kb())
    elif current=="wait_reminder":
        value=m.text.strip(); on=value!="0"
        if on:
            try: datetime.strptime(value,"%H:%M")
            except ValueError: await m.answer("Введи час як HH:MM або 0."); return
        with database.connect() as db: db.execute("UPDATE daily_goals SET reminder_time=?,reminder_on=? WHERE user_id=?",(value if on else None,int(on),m.from_user.id))
        await state.clear(); await m.answer("Нагадування оновлено.",reply_markup=menu_kb())

@router.callback_query(F.data=="reset:yes")
async def reset_progress(c:CallbackQuery):
    with database.connect() as db:
        for t in ("attempts","sessions","review_items","daily_activity","test_results"): db.execute(f"DELETE FROM {t} WHERE user_id=?",(c.from_user.id,))
    await c.answer("Прогрес скинуто"); await c.message.edit_text("Навчальний прогрес скинуто.",reply_markup=menu_kb())

@router.message(Command("delete_me"))
async def delete_me(m:Message,state:FSMContext):
    await state.clear()
    kb=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="Видалити всі мої дані",callback_data="delete:yes"),InlineKeyboardButton(text="Скасувати",callback_data="menu:home")]])
    await m.answer("Підтверди повне видалення профілю, історії, цілей і повторень.",reply_markup=kb)
@router.callback_query(F.data=="delete:yes")
async def delete_confirm(c:CallbackQuery,state:FSMContext):
    await state.clear(); database.delete_user(c.from_user.id); await c.answer("Дані видалено"); await c.message.edit_text("Усі твої дані видалено.")

@router.callback_query()
async def stale_callback(c:CallbackQuery):
    await c.answer("Ця кнопка вже неактивна. Відкрий /menu.",show_alert=True)
