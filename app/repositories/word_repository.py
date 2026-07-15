import httpx
import random
from app.repositories.base import WordRepository


class ExternalWordRepository(WordRepository):
    def __init__(self):
        self.api_url = "https://api.dicionario-aberto.net"
        # Mantemos uma lista de palavras conhecidas que SEMPRE serão aceitas
        self._valid_words = {"termo", "ohana", "vasco", "visto", "geral", "suite"}

    async def get_random_word(self) -> str:
        # Retorna uma palavra aleatória da nossa lista
        return random.choice(list(self._valid_words))

    async def is_valid_word(self, word: str) -> bool:
        word = word.lower().strip()
        if len(word) != 5:
            return False

        # Passo 1: Se a palavra já está na nossa lista interna, valida direto (Ultra rápido!)
        if word in self._valid_words:
            return True

        # Passo 2: Se não estiver, aí sim tentamos consultar a API externa
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(f"{self.api_url}/word/{word}")
                if response.status_code == 200:
                    data = response.json()
                    # Se retornar dados válidos (uma lista com conteúdo), aceita
                    if isinstance(data, list) and len(data) > 0:
                        return True
                return False
            except Exception:
                # Se a API cair ou falhar, deixamos passar para não estragar a experiência do jogador
                return True