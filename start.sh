#!/bin/bash
# Start script for Makler CRM Bot

echo "🚀 Makler CRM Bot starting..."

# Run migrations (optional)
# alembic upgrade head

# Start the bot
exec python -m bot.main