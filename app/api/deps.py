from app.repositories import game_repository
from app.repositories.game_repository import GameSessionRepository
from app.repositories.word_repository import WordRepository

game_repository = GameSessionRepository
word_repository = WordRepository

def get_game_repository() -> GameSessionRepository:
    return game_repository

def get_word_repository() -> WordRepository:
    return word_repository