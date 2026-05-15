from app.database.database import engine, Base
from app.models.user import User
from app.models.proposal import Proposal

print("Criando tabelas...")

Base.metadata.create_all(bind=engine)

print("Tabelas criadas.")
