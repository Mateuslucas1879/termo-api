from fastapi import FastAPI
from app.api.v1.router import api_router
from app.core.database import create_db_and_tables
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.endpoints import game


app = FastAPI(
    title="Termo API",
    description="Termo API",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup_event():
    create_db_and_tables()
app.include_router(game.router, prefix="/api/v1")