# 🎯 Termo API

Uma API robusta e de alta performance para jogar o famoso jogo **Termo** (versão em português do aclamado *Wordle*). Desenvolvida utilizando o ecossistema moderno do Python, com foco em tipagem forte, validação de dados rápida e tratamento inteligente de regras de negócio.

---

## 🚀 Funcionalidades

- **Início Rápido de Sessões**: Crie partidas instantâneas com identificadores únicos (`UUID`).
- **Validação de Palavras Inteligente**: Integração assíncrona com a API do *Dicionário Aberto* aliada a um mecanismo de **fallback local** ultra-rápido para garantir que o jogo nunca trave caso a API externa falhe.
- **Motor de Regras Preciso**: O algoritmo de feedback analisa cada letra digitada e classifica em:
  - `correct` (Verde): Letra correta na posição correta.
  - `misplaced` (Amarelo): Letra correta na posição errada.
  - `incorrect` (Cinza): Letra não existente na palavra secreta.
  - *Obs: Tratamento avançado de letras duplicadas (evitando falsos positivos em tentativas repetidas).*
- **Documentação Automática**: Interface interativa integrada via Swagger UI e Redoc.

---

## 🛠️ Tecnologias Utilizadas

- **[Python 3.13+](https://www.python.org/)** — Última versão da linguagem, usufruindo de melhorias de performance e tipagem.
- **[FastAPI](https://fastapi.tiangolo.com/)** — Framework web moderno e de altíssima performance para construção de APIs.
- **[Pydantic v2](https://docs.pydantic.dev/)** — Validação de dados de ponta e serialização de modelos estruturados.
- **[HTTPX](https://www.python-httpx.org/)** — Cliente HTTP assíncrono para integração rápida com o Dicionário Aberto.
- **[Uvicorn](https://www.uvicorn.org/)** — Servidor ASGI ultrarrápido para rodar a aplicação.

---

## 📐 Arquitetura do Projeto

O projeto adota uma arquitetura limpa e escalável, separando responsabilidades:

```text
termo-api/
├── app/
│   ├── api/
│   │   └── v1/
│   │       └── endpoints/       # Rotas da API (Game start, Guess)
│   ├── core/
│   │   └── models.py            # Modelos Pydantic e Enums (GameSession, GuessResult)
│   ├── repositories/
│   │   ├── base.py              # Interfaces abstratas
│   │   └── word_repository.py   # Validador de palavras com fallback local
│   ├── services/
│   │   └── game_service.py      # Core Engine (Regras do jogo, cálculo do feedback)
│   └── main.py                  # Ponto de entrada do FastAPI
└── README.md