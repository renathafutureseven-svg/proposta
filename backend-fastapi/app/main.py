# app/main.py

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# ── Importa os models ANTES do create_all para o SQLAlchemy registrá-los ──
from app.models.proposal import Proposal   # noqa: F401
from app.models.user import User           # noqa: F401

from app.database.database import Base, engine

# ── Cria as tabelas no banco se ainda não existirem ──────────────────────
Base.metadata.create_all(bind=engine)

from app.auth.routes import router as auth_router
from app.proposals.routes import router as proposal_router
from app.manager.routes import router as manager_router

app = FastAPI(
    title="Sistema OCR + IA",
    version="1.0.0",
)

# ── CORS ──────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",   # Vite (padrão)
        "http://localhost:8080",
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ───────────────────────────────────────────────────────────────
app.include_router(auth_router)      # /auth/login  /auth/register  /auth/me
app.include_router(proposal_router)  # /proposals/...
app.include_router(manager_router)   # /manager/proposals/...


@app.get("/")
def root():
    return {"message": "API FastAPI funcionando", "version": "1.0.0"}


@app.get("/health")
def health():
    return {"status": "ok"}