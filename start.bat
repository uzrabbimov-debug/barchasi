@echo off
REM AI USTOZ — Windows ishga tushirish skripti
REM Foydalanish: start.bat

echo ================================
echo  AI USTOZ - Bot + Mini App
echo ================================

if not exist .env (
    echo HATO: .env fayli yo'q!
    echo .env.example ni .env ga ko'chiring va sozlamalarni to'ldiring.
    pause
    exit /b 1
)

if not exist venv (
    echo Virtual muhit yaratilmoqda...
    python -m venv venv
    call venv\Scripts\activate
    pip install -r requirements.txt
) else (
    call venv\Scripts\activate
)

echo.
echo Bot va Mini App ishga tushirilmoqda...
echo Bot tokenini to'xtatish: Ctrl+C
echo.

start "AI USTOZ Bot" cmd /k "venv\Scripts\activate && python run_bot.py"
start "AI USTOZ WebApp" cmd /k "venv\Scripts\activate && python run_webapp.py"

echo Tayyor! Ikkita yangi terminal oynasi ochildi.
echo - Bot: polling rejimida
echo - WebApp: http://localhost:8000
pause
