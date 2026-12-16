"""Learning, quiz and Leitner review workflows."""
import asyncio
import random
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from aiogram import Router, F
from aiogram.types import CallbackQuery, Message, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.types.input_file import FSInputFile
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
import database
from services.learning import CONTENT, choose, due_exercises, exercise_by_id, is_correct
from services.lessons import lesson_for

router=Router()
answer_locks=defaultdict(asyncio.Lock)
class LearningStates(StatesGroup):
    fill_blank=State()

async def launch(c:CallbackQuery,state:FSMContext,kind:str):
    user=database.profile(c.from_user.id)
    if not user:
        await c.message.answer("Спершу заверши реєстрацію через /start."); return
    level=user["level"]
    if kind in {"learning","test"} and not c.data.startswith(("topic:","quiz:")):
        topics=sorted({x["topic"] for x in CONTENT if x["level"]==level})
        if not topics:
            await c.message.edit_text(f"Для рівня {level} навчальний контент ще готується.",reply_markup=home_kb()); return
        prefix="topic" if kind=="learning" else "quiz"
        rows=[[InlineKeyboardButton(text="🎲 Змішані теми",callback_data=f"{prefix}:mixed")]]
        buttons=[InlineKeyboardButton(text=x.replace("_"," ").title(),callback_data=f"{prefix}:{x}") for x in topics]
        rows.extend([buttons[i:i+2] for i in range(0,len(buttons),2)])
        rows.append([InlineKeyboardButton(text="🏠 У меню",callback_data="menu:home")])
        title="навчання" if kind=="learning" else "тестування"
        await c.message.edit_text(f"Обери тему для {title} · рівень {level}:",reply_markup=InlineKeyboardMarkup(inline_keyboard=rows)); return
    if kind=="review":
        with database.connect() as db:
            scheduled=db.execute("SELECT exercise_id,next_review_at FROM review_items WHERE user_id=? ORDER BY next_review_at",(c.from_user.id,)).fetchall()
        ids=due_exercises([(x["exercise_id"],x["next_review_at"]) for x in scheduled])[:10]
        items=[exercise_by_id(x) for x in ids]
        items=[x for x in items if x]
        if not items: await c.message.edit_text("🌿 Поки немає карток для повторення. Повернися трохи пізніше.",reply_markup=home_kb()); return
    else:
        topic=None if c.data.endswith("mixed") else (c.data.split(":",1)[1] if c.data.startswith(("topic:","quiz:")) else None)
        if kind == "learning" and topic:
            lesson = lesson_for(level, topic)
            if lesson:
                kb = InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text="Почати вправи ➡️", callback_data=f"lessonstart:{topic}")],
                    [InlineKeyboardButton(text="↩️ До тем", callback_data="learning")],
                ])
                await c.message.edit_text(lesson, reply_markup=kb)
                await state.update_data(pending_topic=topic, pending_level=level)
                return
        items=choose(level,10,topic)
    if not items:
        await c.message.edit_text(f"Для рівня {level} поки немає завдань за цією темою.",reply_markup=home_kb()); return
    sid=database.create_session(c.from_user.id,kind)
    await state.clear(); await state.update_data(items=[x["id"] for x in items],index=0,correct=0,session_id=sid,kind=kind,errors=[],user_id=c.from_user.id,last_action_ts=datetime.now(timezone.utc).timestamp(),visual_shown=False)
    await show(c.message,state)

def home_kb(): return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🏠 У меню",callback_data="menu:home")]])

async def show(message,state):
    data=await state.get_data(); idx=data["index"]; ex=exercise_by_id(data["items"][idx]); kind=data["kind"]
    prompt=ex["prompt"]
    if ex.get("prompt_uk"): prompt+=f"\n\n{ex['prompt_uk']}"
    text=f"{idx+1}/{len(data['items'])} · {ex['level']} · {ex['topic']}\n\n{prompt}"
    if ex["type"]=="fill_blank":
        await state.update_data(waiting_text=True)
        await state.set_state(LearningStates.fill_blank)
        sent=await message.answer(text+"\n\nНапиши відповідь:",reply_markup=home_kb())
        await state.update_data(question_message_id=sent.message_id); return
    if ex["type"]=="build_sentence":
        tiles=ex["options"][:]; random.shuffle(tiles)
        kb=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=w,callback_data=f"tile:{i}") for i,w in enumerate(tiles)],[InlineKeyboardButton(text="✅ Перевірити",callback_data="submit_build")]])
        await state.update_data(tiles=tiles,selected=[])
    else:
        opts=ex["options"][:]; random.shuffle(opts)
        kb=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=x,callback_data=f"answer:{opts.index(x)}")] for x in opts]+[[InlineKeyboardButton(text="🏠 У меню",callback_data="menu:home")]])
        await state.update_data(shown_options=opts)
    if ex["type"]=="build_sentence":
        kb.inline_keyboard.append([InlineKeyboardButton(text="🏠 У меню",callback_data="menu:home")])
    sent=await message.answer(text,reply_markup=kb)
    await state.update_data(question_message_id=sent.message_id)

