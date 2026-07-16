from enum import Enum
from pydantic import Field as PydanticField
from typing import List, Optional, Any
import uuid
from sqlmodel import SQLModel, Field, Relationship, JSON
import sqlalchemy.types as types


class LetterStatus(str, Enum):
    CORRET = "correct"
    MISPLACED = "misplaced"
    INCORRECT = "incorrect"


class GameStatus(str, Enum):
    PENDING = "pending"
    WON = "won"
    LOST = "lost"


class LatterFeedback(SQLModel):
    status: LetterStatus
    letter: str



class FeedbackJSONType(types.TypeDecorator):
    impl = JSON

    def process_bind_param(self, value: Any, dialect: Any) -> Any:
        if value is None:
            return None

        if isinstance(value, list):
            return [
                item.model_dump() if isinstance(item, SQLModel) else item
                for item in value
            ]
        return value

    def process_result_value(self, value: Any, dialect: Any) -> Any:
        if value is None:
            return None
        if isinstance(value, list):
            return [
                LatterFeedback(**item) if isinstance(item, dict) else item
                for item in value
            ]
        return value


class GuessResult(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    guess: str


    feedback: List[LatterFeedback] = Field(sa_type=FeedbackJSONType, nullable=False)

    game_id: uuid.UUID = Field(foreign_key="gamesession.id")
    game: "GameSession" = Relationship(back_populates="attempts")


class GameSession(SQLModel, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    target_word: str
    max_attempts: int = 6
    status: GameStatus = GameStatus.PENDING

    attempts: List[GuessResult] = Relationship(
        back_populates="game",
        sa_relationship_kwargs={"cascade": "all, delete"}
    )

    @property
    def attempts_count(self) -> int:
        return len(self.attempts)

    @property
    def remaining_attempts(self) -> int:
        return self.max_attempts - self.attempts_count