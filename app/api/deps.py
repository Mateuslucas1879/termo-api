from app.repositories.game_repository import GameSessionRepository
from app.repositories.word_repository import ExternalWordRepository

_game_repository = GameSessionRepository()
_word_repository = ExternalWordRepository()

def get_game_repository() -> GameSessionRepository:

    return _game_repository

def get_word_repository() -> ExternalWordRepository:
    return _word_repository