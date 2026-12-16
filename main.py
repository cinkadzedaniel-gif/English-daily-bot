import logging
from datetime import datetime
from zoneinfo import ZoneInfo
from aiogram import Bot, Dispatcher, BaseMiddleware
from aiogram.types import CallbackQuery
from dotenv import load_dotenv
import os 
import asyncio

load_dotenv()

from handlers.start import start_router
from handlers.registation import reg_router
from Test_level.test import level_router
import database
from scripts.validate_content import load_content
from routers.menu import router as menu_router
from routers.learning import router as learning_router
from routers.premium import router as premium_router

BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN is required in the environment")
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


class ThrottleMiddleware(BaseMiddleware):
    """Ignore rapid repeated Telegram updates from the same user."""
    def __init__(self): self.last={}
    async def __call__(self, handler, event, data):
        user=getattr(event,"from_user",None)
        if user:
            now=asyncio.get_running_loop().time()
            if now-self.last.get(user.id,0)<0.45:
                if isinstance(event,CallbackQuery): await event.answer()
                return None
            self.last[user.id]=now
        return await handler(event,data)

dp.message.middleware(ThrottleMiddleware())
dp.callback_query.middleware(ThrottleMiddleware())


dp.include_router(start_router)
dp.include_router(reg_router)
dp.include_router(level_router)
dp.include_router(learning_router)
dp.include_router(premium_router)
dp.include_router(menu_router)


async def reminder_loop():
    while True:
        try:
            with database.connect() as db:
                rows=db.execute("SELECT u.user_id,u.timezone,d.minutes_per_day,d.reminder_time FROM users u JOIN daily_goals d USING(user_id) WHERE d.reminder_on=1").fetchall()
            for row in rows:
                try: now=datetime.now(ZoneInfo(row["timezone"]))
                except Exception: continue
                if now.strftime("%H:%M") < (row["reminder_time"] or "23:59"): continue
                day=now.date().isoformat()
                with database.connect() as db:
                    if db.execute("SELECT 1 FROM reminder_log WHERE user_id=? AND date=?",(row["user_id"],day)).fetchone(): continue
                    activity=db.execute("SELECT seconds FROM daily_activity WHERE user_id=? AND date=?",(row["user_id"],day)).fetchone()
                    if activity and activity["seconds"]>=row["minutes_per_day"]*60: continue
                    db.execute("INSERT OR IGNORE INTO reminder_log(user_id,date) VALUES(?,?)",(row["user_id"],day))
                await bot.send_message(row["user_id"],"⏰ Час для англійської! Твоя денна ціль ще попереду.\n/menu")
        except Exception:
            logging.exception("Reminder loop failed")
        await asyncio.sleep(60)


@dp.errors()
async def global_error_handler(event):
    logging.error("Unhandled Telegram update error (%s)", type(event.exception).__name__)
    return True



async def main():
    logging.basicConfig(level=logging.INFO)
    load_content()
    database.init_db()
    reminder=asyncio.create_task(reminder_loop())
    try:
        await dp.start_polling(bot)
    finally:
        reminder.cancel()
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())


#python3 main.py
