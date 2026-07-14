from fastapi import APIRouter, Depends, HTTPException, status
from uuid import UUID

from app.api.schemas import GameStart, GuessRequest, GuessResponse
from app.api.deps import get_game_repository, get_word_repository
from app.repositories.base import GameRepository, WordRepository
from app.core.models import GameSession, GameStatus
from app.services.game_service import GameService

router = APIRouter()


@router.post("/start", response_model=GameStart, status_code=status.HTTP_201_CREATED)
async def start_game(
        word_repo: WordRepository = Depends(get_word_repository),
        game_repo:GameRepository = Depends(get_game_repository)
):

    target_word = await word_repo.get_random_word()


    new_game = GameSession(target_word=target_word)

    # 3. Salva a sessão no nosso repositório (memória)
    game_repo.save(new_game)

    return GameStart(
        game_id=new_game.id,
        max_attempts=new_game.max_attempts,
        message="Jogo iniciado com sucesso! Boa sorte."
    )


@router.post("/{game_id}/guess", response_model=GameStatus)
async def make_guess(
        game_id: UUID,
        payload: GuessRequest,
        game_repo: GameRepository = Depends(get_game_repository),
        word_repo: WordRepository = Depends(get_word_repository)
):

    game = game_repo.get_by_id(game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Sessão de jogo não encontrada.")

    # 2. Verifica se o jogo já terminou
    if game.status != GameStatus.PLAYING:
        raise HTTPException(status_code=400, detail="Este jogo já foi finalizado.")

    guess = payload.guess.lower().strip()


    is_valid = await word_repo.is_valid_word(guess)
    if not is_valid:
        raise HTTPException(
            status_code=422,
            detail="Palpite inválido. A palavra não existe no dicionário português."
        )


    updated_game = GameService.play_turn(game, guess)


    game_repo.save(updated_game)


    response = GameStatus (
        game_id=updated_game.id,
        status=updated_game.status,
        remaining_attempts=updated_game.remaining_attempts,
        attempts=updated_game.attempts
    )

    if updated_game.status != GameStatus.PLAYING:
        response.target_word = updated_game.target_word

    return response