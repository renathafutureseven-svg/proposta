# app/proposals/routes.py

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    Form,
    Depends,
    HTTPException,
)

from sqlalchemy.orm import Session

from typing import List

import json
import os
import uuid

from app.database.database import get_db

from app.models.proposal import Proposal

from app.ocr.service import extract_text

from app.ai.service import analyze_document

from app.emails.service import send_email

router = APIRouter(
    prefix="/proposals",
    tags=["Proposals"],
)

UPLOAD_DIR = "uploads"

os.makedirs(
    UPLOAD_DIR,
    exist_ok=True,
)


@router.get("/")
def list_proposals(
    db: Session = Depends(get_db),
):
    """
    Lista propostas
    """

    proposals = (
        db.query(Proposal)
        .order_by(Proposal.id.desc())
        .all()
    )

    response = []

    for proposal in proposals:

        parsed = {}

        try:
            parsed = json.loads(
                proposal.json_data
            )

        except Exception:
            parsed = {}

        response.append(
            {
                "id": proposal.id,
                "status": proposal.status,
                "created_at": getattr(
                    proposal,
                    "created_at",
                    None,
                ),
                "data": parsed,
            }
        )

    return response


@router.get("/{proposal_id}")
def get_proposal(
    proposal_id: int,
    db: Session = Depends(get_db),
):
    """
    Buscar proposta
    """

    proposal = (
        db.query(Proposal)
        .filter(
            Proposal.id == proposal_id
        )
        .first()
    )

    if not proposal:
        raise HTTPException(
            status_code=404,
            detail="Proposta não encontrada",
        )

    try:
        parsed = json.loads(
            proposal.json_data
        )

    except Exception:
        parsed = {}

    return {
        "id": proposal.id,
        "status": proposal.status,
        "data": parsed,
    }


@router.post("/")
async def create_proposal(
    name: str = Form(...),
    cpf: str = Form(...),
    salary: float = Form(...),
    documents: List[UploadFile] = File(...),
    db: Session = Depends(get_db),
):
    """
    Criar proposta
    """

    try:

        extracted_data = []

        saved_files = []

        for doc in documents:

            contents = await doc.read()

            if not contents:
                continue

            ext = os.path.splitext(
                doc.filename
            )[1]

            unique_name = (
                f"{uuid.uuid4()}{ext}"
            )

            file_path = os.path.join(
                UPLOAD_DIR,
                unique_name,
            )

            with open(
                file_path,
                "wb",
            ) as f:
                f.write(contents)

            saved_files.append(
                file_path
            )

            text = extract_text(
                contents,
                doc.filename,
            )

            ai_result = analyze_document(
                text
            )

            extracted_data.append(
                {
                    "file": doc.filename,
                    "stored_name": unique_name,
                    "ocr": text,
                    "analysis": ai_result,
                }
            )

        if len(extracted_data) == 0:
            raise HTTPException(
                status_code=400,
                detail=(
                    "Nenhum documento válido enviado."
                ),
            )

        proposal = Proposal(
            status="awaiting_manager",
            json_data=json.dumps(
                {
                    "name": name,
                    "cpf": cpf,
                    "salary": salary,
                    "documents": extracted_data,
                },
                ensure_ascii=False,
            ),
        )

        db.add(proposal)

        db.commit()

        db.refresh(proposal)

        try:

            send_email(
                to="gerente@empresa.com",
                subject=(
                    f"Nova proposta "
                    f"#{proposal.id} - {name}"
                ),
                body=(
                    f"Proposta de {name}\n"
                    f"CPF: {cpf}\n"
                    f"Salário: R$ {salary}"
                ),
                attachments=saved_files,
            )

        except Exception as email_error:

            print(
                "Erro envio email:",
                str(email_error),
            )

        return {
            "success": True,
            "proposal_id": proposal.id,
            "status": "awaiting_manager",
            "documents_processed": len(
                extracted_data
            ),
            "data": extracted_data,
        }

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e),
        )


@router.patch("/{proposal_id}/approve")
def approve_proposal(
    proposal_id: int,
    db: Session = Depends(get_db),
):
    """
    Aprovar proposta
    """

    proposal = (
        db.query(Proposal)
        .filter(
            Proposal.id == proposal_id
        )
        .first()
    )

    if not proposal:
        raise HTTPException(
            status_code=404,
            detail="Proposta não encontrada",
        )

    proposal.status = "approved"

    db.commit()

    return {
        "success": True,
        "message": (
            "Proposta aprovada"
        ),
        "proposal_id": proposal.id,
    }


@router.patch("/{proposal_id}/reject")
def reject_proposal(
    proposal_id: int,
    reason: str,
    db: Session = Depends(get_db),
):
    """
    Rejeitar proposta
    """

    proposal = (
        db.query(Proposal)
        .filter(
            Proposal.id == proposal_id
        )
        .first()
    )

    if not proposal:
        raise HTTPException(
            status_code=404,
            detail="Proposta não encontrada",
        )

    proposal.status = "rejected"

    db.commit()

    return {
        "success": True,
        "message": (
            "Proposta rejeitada"
        ),
        "proposal_id": proposal.id,
        "reason": reason,
    }