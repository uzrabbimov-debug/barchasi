#!/bin/bash
# AI USTOZ — Linux/Mac ishga tushirish

set -e

if [ ! -f .env ]; then
    echo "HATO: .env fayli yo'q!"
    echo "cp .env.example .env"
    exit 1
fi

if [ ! -d venv ]; then
    echo "Virtual muhit yaratilmoqda..."
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
else
    source venv/bin/activate
fi

echo "Bot va WebApp ishga tushirilmoqda..."

# Background da
python run_bot.py &
BOT_PID=$!

python run_webapp.py &
WEB_PID=$!

echo "Bot PID: $BOT_PID"
echo "WebApp PID: $WEB_PID"

trap "kill $BOT_PID $WEB_PID 2>/dev/null" EXIT

wait
