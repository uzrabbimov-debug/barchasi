"""Mini App server ishga tushirish.
Foydalanish: python run_webapp.py
"""
import uvicorn
from bot.config import settings

if __name__ == "__main__":
    uvicorn.run(
        "webapp.server:app",
        host=settings.WEB_HOST,
        port=settings.WEB_PORT,
        reload=False,
    )
