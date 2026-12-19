"""Bloklangan foydalanuvchilar — xotirada (har update'da DB so'rovini kamaytirish uchun)."""

_blocked: set[int] = set()


def is_blocked(user_id: int) -> bool:
    return user_id in _blocked


def block(user_id: int) -> None:
    _blocked.add(user_id)


def unblock(user_id: int) -> None:
    _blocked.discard(user_id)


async def load(db) -> None:
    _blocked.clear()
    for uid in await db.get_blocked_ids():
        _blocked.add(uid)
