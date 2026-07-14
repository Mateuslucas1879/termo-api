from pydantic import BaseModel, Field
from typing import List,Optional
from uuid import UUID
from app.core.models import GameStatus,GuessResult

class GameStart(BaseModel):
    game_id: UUID
    max_attempts: int
    message: str

class GuessRequest(BaseModel):
    guess: str = Field(...,min_length=5,max_length=5,description="O palpite de 5 letras")

class GuessResponse(BaseModel):
    game_id: UUID
    status: GameStatus
    remaining_attempts: int
    attempts: List[GuessResult]
    target_word: Optional[str] = None
