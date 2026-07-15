from abc import ABC, abstractmethod
from typing import Optional
from uuid import UUID
from app.core.models import GameSession

class GameRepository(ABC):
    @abstractmethod
    def save(self,game:GameSession) -> None:
        pass
    @abstractmethod
    def get_by_id(self,game_id:UUID) -> Optional[GameSession]:
        pass

class WordRepository(ABC):
    @abstractmethod
    async def get_random_word(self) -> str:
        pass
    @abstractmethod
    async def is_valid_word(self, word:str) -> bool:
        pass