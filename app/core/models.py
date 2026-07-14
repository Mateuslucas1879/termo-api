from enum import Enum
from itertools import count

from pydantic import BaseModel, Field
from typing import Optional,List
import uuid

class LetterStatus(str, Enum):
    CORRET = "corret"
    MISPLACED = "misplaced"
    INCORRECT = "incorrect"

class GameStatus(str, Enum):
    PENDING = "pending"
    WON = "won"
    LOST = "lost"

class LatterFeedback(BaseModel):
    status: LetterStatus
    letter: str

class GuessResult(BaseModel):
    guess: str
    feedback: List[LatterFeedback]

class GameSession(BaseModel):
    id: uuid.UUID = Field(default_factory=uuid.uuid4)
    target_word: str
    max_attempts: int = 6
    attempts: List[GuessResult] = Field(default_factory=list)
    status: GameStatus = GameStatus.PENDING

    @property
    def attempts_count(self) -> int:
        return len(self.attempts)

    @property
    def remaining_attempts(self) -> int:
        return self.max_attempts - self.attempts_count


class LetterFeedback:
    pass