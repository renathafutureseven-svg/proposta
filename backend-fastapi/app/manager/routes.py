from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.models.proposal import Proposal
from app.emails.service import send_email
import os

router = APIRouter(prefix="/manager", tags=["Manager"])

@router.patch("/proposals/{proposal_id}/approve")
def approve_proposal(proposal_id: int, db: Session = Depends(get_db)):
    proposal = db.query(Proposal).filter(Proposal.id == proposal_id).first()
    if not proposal:
        raise HTTPException(status_code=404, detail="Proposta não encontrada")
    proposal.status = "approved"
    db.commit()
    send_email(
        to="funcionario@empresa.com",
        subject=f"Proposta #{proposal_id} APROVADA",
        body="Sua proposta foi aprovada e está pronta para envio."
    )
    return {"proposal_id": proposal_id, "status": "approved"}

@router.patch("/proposals/{proposal_id}/reject")
def reject_proposal(proposal_id: int, reason: str, db: Session = Depends(get_db)):
    proposal = db.query(Proposal).filter(Proposal.id == proposal_id).first()
    if not proposal:
        raise HTTPException(status_code=404, detail="Proposta não encontrada")
    proposal.status = "rejected"
    proposal.rejection_reason = reason
    db.commit()
    send_email(
        to="funcionario@empresa.com",
        subject=f"Proposta #{proposal_id} REJEITADA",
        body=f"Sua proposta foi rejeitada. Motivo: {reason}\nPor favor, corrija e reenvie."
    )
    return {"proposal_id": proposal_id, "status": "rejected", "reason": reason}