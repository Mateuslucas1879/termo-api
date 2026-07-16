from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session
from datetime import datetime, time, timezone
import uuid

from app.core.database import get_session
from app.core.models import GameSession, GuessResult, GameStatus
from app.services.game_service import GameService
# Certifique-se de importar a sua classe correta do repositório
from app.repositories.word_repository import ExternalWordRepository
from app.api.schemas import GameStart, GuessRequest, GuessResponse
router = APIRouter(prefix="/game", tags=["Game"])

word_repo = ExternalWordRepository()

@router.post("/daily", response_model=GameStart, status_code=status.HTTP_201_CREATED)
async def start_game(db: Session = Depends(get_session)):

    target_word = await word_repo.get_daily_word()
    if not target_word:
        raise HTTPException(
            status_code=500,
            detail="Erro crítico: Não foi possível obter a palavra do dia do repositório."
        )
    today_star = datetime.combine(datetime.now().date(), time.min)

    existing_game = db.query(GameSession).filter(GameSession.target_word == target_word).first()
    if existing_game:
        message = "Você já concluiu o desafio de hoje! Volte amanhã."

        if existing_game.status == GameStatus.PENDING:
            message = "Retomando o seu desafio diário em andamento!"

        return GameStart(
            game_id=existing_game.id,
            max_attempts=existing_game.max_attempts,
            message=message
        )

    new_game = GameSession(target_word=target_word)
    db.add(new_game)
    db.commit()
    db.refresh(new_game)


    return GameStart(
        game_id=new_game.id,
        max_attempts=new_game.max_attempts,
        message="Jogo iniciado com sucesso! Você tem 6 tentativas para adivinhar a palavra de 5 letras."
    )

@router.post("/{game_id}/guess", response_model=GuessResponse)
async def make_guess(
        game_id: uuid.UUID,
        payload: GuessRequest,
        db: Session = Depends(get_session)
):
    game = db.get(GameSession,game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Sessão de jogo não encontrada.")

    # Corrigido de GameStatus.PENDING:: para GameStatus.PENDING (removido duplo dois-pontos)
    if game.status != GameStatus.PENDING:
        raise HTTPException(status_code=400, detail="Este jogo já foi finalizado.")

    guess = payload.guess.lower().strip()



    if not await word_repo.is_valid_word(guess):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Palpite inválido. A palavra não existe no dicionário português."
        )

    feedback = GameService.evaluate_guess(guess,game.target_word)

    new_attempt = GuessResult(
        guess = guess,
        feedback = feedback,
        game_id = game.id

    )
    game.attempts.append(new_attempt)

    if guess == game.target_word:
        game.status = GameStatus.WON
    elif game.attempts_count >= game.max_attempts:
        game.status = GameStatus.LOST

    db.add(game)
    db.add(new_attempt)
    db.commit()
    db.refresh(game)

    return GuessResponse(
        game_id=game.id,
        status=game.status,
        remaining_attempts=game.remaining_attempts,
        attempts=game.attempts
    )


