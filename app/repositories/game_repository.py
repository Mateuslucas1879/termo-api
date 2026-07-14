from typing import Optional,Dict
from uuid import UUID
from app.core.models import GameSession
from app.repositories.base import GameRepository

class GameSessionRepository(GameRepository):
    def __init__(self):
        self._game = Dict[UUID,GameSession] = {}

    def save(self,game:GameSession) -> None:
        self._game[game.id] = game

    def get_by_id(self,game_id:UUID) -> Optional[GameSession]:
        return self._game.get(game_id)