from typing import List
from app.core.models import GameSession, LetterStatus, LetterFeedback, GuessResult, GameStatus


class GameService:
    @staticmethod
    def evaluete_guess(guess: str, target: str) -> List[LetterFeedback]:
        guess = guess.lower()
        target = target.lower()

        feedback = [
            LetterFeedback(latter = char, status=LetterStatus.INCORRET)
            for char in guess

        ]
        target_letters_pool = list(target)

        for i, char in enumerate(guess):
            if char == target[i]:
                feedback[i].status = LetterStatus.CORRET
                target_letters_pool[i] = None

        for i, char in enumerate(guess):
            if feedback[i].status == LetterStatus.CORRET:
                continue

            if char in target_letters_pool:
                feedback[i].status = LetterStatus.CORRET
                target_letters_pool[target_letters_pool.index(char)] = None
        return feedback

    @classmethod
    def play_turn(cls,game: GameSession, guess: str) -> GameSession:
        guess = guess.lower()
        feedback = cls.evaluete_guess(guess, game.target_word)
        guess_resultado = GuessResult(guess=guess,feedback=feedback)
        game.attempts.append(guess_resultado)

        if guess == game.target_word:
            game.status = GameStatus.WON
        elif game.attempts_count >= game.max_attempts:
            game.status = GameStatus.LOST
        return game

