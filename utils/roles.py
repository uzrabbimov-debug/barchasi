import logging

from config import ADMINS
from database.db import db

logger = logging.getLogger(__name__)


def is_super_admin(user_id: int) -> bool:
    """Bosh admin — .env dagi ADMINS ro'yxatidagilar. To'liq huquq."""
    return user_id in ADMINS


async def is_admin(user_id: int) -> bool:
    """Bosh admin yoki bosh admin tomonidan qo'shilgan oddiy admin."""
    if user_id in ADMINS:
        return True
    return await db.is_db_admin(user_id)
