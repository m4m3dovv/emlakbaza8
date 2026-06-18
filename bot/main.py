import asyncio
import logging
import os
import sys

# === ABSOLUTE FIRST: Load .env ===
from dotenv import load_dotenv
load_dotenv()

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import AFTER dotenv
from database.connection import init_db, check_connection
from bot.handlers import register_all_handlers
from bot.middlewares import AuthMiddleware

async def main():
    # Debug environment (safe)
    logger.info("=== MAKLER CRM BOT STARTING ===")
    logger.info(f"DB_HOST={os.getenv('DB_HOST')}")
    logger.info(f"DB_PORT={os.getenv('DB_PORT')}")
    logger.info(f"DB_NAME={os.getenv('DB_NAME')}")
    
    # Initialize database with error handling
    try:
        await init_db()
        await check_connection()
    except Exception as e:
        logger.error(f"❌ DATABASE ERROR: {e}")
        logger.error("Bot will try to continue anyway...")
        # Do not crash the entire bot

    # Redis (graceful fallback)
    redis_url = os.getenv("REDIS_URL") or f"redis://{os.getenv('REDIS_HOST', 'redis')}:{os.getenv('REDIS_PORT', '6379')}"
    
    storage = None
    try:
        import redis.asyncio as redis
        redis_client = redis.from_url(redis_url, decode_responses=True)
        from aiogram.fsm.storage.redis import RedisStorage
        storage = RedisStorage(redis_client)
        logger.info("✅ Redis storage aktivdir")
    except Exception as e:
        logger.warning(f"⚠️ Redis istifadə olunmur: {e}")
        from aiogram.fsm.storage.memory import MemoryStorage
        storage = MemoryStorage()

    bot_token = os.getenv("BOT_TOKEN")
    if not bot_token:
        logger.error("❌ BOT_TOKEN tapılmadı! .env faylını yoxlayın.")
        sys.exit(1)

    bot = Bot(
        token=bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )

    dp = Dispatcher(storage=storage)

    dp.message.middleware(AuthMiddleware())
    dp.callback_query.middleware(AuthMiddleware())

    await register_all_handlers(dp, bot)

    logger.info("🚀 Makler CRM Bot işə düşür...")
    await dp.start_polling(bot, skip_updates=True)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot dayandırıldı.")
