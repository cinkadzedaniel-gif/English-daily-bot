from aiogram import Bot, Dispatcher
from dotenv import load_dotenv
import os 
import asyncio
from handlers.start import start_router

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


dp.include_router(start_router)

async def main():
    print("БОТ ЗАПУСТИВСЯ!!")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())