async def record(c:CallbackQuery,state:FSMContext,answer:str):
    async with answer_locks[c.from_user.id]:
        data=await state.get_data()
        if not data.get("items") or c.message.message_id!=data.get("question_message_id"):
            await c.answer("Це завдання вже неактивне."); return
        if data.get("answered"): await c.answer("Вже зараховано"); return
        ex=exercise_by_id(data["items"][data["index"]]); kind=data["kind"]
        good=is_correct(ex,answer)
        seconds=int(min(120,max(0,datetime.now(timezone.utc).timestamp()-data.get("last_action_ts",datetime.now(timezone.utc).timestamp()))))
        database.record_attempt(c.from_user.id,ex["id"],data["session_id"],good,seconds)
        correct=data["correct"]+int(good); errors=data["errors"][:]
        if not good: errors.append(ex["id"])
        await state.update_data(answered=True,correct=correct,errors=errors,last_action_ts=datetime.now(timezone.utc).timestamp())
    await c.answer("✅" if good else "❌")
    if kind=="test": await advance(c,state); return
    await present_feedback(c.message,state,data,ex,good,callback=c)

def feedback_text(ex:dict,good:bool)->str:
    result="✅ Правильно!" if good else f"❌ Правильна відповідь: {ex['answer']}"
    return result+f"\n\n{ex['explanation_uk']}"

def feedback_kb()->InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="Далі ➡️",callback_data="next")],[InlineKeyboardButton(text="🏠 У меню",callback_data="menu:home")]])

async def present_feedback(message:Message,state:FSMContext,data:dict,ex:dict,good:bool,callback:CallbackQuery|None=None)->None:
    response=feedback_text(ex,good)
    image_path=Path(__file__).resolve().parents[1]/ex.get("visual","")
    if ex.get("visual") and not data.get("visual_shown") and image_path.is_file():
        if callback:
            await message.edit_text("Відповідь зарахована. Пояснення дивись на картці нижче.")
        else:
            await message.bot.edit_message_text("Відповідь зарахована. Пояснення дивись на картці нижче.",chat_id=message.chat.id,message_id=data["question_message_id"])
        photo=await message.bot.send_photo(message.chat.id,FSInputFile(image_path),caption=response,reply_markup=feedback_kb())
        await state.update_data(question_message_id=photo.message_id,visual_shown=True)
    elif callback:
        await message.edit_text(response,reply_markup=feedback_kb())
    else:
        sent=await message.answer(response,reply_markup=feedback_kb())
        await state.update_data(question_message_id=sent.message_id)

@router.callback_query(F.data.startswith("answer:"))
async def option(c:CallbackQuery,state:FSMContext):
    data=await state.get_data(); opts=data.get("shown_options",[])
    try: i=int(c.data.split(":",1)[1])
    except (ValueError,IndexError): await c.answer("Ця кнопка неактивна."); return
    if i>=len(opts): await c.answer("Завдання вже неактивне"); return
    await record(c,state,opts[i])

@router.callback_query(F.data.startswith("tile:"))
async def tile(c:CallbackQuery,state:FSMContext):
    d=await state.get_data(); chosen=d.get("selected",[])
    if not d.get("items") or c.message.message_id!=d.get("question_message_id"):
        await c.answer("Це завдання вже неактивне."); return
    try: i=int(c.data.split(":",1)[1])
    except (ValueError,IndexError): await c.answer("Ця кнопка неактивна."); return
    if i<len(d.get("tiles",[])) and i not in chosen:
        chosen.append(i); await state.update_data(selected=chosen)
        selected=" ".join(d["tiles"][x] for x in chosen)
        base=(c.message.text or "").split("\n\n🧩 ",1)[0]
        await c.message.edit_text(base+f"\n\n🧩 {selected}",reply_markup=c.message.reply_markup)
    await c.answer()

@router.callback_query(F.data=="submit_build")
async def build(c:CallbackQuery,state:FSMContext):
    d=await state.get_data()
    if not d.get("tiles"): await c.answer("Це завдання вже неактивне."); return
    await record(c,state," ".join(d["tiles"][x] for x in d.get("selected",[])))

@router.message(LearningStates.fill_blank,F.text)
async def fill_blank(m:Message,state:FSMContext):
    async with answer_locks[m.from_user.id]:
        d=await state.get_data()
        if not d.get("waiting_text"): return
        ex=exercise_by_id(d["items"][d["index"]]); good=is_correct(ex,m.text or "")
        seconds=int(min(120,max(0,datetime.now(timezone.utc).timestamp()-d.get("last_action_ts",datetime.now(timezone.utc).timestamp()))))
        database.record_attempt(m.from_user.id,ex["id"],d["session_id"],good,seconds)
        await state.set_state(None)
        errors=d["errors"][:]
        if not good: errors.append(ex["id"])
        await state.update_data(waiting_text=False,answered=True,correct=d["correct"]+int(good),errors=errors,last_action_ts=datetime.now(timezone.utc).timestamp())
        kind=d["kind"]
    if kind=="test": await next_from_message(m,state); return
    await present_feedback(m,state,d,ex,good)

