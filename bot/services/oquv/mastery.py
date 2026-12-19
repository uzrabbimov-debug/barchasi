"""Assessment validity and mastery; response time is deliberately irrelevant."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Natija:
    countable: bool
    passed: bool
    score: float


def baholash(*, kind: str, terminal: str, intended: int, planned: int,
             answered: int, independent: int, correct: int) -> Natija:
    """Only a full intended assessment or a genuine five-error stop counts.

    Intended size is frozen before quota/filter shortening. A topic assessment
    needs at least ten independent questions; a short content pool is practice.
    Early stop uses the intended denominator so unanswered items cannot inflate
    the score. Historical mastery is retained by the finalization service.
    """
    valid = (kind in {'mavzu', 'qism'} and intended >= 10 and planned >= intended
             and 0 <= correct <= independent <= answered <= planned)
    complete = terminal == 'COMPLETED' and independent >= intended
    early = terminal == 'EARLY_STOP' and independent - correct >= 5
    countable = valid and (complete or early)
    denominator = intended if early else independent
    score = correct * 100 / denominator if denominator else 0.0
    return Natija(countable, countable and not early and correct * 100 >= independent * 80,
                  round(score, 2))
