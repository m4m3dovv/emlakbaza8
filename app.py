"""
Compatibility entry point for platforms that look for app.py
"""
import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    from bot.main import main as bot_main
    asyncio.run(bot_main())
