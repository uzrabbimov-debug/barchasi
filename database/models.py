from dataclasses import dataclass, asdict
from typing import Optional, Any, Dict
from datetime import datetime


# =========================
# BASE MODEL
# =========================
@dataclass(slots=True)
class BaseModel:
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


# =========================
# MOVIE ENTITY
# =========================
@dataclass(slots=True)
class Movie(BaseModel):
    id: Optional[int]
    code: str
    file_id: str
    file_type: str = "video"
    created_at: Optional[str] = None

    def __post_init__(self):
        self.code = self.code.strip().upper()

        if not self.code:
            raise ValueError("Movie code cannot be empty")

        if not self.file_id:
            raise ValueError("file_id cannot be empty")


# =========================
# USER ENTITY
# =========================
@dataclass(slots=True)
class User(BaseModel):
    id: int
    created_at: Optional[str] = None


# =========================
# DTOs
# =========================
@dataclass(slots=True)
class MovieCreate:
    code: str
    file_id: str
    file_type: str = "video"

    def normalize(self):
        self.code = self.code.strip().upper()
        return self


@dataclass(slots=True)
class MovieResponse(BaseModel):
    id: int
    code: str
    file_id: str
    created_at: Optional[str] = None


# =========================
# MAPPERS (SAFE VERSION)
# =========================
def movie_from_row(row) -> Optional[Movie]:
    """
    DB row (aiosqlite.Row) -> Movie
    SAFE: works with column names
    """
    if not row:
        return None

    return Movie(
        id=row["id"],
        code=row["code"],
        file_id=row["file_id"],
        created_at=row["created_at"]
    )


def movie_to_response(movie: Movie) -> MovieResponse:
    return MovieResponse(
        id=movie.id,
        code=movie.code,
        file_id=movie.file_id,
        created_at=movie.created_at
    )


# =========================
# OPTIONAL VALIDATION UTILS
# =========================
def validate_code(code: str) -> str:
    code = code.strip().upper()

    if len(code) < 2:
        raise ValueError("Invalid code")

    return code


def now_str() -> str:
    return datetime.utcnow().isoformat()
