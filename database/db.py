import logging
import os
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

import aiosqlite

from config import DB_PATH

logger = logging.getLogger(__name__)


class Database:
    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self._conn: Optional[aiosqlite.Connection] = None

    async def connect(self) -> None:
        if self._conn:
            return

        db_dir = os.path.dirname(self.db_path)
        if db_dir:
            os.makedirs(db_dir, exist_ok=True)

        self._conn = await aiosqlite.connect(self.db_path)
        self._conn.row_factory = aiosqlite.Row
        await self._conn.execute("PRAGMA journal_mode=WAL;")
        await self._conn.execute("PRAGMA foreign_keys=ON;")
        logger.info("Database connected: %s", self.db_path)

    async def close(self) -> None:
        if self._conn:
            await self._conn.close()
            self._conn = None
            logger.info("Database closed")

    async def init_db(self) -> None:
        await self.connect()

        await self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_id INTEGER UNIQUE,
                username TEXT,
                full_name TEXT,
                gender TEXT,
                premium_until TEXT,
                premium_reminded TEXT,
                blocked INTEGER DEFAULT 0,
                created_at TEXT
            )
            """
        )
        await self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS movies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT UNIQUE NOT NULL,
                file_id TEXT NOT NULL,
                file_type TEXT,
                title TEXT,
                category TEXT,
                views INTEGER DEFAULT 0,
                paid INTEGER DEFAULT 0,
                auto_delete_min INTEGER DEFAULT 0,
                age_limit INTEGER DEFAULT 0,
                created_at TEXT
            )
            """
        )
        await self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS movie_parts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT NOT NULL,
                part_number INTEGER NOT NULL,
                file_id TEXT NOT NULL,
                file_type TEXT,
                created_at TEXT
            )
            """
        )
        await self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS admins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_id INTEGER UNIQUE NOT NULL,
                full_name TEXT,
                added_by INTEGER,
                created_at TEXT
            )
            """
        )
        await self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS channels (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                link TEXT,
                created_at TEXT
            )
            """
        )
        await self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS contests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT,
                winners TEXT,
                created_at TEXT
            )
            """
        )
        await self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT
            )
            """
        )
        await self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS purchases (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                code TEXT NOT NULL,
                created_at TEXT
            )
            """
        )
        await self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS last_broadcast (
                user_id INTEGER,
                message_id INTEGER
            )
            """
        )
        await self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS join_requests (
                user_id INTEGER,
                chat_id INTEGER
            )
            """
        )
        await self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_id INTEGER,
                movie_code TEXT,
                rating INTEGER,
                message TEXT,
                feedback_type TEXT,
                created_at TEXT
            )
            """
        )
        await self._migrate_table("users", {
            "telegram_id": "INTEGER",
            "username": "TEXT",
            "full_name": "TEXT",
            "gender": "TEXT",
            "premium_until": "TEXT",
            "premium_reminded": "TEXT",
            "blocked": "INTEGER",
            "created_at": "TEXT",
        })
        await self._migrate_table("movies", {
            "code": "TEXT",
            "file_id": "TEXT",
            "file_type": "TEXT",
            "title": "TEXT",
            "category": "TEXT",
            "views": "INTEGER",
            "paid": "INTEGER",
            "auto_delete_min": "INTEGER",
            "age_limit": "INTEGER",
            "created_at": "TEXT",
        })
        await self._migrate_table("feedback", {
            "telegram_id": "INTEGER",
            "movie_code": "TEXT",
            "rating": "INTEGER",
            "message": "TEXT",
            "feedback_type": "TEXT",
            "created_at": "TEXT",
        })
        await self._conn.execute(
            "UPDATE users SET telegram_id = id WHERE telegram_id IS NULL"
        )
        await self._conn.execute(
            "UPDATE users SET created_at = ? WHERE created_at IS NULL",
            (self._now(),),
        )
        await self._conn.execute(
            "UPDATE users SET blocked = 0 WHERE blocked IS NULL"
        )
        await self._conn.execute(
            "UPDATE movies SET file_type = 'video' WHERE file_type IS NULL"
        )
        await self._conn.execute(
            "UPDATE movies SET paid = 0 WHERE paid IS NULL"
        )
        await self._conn.execute(
            "UPDATE movies SET created_at = ? WHERE created_at IS NULL",
            (self._now(),),
        )
        await self._conn.execute(
            "UPDATE movies SET views = 0 WHERE views IS NULL"
        )
        await self._conn.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_users_telegram_id ON users(telegram_id)"
        )
        await self._conn.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_movies_code ON movies(code)"
        )
        await self._conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_feedback_movie_code ON feedback(movie_code)"
        )
        await self._conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_feedback_telegram_id ON feedback(telegram_id)"
        )
        await self._conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_movie_parts_code ON movie_parts(code)"
        )
        await self._conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_purchases_user_code ON purchases(user_id, code)"
        )
        await self._conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_join_requests ON join_requests(user_id, chat_id)"
        )
        await self._conn.commit()
        logger.info("Database initialized")

    async def init(self) -> None:
        await self.init_db()

    async def _migrate_table(self, table: str, columns: Dict[str, str]) -> None:
        cursor = await self._conn.execute(f"PRAGMA table_info({table})")
        existing = {row["name"] for row in await cursor.fetchall()}

        for column, definition in columns.items():
            if column not in existing:
                await self._conn.execute(
                    f"ALTER TABLE {table} ADD COLUMN {column} {definition}"
                )
                logger.info("Added column %s.%s", table, column)

    @staticmethod
    def normalize_code(code: str) -> str:
        return str(code or "").strip().upper()

    @staticmethod
    def _now() -> str:
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    async def add_user(
        self,
        telegram_id: int,
        username: Optional[str] = None,
        full_name: Optional[str] = None,
    ) -> None:
        await self.connect()
        await self._conn.execute(
            """
            INSERT INTO users (telegram_id, username, full_name, created_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(telegram_id) DO UPDATE SET
                username = excluded.username,
                full_name = excluded.full_name
            """,
            (telegram_id, username, full_name, self._now()),
        )
        await self._conn.commit()

    async def add_movie(self, code: str, file_id: str, file_type: str = "video",
                        title: Optional[str] = None, category: Optional[str] = None,
                        paid: bool = False, auto_delete_min: int = 0, age_limit: int = 0) -> bool:
        await self.connect()
        code = self.normalize_code(code)
        try:
            await self._conn.execute(
                """
                INSERT INTO movies (code, file_id, file_type, title, category, views, paid, auto_delete_min, age_limit, created_at)
                VALUES (?, ?, ?, ?, ?, 0, ?, ?, ?, ?)
                """,
                (code, file_id, file_type, title, category, 1 if paid else 0, auto_delete_min, age_limit, self._now()),
            )
            await self._conn.commit()
            logger.info("Movie added: %s", code)
            return True
        except aiosqlite.IntegrityError:
            logger.warning("Duplicate movie code: %s", code)
            return False

    async def add_movie_with_parts(self, code: str, parts: List[Dict[str, Any]],
                                   title: Optional[str] = None, category: Optional[str] = None,
                                   paid: bool = False, auto_delete_min: int = 0, age_limit: int = 0) -> bool:
        """parts: [{'file_id': ..., 'file_type': ...}, ...] tartib bo'yicha."""
        await self.connect()
        code = self.normalize_code(code)
        if not parts:
            return False
        try:
            first = parts[0]
            await self._conn.execute(
                """
                INSERT INTO movies (code, file_id, file_type, title, category, views, paid, auto_delete_min, age_limit, created_at)
                VALUES (?, ?, ?, ?, ?, 0, ?, ?, ?, ?)
                """,
                (code, first["file_id"], first.get("file_type", "video"), title, category,
                 1 if paid else 0, auto_delete_min, age_limit, self._now()),
            )
            for index, part in enumerate(parts, start=1):
                await self._conn.execute(
                    """
                    INSERT INTO movie_parts (code, part_number, file_id, file_type, created_at)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (code, index, part["file_id"], part.get("file_type", "video"), self._now()),
                )
            await self._conn.commit()
            logger.info("Series movie added: %s (%d parts)", code, len(parts))
            return True
        except aiosqlite.IntegrityError:
            await self._conn.rollback()
            logger.warning("Duplicate movie code: %s", code)
            return False

    async def get_movie_parts(self, code: str) -> List[Dict[str, Any]]:
        await self.connect()
        cursor = await self._conn.execute(
            """
            SELECT part_number, file_id, file_type
            FROM movie_parts
            WHERE code = ?
            ORDER BY part_number
            """,
            (self.normalize_code(code),),
        )
        return [dict(row) for row in await cursor.fetchall()]

    async def movie_exists(self, code: str) -> bool:
        await self.connect()
        cursor = await self._conn.execute(
            "SELECT 1 FROM movies WHERE code = ? LIMIT 1",
            (self.normalize_code(code),),
        )
        return await cursor.fetchone() is not None

    async def get_movie_by_code(self, code: str) -> Optional[Dict[str, Any]]:
        await self.connect()
        cursor = await self._conn.execute(
            """
            SELECT id, code, file_id, file_type, title, category,
                   COALESCE(views, 0) AS views, COALESCE(paid, 0) AS paid,
                   COALESCE(auto_delete_min, 0) AS auto_delete_min, COALESCE(age_limit, 0) AS age_limit, created_at,
                   COALESCE(broken, 0) AS broken
            FROM movies
            WHERE code = ?
            """,
            (self.normalize_code(code),),
        )
        row = await cursor.fetchone()
        return dict(row) if row else None

    async def get_movies_paginated(
        self, page: int = 1, per_page: int = 5
    ) -> List[Dict[str, Any]]:
        await self.connect()
        page = max(page, 1)
        offset = (page - 1) * per_page
        cursor = await self._conn.execute(
            """
            SELECT id, code, file_id, file_type, title, created_at
            FROM movies
            ORDER BY id DESC
            LIMIT ? OFFSET ?
            """,
            (per_page, offset),
        )
        return [dict(row) for row in await cursor.fetchall()]

    async def delete_movie_by_code(self, code: str) -> bool:
        await self.connect()
        code = self.normalize_code(code)
        cursor = await self._conn.execute(
            "DELETE FROM movies WHERE code = ?",
            (code,),
        )
        await self._conn.execute(
            "DELETE FROM movie_parts WHERE code = ?",
            (code,),
        )
        await self._conn.commit()
        deleted = cursor.rowcount > 0
        if deleted:
            logger.info("Movie deleted: %s", code)
        return deleted

    async def count_users(self) -> int:
        await self.connect()
        cursor = await self._conn.execute("SELECT COUNT(*) AS count FROM users")
        row = await cursor.fetchone()
        return int(row["count"]) if row else 0

    async def count_movies(self) -> int:
        await self.connect()
        cursor = await self._conn.execute("SELECT COUNT(*) AS count FROM movies")
        row = await cursor.fetchone()
        return int(row["count"]) if row else 0

    async def increment_views(self, code: str) -> None:
        await self.connect()
        await self._conn.execute(
            "UPDATE movies SET views = COALESCE(views, 0) + 1 WHERE code = ?",
            (self.normalize_code(code),),
        )
        await self._conn.commit()

    async def get_top_movies(self, limit: int = 10) -> List[Dict[str, Any]]:
        await self.connect()
        cursor = await self._conn.execute(
            """
            SELECT id, code, title, category, COALESCE(views, 0) AS views
            FROM movies
            WHERE COALESCE(broken, 0) = 0
            ORDER BY COALESCE(views, 0) DESC, id DESC
            LIMIT ?
            """,
            (limit,),
        )
        return [dict(row) for row in await cursor.fetchall()]

    async def search_movies_by_title(self, query: str, limit: int = 20) -> List[Dict[str, Any]]:
        await self.connect()
        like = f"%{query.strip().lower()}%"
        cursor = await self._conn.execute(
            """
            SELECT id, code, title, COALESCE(views, 0) AS views
            FROM movies
            WHERE title IS NOT NULL AND LOWER(title) LIKE ?
            ORDER BY COALESCE(views, 0) DESC, id DESC
            LIMIT ?
            """,
            (like, limit),
        )
        return [dict(row) for row in await cursor.fetchall()]

    async def get_categories(self) -> List[Dict[str, Any]]:
        await self.connect()
        cursor = await self._conn.execute(
            """
            SELECT COALESCE(category, 'other') AS category, COUNT(*) AS count
            FROM movies
            WHERE COALESCE(broken, 0) = 0
            GROUP BY COALESCE(category, 'other')
            ORDER BY count DESC
            """
        )
        return [dict(row) for row in await cursor.fetchall()]

    async def get_movies_by_category(self, category: str, limit: int = 30) -> List[Dict[str, Any]]:
        await self.connect()
        cursor = await self._conn.execute(
            """
            SELECT id, code, title, COALESCE(views, 0) AS views
            FROM movies
            WHERE COALESCE(category, 'other') = ? AND COALESCE(broken, 0) = 0
            ORDER BY COALESCE(views, 0) DESC, id DESC
            LIMIT ?
            """,
            (category, limit),
        )
        return [dict(row) for row in await cursor.fetchall()]

    async def get_latest_movies(self, limit: int = 5) -> List[Dict[str, Any]]:
        await self.connect()
        cursor = await self._conn.execute(
            """
            SELECT id, code, file_id, file_type, title, created_at
            FROM movies
            WHERE COALESCE(broken, 0) = 0
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        )
        return [dict(row) for row in await cursor.fetchall()]

    async def get_all_users(self) -> List[Dict[str, Any]]:
        await self.connect()
        cursor = await self._conn.execute(
            """
            SELECT id, telegram_id, username, full_name, gender, created_at
            FROM users
            ORDER BY id DESC
            """
        )
        return [dict(row) for row in await cursor.fetchall()]

    async def get_all_user_ids(self, gender: Optional[str] = None) -> List[int]:
        await self.connect()
        if gender in ("male", "female"):
            cursor = await self._conn.execute(
                """
                SELECT telegram_id
                FROM users
                WHERE telegram_id IS NOT NULL AND gender = ?
                ORDER BY id DESC
                """,
                (gender,),
            )
        else:
            cursor = await self._conn.execute(
                """
                SELECT telegram_id
                FROM users
                WHERE telegram_id IS NOT NULL
                ORDER BY id DESC
                """
            )
        return [int(row["telegram_id"]) for row in await cursor.fetchall()]

    async def get_user_by_telegram_id(self, telegram_id: int) -> Optional[Dict[str, Any]]:
        await self.connect()
        cursor = await self._conn.execute(
            """
            SELECT id, telegram_id, username, full_name, gender, premium_until, blocked, created_at
            FROM users
            WHERE telegram_id = ?
            """,
            (telegram_id,),
        )
        row = await cursor.fetchone()
        return dict(row) if row else None

    async def get_user_by_username(self, username: str) -> Optional[Dict[str, Any]]:
        await self.connect()
        username = username.strip().lstrip("@").lower()
        cursor = await self._conn.execute(
            """
            SELECT id, telegram_id, username, full_name, gender, premium_until, blocked, created_at
            FROM users
            WHERE LOWER(username) = ?
            """,
            (username,),
        )
        row = await cursor.fetchone()
        return dict(row) if row else None

    async def set_blocked(self, telegram_id: int, value: bool = True) -> None:
        await self.connect()
        await self._conn.execute(
            "UPDATE users SET blocked = ? WHERE telegram_id = ?",
            (1 if value else 0, telegram_id),
        )
        await self._conn.commit()

    async def is_blocked(self, telegram_id: int) -> bool:
        await self.connect()
        cursor = await self._conn.execute(
            "SELECT blocked FROM users WHERE telegram_id = ?",
            (telegram_id,),
        )
        row = await cursor.fetchone()
        return bool(row and row["blocked"])

    async def get_blocked_ids(self) -> List[int]:
        await self.connect()
        cursor = await self._conn.execute(
            "SELECT telegram_id FROM users WHERE blocked = 1 AND telegram_id IS NOT NULL"
        )
        return [int(row["telegram_id"]) for row in await cursor.fetchall()]

    async def set_user_gender(self, telegram_id: int, gender: str) -> None:
        await self.connect()
        await self._conn.execute(
            "UPDATE users SET gender = ? WHERE telegram_id = ?",
            (gender, telegram_id),
        )
        await self._conn.commit()

    async def get_premium_until(self, telegram_id: int) -> Optional[str]:
        await self.connect()
        cursor = await self._conn.execute(
            "SELECT premium_until FROM users WHERE telegram_id = ?",
            (telegram_id,),
        )
        row = await cursor.fetchone()
        return row["premium_until"] if row else None

    async def is_premium(self, telegram_id: int) -> bool:
        until = await self.get_premium_until(telegram_id)
        return bool(until and until > self._now())

    async def extend_premium(self, telegram_id: int, days: int) -> str:
        """Premiumni `days` kunga uzaytiradi (mavjud muddat tugamagan bo'lsa, ustiga qo'shadi)."""
        await self.connect()
        base = datetime.now()
        current = await self.get_premium_until(telegram_id)
        if current:
            try:
                current_dt = datetime.strptime(current, "%Y-%m-%d %H:%M:%S")
                if current_dt > base:
                    base = current_dt
            except ValueError:
                pass
        until = (base + timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S")
        await self._conn.execute(
            "UPDATE users SET premium_until = ?, premium_reminded = NULL WHERE telegram_id = ?",
            (until, telegram_id),
        )
        await self._conn.commit()
        return until

    async def get_expiring_premium(self, soon: str) -> List[Dict[str, Any]]:
        """premium_until hozir bilan `soon` orasida bo'lgan, hali eslatilmagan userlar."""
        await self.connect()
        cursor = await self._conn.execute(
            """
            SELECT telegram_id, premium_until
            FROM users
            WHERE telegram_id IS NOT NULL
              AND premium_until IS NOT NULL
              AND premium_until > ?
              AND premium_until <= ?
              AND (premium_reminded IS NULL OR premium_reminded <> premium_until)
            """,
            (self._now(), soon),
        )
        return [dict(row) for row in await cursor.fetchall()]

    async def mark_premium_reminded(self, telegram_id: int, until: str) -> None:
        await self.connect()
        await self._conn.execute(
            "UPDATE users SET premium_reminded = ? WHERE telegram_id = ?",
            (until, telegram_id),
        )
        await self._conn.commit()

    async def add_purchase(self, user_id: int, code: str) -> None:
        await self.connect()
        await self._conn.execute(
            "INSERT INTO purchases (user_id, code, created_at) VALUES (?, ?, ?)",
            (user_id, self.normalize_code(code), self._now()),
        )
        await self._conn.commit()

    async def add_join_request(self, user_id: int, chat_id: int) -> None:
        await self.connect()
        await self._conn.execute(
            "DELETE FROM join_requests WHERE user_id = ? AND chat_id = ?",
            (user_id, chat_id),
        )
        await self._conn.execute(
            "INSERT INTO join_requests (user_id, chat_id) VALUES (?, ?)",
            (user_id, chat_id),
        )
        await self._conn.commit()

    async def has_join_request(self, user_id: int, chat_id: int) -> bool:
        await self.connect()
        cursor = await self._conn.execute(
            "SELECT 1 FROM join_requests WHERE user_id = ? AND chat_id = ? LIMIT 1",
            (user_id, chat_id),
        )
        return await cursor.fetchone() is not None

    async def has_purchased(self, user_id: int, code: str) -> bool:
        await self.connect()
        cursor = await self._conn.execute(
            "SELECT 1 FROM purchases WHERE user_id = ? AND code = ? LIMIT 1",
            (user_id, self.normalize_code(code)),
        )
        return await cursor.fetchone() is not None

    async def count_premium(self) -> int:
        await self.connect()
        cursor = await self._conn.execute(
            "SELECT COUNT(*) AS count FROM users WHERE premium_until IS NOT NULL AND premium_until > ?",
            (self._now(),),
        )
        row = await cursor.fetchone()
        return int(row["count"]) if row else 0

    async def get_gender_counts(self) -> Dict[str, int]:
        await self.connect()
        cursor = await self._conn.execute(
            "SELECT gender, COUNT(*) AS count FROM users GROUP BY gender"
        )
        result = {"male": 0, "female": 0, "unknown": 0}
        for row in await cursor.fetchall():
            gender = row["gender"]
            if gender == "male":
                result["male"] = int(row["count"])
            elif gender == "female":
                result["female"] = int(row["count"])
            else:
                result["unknown"] += int(row["count"])
        return result

    async def add_feedback(
        self,
        telegram_id: int,
        movie_code: Optional[str] = None,
        rating: Optional[int] = None,
        message: Optional[str] = None,
        feedback_type: str = "movie",
    ) -> None:
        await self.connect()
        await self._conn.execute(
            """
            INSERT INTO feedback (
                telegram_id, movie_code, rating, message, feedback_type, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                telegram_id,
                self.normalize_code(movie_code) if movie_code else None,
                rating,
                message,
                feedback_type,
                self._now(),
            ),
        )
        await self._conn.commit()

    async def count_feedback(self) -> int:
        await self.connect()
        cursor = await self._conn.execute("SELECT COUNT(*) AS count FROM feedback")
        row = await cursor.fetchone()
        return int(row["count"]) if row else 0

    async def get_all_feedback(self) -> List[Dict[str, Any]]:
        await self.connect()
        cursor = await self._conn.execute(
            """
            SELECT
                feedback.id,
                feedback.telegram_id,
                users.username,
                users.full_name,
                feedback.movie_code,
                feedback.rating,
                feedback.message,
                feedback.feedback_type,
                feedback.created_at
            FROM feedback
            LEFT JOIN users ON users.telegram_id = feedback.telegram_id
            ORDER BY feedback.id DESC
            """
        )
        return [dict(row) for row in await cursor.fetchall()]

    async def add_admin(self, telegram_id: int, full_name: Optional[str] = None, added_by: Optional[int] = None) -> bool:
        await self.connect()
        try:
            await self._conn.execute(
                """
                INSERT INTO admins (telegram_id, full_name, added_by, created_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(telegram_id) DO UPDATE SET full_name = excluded.full_name
                """,
                (telegram_id, full_name, added_by, self._now()),
            )
            await self._conn.commit()
            logger.info("Admin added: %s", telegram_id)
            return True
        except aiosqlite.IntegrityError:
            return False

    async def remove_admin(self, telegram_id: int) -> bool:
        await self.connect()
        cursor = await self._conn.execute(
            "DELETE FROM admins WHERE telegram_id = ?",
            (telegram_id,),
        )
        await self._conn.commit()
        return cursor.rowcount > 0

    async def get_admins(self) -> List[Dict[str, Any]]:
        await self.connect()
        cursor = await self._conn.execute(
            "SELECT id, telegram_id, full_name, added_by, created_at FROM admins ORDER BY id"
        )
        return [dict(row) for row in await cursor.fetchall()]

    async def is_db_admin(self, telegram_id: int) -> bool:
        await self.connect()
        cursor = await self._conn.execute(
            "SELECT 1 FROM admins WHERE telegram_id = ? LIMIT 1",
            (telegram_id,),
        )
        return await cursor.fetchone() is not None

    async def add_channel(self, username: str, link: Optional[str] = None) -> bool:
        await self.connect()
        try:
            await self._conn.execute(
                """
                INSERT INTO channels (username, link, created_at)
                VALUES (?, ?, ?)
                ON CONFLICT(username) DO UPDATE SET link = excluded.link
                """,
                (username, link, self._now()),
            )
            await self._conn.commit()
            logger.info("Channel added: %s", username)
            return True
        except aiosqlite.IntegrityError:
            return False

    async def remove_channel(self, username: str) -> bool:
        await self.connect()
        cursor = await self._conn.execute(
            "DELETE FROM channels WHERE username = ?",
            (username,),
        )
        await self._conn.commit()
        return cursor.rowcount > 0

    async def get_channels(self) -> List[Dict[str, Any]]:
        await self.connect()
        cursor = await self._conn.execute(
            "SELECT id, username, link, created_at FROM channels ORDER BY id"
        )
        return [dict(row) for row in await cursor.fetchall()]

    async def count_channels(self) -> int:
        await self.connect()
        cursor = await self._conn.execute("SELECT COUNT(*) AS count FROM channels")
        row = await cursor.fetchone()
        return int(row["count"]) if row else 0

    async def seed_channels(self, channels: List[Dict[str, Any]]) -> None:
        """Channels jadvali bo'sh bo'lsa, .env dagi kanallar bilan to'ldiradi."""
        if not channels:
            return
        if await self.count_channels() > 0:
            return
        for channel in channels:
            await self.add_channel(channel.get("username"), channel.get("link"))
        logger.info("Channels seeded from config: %d", len(channels))

    async def add_contest(self, title: str, winners: str) -> None:
        await self.connect()
        await self._conn.execute(
            "INSERT INTO contests (title, winners, created_at) VALUES (?, ?, ?)",
            (title, winners, self._now()),
        )
        await self._conn.commit()
        logger.info("Contest added: %s", title)

    async def get_latest_contest(self) -> Optional[Dict[str, Any]]:
        await self.connect()
        cursor = await self._conn.execute(
            "SELECT id, title, winners, created_at FROM contests ORDER BY id DESC LIMIT 1"
        )
        row = await cursor.fetchone()
        return dict(row) if row else None

    async def delete_contest(self, contest_id: int) -> bool:
        await self.connect()
        cursor = await self._conn.execute(
            "DELETE FROM contests WHERE id = ?",
            (contest_id,),
        )
        await self._conn.commit()
        return cursor.rowcount > 0

    async def save_broadcast_messages(self, pairs: List[tuple]) -> None:
        await self.connect()
        await self._conn.execute("DELETE FROM last_broadcast")
        if pairs:
            await self._conn.executemany(
                "INSERT INTO last_broadcast (user_id, message_id) VALUES (?, ?)", pairs
            )
        await self._conn.commit()

    async def get_broadcast_messages(self) -> List[Dict[str, Any]]:
        await self.connect()
        cursor = await self._conn.execute("SELECT user_id, message_id FROM last_broadcast")
        return [dict(row) for row in await cursor.fetchall()]

    async def clear_broadcast_messages(self) -> None:
        await self.connect()
        await self._conn.execute("DELETE FROM last_broadcast")
        await self._conn.commit()

    async def get_setting(self, key: str, default: Optional[str] = None) -> Optional[str]:
        await self.connect()
        cursor = await self._conn.execute("SELECT value FROM settings WHERE key = ?", (key,))
        row = await cursor.fetchone()
        return row["value"] if row else default

    async def set_setting(self, key: str, value: str) -> None:
        await self.connect()
        await self._conn.execute(
            """
            INSERT INTO settings (key, value) VALUES (?, ?)
            ON CONFLICT(key) DO UPDATE SET value = excluded.value
            """,
            (key, value),
        )
        await self._conn.commit()

    def get_db_size(self) -> int:
        return os.path.getsize(self.db_path) if os.path.exists(self.db_path) else 0

    async def checkpoint(self) -> None:
        await self.connect()
        await self._conn.execute("PRAGMA wal_checkpoint(FULL);")

    async def get_movie(self, code: str) -> Optional[Dict[str, Any]]:
        return await self.get_movie_by_code(code)

    async def delete_movie(self, code: str) -> bool:
        return await self.delete_movie_by_code(code)

    async def get_all_movies(self, limit: int = 50) -> List[Dict[str, Any]]:
        await self.connect()
        cursor = await self._conn.execute(
            """
            SELECT id, code, file_id, file_type, title, created_at
            FROM movies
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        )
        return [dict(row) for row in await cursor.fetchall()]

    async def get_users_count(self) -> int:
        return await self.count_users()


    # ---- 19.12.2026: premium yangilanish (fayl nazorati, faollik, serial davomi) ----
    async def ensure_premium_schema(self) -> None:
        await self.connect()
        await self._migrate_table("movies", {"broken": "INTEGER DEFAULT 0", "checked_at": "TEXT"})
        await self._migrate_table("movie_parts", {"broken": "INTEGER DEFAULT 0"})
        await self._migrate_table("users", {"last_seen": "TEXT"})
        await self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS watch_progress (
                user_id INTEGER NOT NULL,
                code TEXT NOT NULL,
                part INTEGER NOT NULL,
                updated_at TEXT,
                PRIMARY KEY (user_id, code)
            )
            """
        )
        await self._conn.execute("CREATE INDEX IF NOT EXISTS idx_users_last_seen ON users(last_seen)")
        await self._conn.commit()

    async def get_movies_for_check(self) -> List[Dict[str, Any]]:
        await self.connect()
        cur = await self._conn.execute(
            "SELECT code, file_id, file_type, title, COALESCE(broken, 0) AS broken FROM movies ORDER BY id"
        )
        return [dict(r) for r in await cur.fetchall()]

    async def get_movie_parts_full(self, code: str) -> List[Dict[str, Any]]:
        await self.connect()
        cur = await self._conn.execute(
            "SELECT part_number, file_id, file_type, COALESCE(broken, 0) AS broken "
            "FROM movie_parts WHERE code = ? ORDER BY part_number",
            (self.normalize_code(code),),
        )
        return [dict(r) for r in await cur.fetchall()]

    async def set_movie_broken(self, code: str, value: bool) -> None:
        await self.connect()
        await self._conn.execute(
            "UPDATE movies SET broken = ?, checked_at = ? WHERE code = ?",
            (1 if value else 0, self._now(), self.normalize_code(code)),
        )
        await self._conn.commit()

    async def set_part_broken(self, code: str, part_number: int, value: bool) -> None:
        await self.connect()
        await self._conn.execute(
            "UPDATE movie_parts SET broken = ? WHERE code = ? AND part_number = ?",
            (1 if value else 0, self.normalize_code(code), part_number),
        )
        await self._conn.commit()

    async def get_broken_movies(self) -> List[Dict[str, Any]]:
        await self.connect()
        cur = await self._conn.execute(
            "SELECT code, title, COALESCE(views, 0) AS views FROM movies "
            "WHERE COALESCE(broken, 0) = 1 ORDER BY COALESCE(views, 0) DESC"
        )
        return [dict(r) for r in await cur.fetchall()]

    async def get_broken_parts_summary(self) -> Dict[str, List[int]]:
        await self.connect()
        cur = await self._conn.execute(
            "SELECT code, part_number FROM movie_parts WHERE COALESCE(broken, 0) = 1 ORDER BY code, part_number"
        )
        out: Dict[str, List[int]] = {}
        for r in await cur.fetchall():
            out.setdefault(r["code"], []).append(r["part_number"])
        return out

    async def get_untitled_movies(self) -> List[Dict[str, Any]]:
        await self.connect()
        cur = await self._conn.execute(
            "SELECT code, title, COALESCE(views, 0) AS views, COALESCE(broken, 0) AS broken FROM movies "
            "WHERE title IS NULL OR TRIM(title) = '' ORDER BY id DESC"
        )
        return [dict(r) for r in await cur.fetchall()]

    async def get_searchable_movies(self) -> List[Dict[str, Any]]:
        await self.connect()
        cur = await self._conn.execute(
            "SELECT code, title, category, COALESCE(views, 0) AS views, COALESCE(paid, 0) AS paid "
            "FROM movies WHERE COALESCE(broken, 0) = 0"
        )
        return [dict(r) for r in await cur.fetchall()]

    async def update_movie_title(self, code: str, title: Optional[str], category: Optional[str]) -> None:
        await self.connect()
        if category:
            await self._conn.execute(
                "UPDATE movies SET title = ?, category = ? WHERE code = ?",
                (title, category, self.normalize_code(code)),
            )
        else:
            await self._conn.execute(
                "UPDATE movies SET title = ? WHERE code = ?", (title, self.normalize_code(code))
            )
        await self._conn.commit()

    async def set_movie_paid(self, code: str, paid: bool) -> None:
        await self.connect()
        await self._conn.execute(
            "UPDATE movies SET paid = ? WHERE code = ?", (1 if paid else 0, self.normalize_code(code))
        )
        await self._conn.commit()

    async def replace_movie_file(self, code: str, file_id: str, file_type: str) -> None:
        await self.connect()
        await self._conn.execute(
            "UPDATE movies SET file_id = ?, file_type = ?, broken = 0, checked_at = ? WHERE code = ?",
            (file_id, file_type, self._now(), self.normalize_code(code)),
        )
        await self._conn.commit()

    async def replace_part_file(self, code: str, part_number: int, file_id: str, file_type: str) -> bool:
        await self.connect()
        code = self.normalize_code(code)
        cur = await self._conn.execute(
            "UPDATE movie_parts SET file_id = ?, file_type = ?, broken = 0 WHERE code = ? AND part_number = ?",
            (file_id, file_type, code, part_number),
        )
        if part_number == 1:
            await self._conn.execute(
                "UPDATE movies SET file_id = ?, file_type = ?, broken = 0, checked_at = ? WHERE code = ?",
                (file_id, file_type, self._now(), code),
            )
        await self._conn.commit()
        return cur.rowcount > 0

    async def touch_user(self, telegram_id: int) -> None:
        await self.connect()
        await self._conn.execute(
            "UPDATE users SET last_seen = ? WHERE telegram_id = ?", (self._now(), telegram_id)
        )
        await self._conn.commit()

    async def count_active_since(self, since: str) -> int:
        await self.connect()
        cur = await self._conn.execute("SELECT COUNT(*) AS c FROM users WHERE last_seen >= ?", (since,))
        row = await cur.fetchone()
        return int(row["c"]) if row else 0

    async def save_progress(self, user_id: int, code: str, part: int) -> None:
        await self.connect()
        await self._conn.execute(
            """
            INSERT INTO watch_progress (user_id, code, part, updated_at) VALUES (?, ?, ?, ?)
            ON CONFLICT(user_id, code) DO UPDATE SET part = excluded.part, updated_at = excluded.updated_at
            """,
            (user_id, self.normalize_code(code), part, self._now()),
        )
        await self._conn.commit()

    async def get_progress(self, user_id: int, code: str) -> Optional[int]:
        await self.connect()
        cur = await self._conn.execute(
            "SELECT part FROM watch_progress WHERE user_id = ? AND code = ?",
            (user_id, self.normalize_code(code)),
        )
        row = await cur.fetchone()
        return int(row["part"]) if row else None

    async def get_rating_stats(self) -> Dict[str, tuple]:
        """{kod: (o'rtacha baho, baholar soni)} — faqat yulduzcha baholar."""
        await self.connect()
        cur = await self._conn.execute(
            "SELECT movie_code, AVG(rating) AS avg_r, COUNT(*) AS cnt FROM feedback "
            "WHERE feedback_type = 'rating' AND rating IS NOT NULL GROUP BY movie_code"
        )
        return {r["movie_code"]: (float(r["avg_r"]), int(r["cnt"])) for r in await cur.fetchall()}


db = Database()
