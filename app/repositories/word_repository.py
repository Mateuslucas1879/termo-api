from email._header_value_parser import Word

import httpx
import random
from app.repositories.base import WordRepository

class ExternalWordRepository(WordRepository):
    def __init__(self):
        self.api_url = "https://api.dicionario-aberto.net"

    async def get_word(self) -> str:
        async with httpx.AsyncClient() as client:
            word_mock = ["termo","ohana","vasco","visto","geral","suite"]
            return random.choice(word_mock)
    async def is_valid(self, word:str) -> bool:
        word = word.lower().strip()
        if len(word) != 5:
            return False
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(f"{self.api_url}/word/{word}")
                if response.status_code == 200 and response.json():
                    return True
                return False
            except:
                return True