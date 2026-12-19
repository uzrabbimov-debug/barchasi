import logging
import random
from typing import Optional, List

from database.db import db
from database.models import Movie, MovieCreate

logger = logging.getLogger(__name__)


class MovieService:

    # =========================
    # INTERNAL NORMALIZER
    # =========================
    @staticmethod
    def _normalize_code(code: str) -> str:
        code = str(code).strip().upper()

        if not code:
            raise ValueError("Code cannot be empty")

        return code

    # =========================
    # CREATE MOVIE
    # =========================
    @staticmethod
    async def create_movie(data: MovieCreate) -> bool:
        try:
            data = data.normalize()
            code = MovieService._normalize_code(data.code)

            if await db.movie_exists(code):
                logger.warning(f"Duplicate movie code: {code}")
                return False

            success = await db.add_movie(code, data.file_id, data.file_type)

            if success:
                logger.info(f"Movie created: {code}")

            return success

        except Exception as e:
            logger.error(f"create_movie error: {e}")
            raise

    # =========================
    # GET MOVIE BY CODE
    # =========================
    @staticmethod
    async def get_movie_by_code(code: str) -> Optional[Movie]:
        try:
            code = MovieService._normalize_code(code)

            movie_dict = await db.get_movie(code)

            if not movie_dict:
                return None

            return Movie(**movie_dict)

        except Exception as e:
            logger.error(f"get_movie_by_code error: {e}")
            raise

    # =========================
    # DELETE MOVIE
    # =========================
    @staticmethod
    async def delete_movie(code: str) -> bool:
        try:
            code = MovieService._normalize_code(code)

            deleted = await db.delete_movie(code)

            if deleted:
                logger.info(f"Movie deleted: {code}")
            else:
                logger.warning(f"Delete failed, not found: {code}")

            return deleted

        except Exception as e:
            logger.error(f"delete_movie error: {e}")
            raise

    # =========================
    # LIST MOVIES
    # =========================
    @staticmethod
    async def list_movies(limit: int = 50) -> List[Movie]:
        try:
            movies = await db.get_all_movies(limit)

            return [Movie(**m) for m in movies]

        except Exception as e:
            logger.error(f"list_movies error: {e}")
            raise

    # =========================
    # CHECK EXISTS
    # =========================
    @staticmethod
    async def exists(code: str) -> bool:
        try:
            code = MovieService._normalize_code(code)
            return await db.movie_exists(code)

        except Exception as e:
            logger.error(f"exists error: {e}")
            raise

    # =========================
    # GENERATE CODE (SAFE)
    # =========================
    @staticmethod
    async def generate_code(prefix: str = "K") -> str:
        prefix = prefix.upper()

        for _ in range(10):  # max 10 attempts
            code = f"{prefix}{random.randint(100, 9999)}"

            if not await db.movie_exists(code):
                return code

        logger.error("Failed to generate unique code")
        raise RuntimeError("Code generation failed")
