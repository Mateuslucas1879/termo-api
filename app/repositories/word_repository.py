import httpx
import random
import os
from datetime import date
from app.repositories.base import WordRepository

class ExternalWordRepository(WordRepository):
    def __init__(self):
        self.api_url = "https://api.dicionario-aberto.net"
        # Palavras de backup caso o arquivo words.txt falhe ao carregar
        self._valid_words = {"termo", "ohana", "vasco", "visto", "geral", "suite"}
        # Tenta carregar a lista do arquivo words.txt
        self._load_words_from_file()

    def _load_words_from_file(self):
        file_path = "words.txt"
        if os.path.exists(file_path):
            try:
                with open(file_path, "r",encoding="utf-8") as f:
                    words = {line.strip().lower() for line in f if len(line.strip()) == 5}
                    if words:
                        self._valid_words = words
                        print(f"[REPOSITORIO] {len(self._valid_words)} palavras carregadas com suces")
            except Exception as e:
                print(f"[REPOSITORIO] {e}")
        else:
            print("Arquivo words.txt não encontrado na raiz")

    async def get_daily_word(self):
        word_list  = list(self._valid_words)
        if not word_list:
            raise ValueError("A lista esta vazia")

        today_str = date.today().strftime("%d%m%Y")
        seed_random = int(today_str)
        local_random = random.Random(seed_random)
        return local_random.choice(word_list)

    async def get_random_word(self) -> str:
        return random.choice(list(self._valid_words))

    async def is_valid_word(self, word: str) -> bool:
        word = word.lower().strip()
        if len(word) != 5:
            return False

        if word in self._valid_words:
            return True

        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(f"{self.api_url}/word/{word}")
                if response.status_code == 200:
                    data = response.json()
                    if isinstance(data,list) and len(data) > 0:
                        return True
                return False
            except Exception:
                return True