async def next_from_message(m,state):
    d=await state.get_data(); d["index"]+=1; await state.update_data(index=d["index"],answered=False)
    if d["index"]>=len(d["items"]): await finish_message(m,state); return
    await m.bot.edit_message_reply_markup(chat_id=m.chat.id,message_id=d["question_message_id"],reply_markup=None)
    await show(m,state)

async def advance(c:CallbackQuery,state:FSMContext):
    d=await state.get_data(); d["index"]+=1; await state.update_data(index=d["index"],answered=False)
    if d["index"]>=len(d["items"]): await finish(c,state); return
    await c.message.edit_reply_markup(reply_markup=None)
    await show(c.message,state)

@router.callback_query(F.data=="next")
async def next_question(c:CallbackQuery,state:FSMContext):
    d=await state.get_data()
    if not d.get("items") or c.message.message_id!=d.get("question_message_id"):
        await c.answer("Це завдання вже неактивне."); return
    await c.answer(); await advance(c,state)

@router.callback_query(F.data.startswith(("topic:","quiz:")))
async def topic_selected(c:CallbackQuery,state:FSMContext):
    await c.answer()
    await launch(c,state,"test" if c.data.startswith("quiz:") else "learning")

@router.callback_query(F.data.startswith("lessonstart:"))
async def start_lesson_exercises(c:CallbackQuery,state:FSMContext):
    await c.answer()
    topic=c.data.split(":",1)[1]
    data=await state.get_data()
    if data.get("pending_topic") != topic:
        await c.message.answer("Відкрий тему зі списку ще раз.",reply_markup=home_kb()); return
    level=data["pending_level"]
    items=choose(level,10,topic)
    if not items:
        await c.message.edit_text("Для цієї теми поки немає вправ.",reply_markup=home_kb()); return
    sid=database.create_session(c.from_user.id,"learning")
    await state.clear(); await state.update_data(items=[x["id"] for x in items],index=0,correct=0,session_id=sid,kind="learning",errors=[],user_id=c.from_user.id,last_action_ts=datetime.now(timezone.utc).timestamp(),visual_shown=False)
    await show(c.message,state)

async def finish(c,state):
    d=await state.get_data(); database.finish_session(d["session_id"],d["correct"])
    pct=round(d["correct"]*100/len(d["items"]))
    kind=d["kind"]; title={"learning":"Навчання","test":"Тестування","review":"Повторення"}.get(kind,kind)
    text=f"🏁 {title} завершено\nРезультат: {d['correct']}/{len(d['items'])} ({pct}%)."
    if kind=="test" and d["errors"]:
        text+="\n\nРозбір помилок:"
        for eid in d["errors"]:
            ex=exercise_by_id(eid); text+=f"\n• {ex['answer']} — {ex['explanation_uk']}"
    kb=home_kb()
    if kind=="learning" and d["errors"]:
        text+="\n\nМожеш повторити помилки."
        kb=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔁 Повторити помилки",callback_data=f"mistakes:{d['session_id']}")],[InlineKeyboardButton(text="🏠 У меню",callback_data="menu:home")]])
    await edit_result_message(c.message,text,kb)
    await state.clear()

async def edit_result_message(message:Message,text:str,kb:InlineKeyboardMarkup)->None:
    """Finish on either a text message or the photo card used by A1 lessons."""
    if message.photo:
        await message.edit_caption(text,reply_markup=kb)
    else:
        await message.edit_text(text,reply_markup=kb)

async def finish_message(m,state):
    d=await state.get_data(); database.finish_session(d["session_id"],d["correct"])
    text=f"🏁 Завершено: {d['correct']}/{len(d['items'])}."
    if d["kind"]=="test":
        text+="\nПояснення до помилок:"
        for eid in d["errors"]:
            ex=exercise_by_id(eid); text+=f"\n• {ex['answer']} — {ex['explanation_uk']}"
    await m.answer(text,reply_markup=home_kb()); await state.clear()

@router.callback_query(F.data.startswith("mistakes:"))
async def repeat_mistakes(c:CallbackQuery,state:FSMContext):
    await c.answer()
    try: session_id=int(c.data.split(":",1)[1])
    except (ValueError,IndexError):
        await c.message.answer("Не вдалося відкрити повторення.",reply_markup=home_kb()); return
    with database.connect() as db:
        rows=db.execute("SELECT DISTINCT exercise_id FROM attempts WHERE user_id=? AND session_id=? AND correct=0",(c.from_user.id,session_id)).fetchall()
    ids=[x["exercise_id"] for x in rows if exercise_by_id(x["exercise_id"])]
    if not ids:
        await c.message.edit_text("Не знайшов помилок для повторення.",reply_markup=home_kb()); return
    sid=database.create_session(c.from_user.id,"review")
    await state.clear(); await state.update_data(items=ids,index=0,correct=0,session_id=sid,kind="review",errors=[],user_id=c.from_user.id,last_action_ts=datetime.now(timezone.utc).timestamp(),visual_shown=False)
    await show(c.message,state)
