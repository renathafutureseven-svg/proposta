from sqlalchemy import Column, Integer, String, Text
from app.database.database import Base

class Proposal(Base):
    __tablename__ = "proposals"

    id = Column(Integer, primary_key=True, index=True)
    status = Column(String)
    rejection_reason = Column(Text, nullable=True)
    json_data = Column(Text)
