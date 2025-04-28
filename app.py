from handlers.payments import payments_router
from settings.bot import bot, dp
from settings import logger, clear
from settings.config import get_key
from datetime import datetime
from handlers.__routers__ import sr_start
from handlers.__routers__ import auth_router
from handlers.__routers__ import students_router
from handlers.__routers__ import teachers_router
from handlers.__routers__ import admins_router
from handlers.__routers__ import page_menu_router
import asyncio
import database
from utils.tools import hash_password


async def main():
    clear()

    # Регистрируем хэндлеры
    dp.include_router(sr_start)
    dp.include_router(auth_router)
    dp.include_router(students_router)
    dp.include_router(teachers_router)
    dp.include_router(admins_router)
    dp.include_router(page_menu_router)
    dp.include_router(payments_router)

    await bot.delete_webhook(drop_pending_updates=True)
    logger.warning("Бот запущен!")
    all_admins = get_key("TELEGRAM_ADMIN").split(',')
    start_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    for admin in all_admins:
        try:
            admin = int(admin)
            await bot.send_message(chat_id=admin, text=f"Bot started at {start_time}")
        except Exception as e:
            logger.warning(f"Failed to send message to {admin}: {e}")

    await dp.start_polling(bot)


if __name__ == '__main__':
    logger.info("Запуск бота...")
    asyncio.run(main())
