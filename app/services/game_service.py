from typing import List

from app.core.models import GameSession, LetterStatus, LatterFeedback, GuessResult, GameStatus


class GameService:
    @staticmethod
    def evaluate_guess(guess: str, target: str) -> List[LatterFeedback]: # Retorno ajustado para LatterFeedback
        guess = guess.lower().strip()
        target = target.lower().strip()

        # Ajustado: Criando instâncias de LatterFeedback (com "a")
        feedback = [
            LatterFeedback(letter=char, status=LetterStatus.INCORRECT)
            for char in guess
        ]
        target_letters_pool = list(target)

        # Primeira passagem: marca as letras verdes (CORRET)
        for i, char in enumerate(guess):
            if char == target[i]:
                feedback[i].status = LetterStatus.CORRET
                target_letters_pool[i] = None

        # Segunda passagem: marca as letras amarelas (MISPLACED)
        for i, char in enumerate(guess):
            if feedback[i].status == LetterStatus.CORRET:
                continue

            if char in target_letters_pool:
                feedback[i].status = LetterStatus.MISPLACED
                target_letters_pool[target_letters_pool.index(char)] = None

        return feedback

    @classmethod
    def play_turn(cls, game: GameSession, guess: str) -> GameSession:
        guess = guess.lower().strip()

        feedback = cls.evaluate_guess(guess, game.target_word)
        guess_resultado = GuessResult(guess=guess, feedback=feedback)
        game.attempts.append(guess_resultado)

        if guess == game.target_word:
            game.status = GameStatus.WON
        elif game.attempts_count >= game.max_attempts:
            game.status = GameStatus.LOST

        return game