"""
Makler CRM - Root entry point (for platforms that auto-detect main.py)
"""
import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    print("🚀 Makler CRM Telegram Bot işə düşür...")
    from bot.main import main as bot_main
    asyncio.run(bot_main())
