import asyncio
from datetime import datetime
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from supabase import create_client, Client
from apscheduler.schedulers.asyncio import AsyncIOScheduler

# --- НАСТРОЙКИ ---
API_TOKEN = '8052982629:AAEJKnF74B-Zy7UT8Z8XI7UQ4C-NN-5Nshg'
SUPABASE_URL = 'https://wakodyjwkwohwvelwxnk.supabase.co'
SUPABASE_KEY = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Indha29keWp3a3dvaHd2ZWx3eG5rIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzI1NTIwMjYsImV4cCI6MjA4ODEyODAyNn0.Rsw-_TUhpq7Xzkce6Pgi-rDRzFZ4PxsFPA9lhVreIDA'
ADMIN_ID = 1870291778  # Твой ID

bot = Bot(token=API_TOKEN)
dp = Dispatcher()
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
scheduler = AsyncIOScheduler(timezone="Europe/Moscow")


# --- ФУНКЦИЯ ПОЛУЧЕНИЯ ПЛАНА ---
async def send_daily_plan(chat_id):
    today = datetime.now().strftime("%Y-%m-%d")

    # Запрос к Supabase
    response = supabase.table("oge_schedule").select("*").eq("date_str", today).execute()

    if response.data:
        plan = response.data[0]

        # Красиво оформляем основной блок (заменяем 1., 2. на иконки)
        main_tasks = plan['main_task'].replace("1.", "🔴").replace("2.", "🟡").replace("3.", "🟢")

        message = (
            f"⚔️ <b>ДЕНЬ БИТВЫ: {today}</b>\n"
            f"━━━━━━━━━━━━━━━━━━\n"
            f"🎯 <b>ЦЕЛЬ:</b> <pre>{plan['subjects'].upper()}</pre>\n\n"
            f"🛰 <b>БЛИЦ-ЗАДАНИЕ (В ДОРОГЕ):</b>\n"
            f"└ <i>{plan['commute_task']}</i>\n\n"
            f"🏗 <b>ГЛАВНЫЙ КАЧ (18:30):</b>\n"
            f"{main_tasks}\n\n"
            f"🗂 <b>АРСЕНАЛ:</b> <code>{plan['materials']}</code>\n"
            f"━━━━━━━━━━━━━━━━━━\n"
            f"👊 <b>СДЕЛАЙ ЭТО СЕЙЧАС!</b>\n"
            f"Пока остальные тупят в ТикТоке, ты строишь свое будущее. "
            f"Вечером ты будешь гордиться тем, что не слился. Го го го! 🚀"
        )
        await bot.send_message(chat_id, message, parse_mode="HTML")
    else:
        # Если в базе пусто (например, выходной или конец плана)
        await bot.send_message(
            chat_id,
            "🏆 <b>ВСЁ ЧИСТО!</b>\n\nСегодня в базе задач нет. Либо ты всё разнес, либо пришло время перезарядить батарейки. "
            "Иди отдыхай, воин! ⚡️",
            parse_mode="HTML"
        )

# --- ОБРАБОТЧИКИ ---
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    # При нажатии старт бот сразу определяет день и выдает план
    await message.answer("Привет! Определение даты... 🔍")
    await send_daily_plan(message.from_user.id)
    await message.answer("Я буду присылать тебе такие напоминалки каждый день в 07:00.")


@dp.message(Command("today"))
async def cmd_today(message: types.Message):
    await send_daily_plan(message.from_user.id)


# --- ЗАПУСК ---
async def main():
    # Авто-рассылка в 7 утра
    scheduler.add_job(
        lambda: asyncio.create_task(send_daily_plan(ADMIN_ID)),
        "cron",
        hour=7,
        minute=0
    )
    scheduler.start()
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())