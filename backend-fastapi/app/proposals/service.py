# app/proposals/service.py

from sqlalchemy.orm import Session

from app.models.proposal import Proposal

from app.ocr.service import extract_text

from app.ai.service import analyze_document

import json
import os
import uuid


UPLOAD_DIR = "uploads"

os.makedirs(
    UPLOAD_DIR,
    exist_ok=True,
)


def save_uploaded_file(
    contents: bytes,
    filename: str,
):
    """
    Salva arquivo upload
    """

    ext = os.path.splitext(
        filename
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

    return {
        "stored_name": unique_name,
        "path": file_path,
    }


def process_document(
    contents: bytes,
    filename: str,
):
    """
    OCR + IA documento
    """

    text = extract_text(
        contents,
        filename,
    )

    ai_result = analyze_document(
        text
    )

    return {
        "file": filename,
        "ocr": text,
        "analysis": ai_result,
    }


def create_proposal_service(
    db: Session,
    name: str,
    cpf: str,
    salary: float,
    documents_data: list,
):
    """
    Cria proposta banco
    """

    proposal = Proposal(
        status="awaiting_manager",
        json_data=json.dumps(
            {
                "name": name,
                "cpf": cpf,
                "salary": salary,
                "documents": documents_data,
            },
            ensure_ascii=False,
        ),
    )

    db.add(proposal)

    db.commit()

    db.refresh(proposal)

    return proposal


def approve_proposal_service(
    db: Session,
    proposal_id: int,
):
    """
    Aprova proposta
    """

    proposal = (
        db.query(Proposal)
        .filter(
            Proposal.id == proposal_id
        )
        .first()
    )

    if not proposal:
        return None

    proposal.status = "approved"

    db.commit()

    db.refresh(proposal)

    return proposal


def reject_proposal_service(
    db: Session,
    proposal_id: int,
):
    """
    Rejeita proposta
    """

    proposal = (
        db.query(Proposal)
        .filter(
            Proposal.id == proposal_id
        )
        .first()
    )

    if not proposal:
        return None

    proposal.status = "rejected"

    db.commit()

    db.refresh(proposal)

    return proposal


def list_proposals_service(
    db: Session,
):
    """
    Lista propostas
    """

    proposals = (
        db.query(Proposal)
        .order_by(
            Proposal.id.desc()
        )
        .all()
    )

    response = []

    for proposal in proposals:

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
                "data": parsed,
            }
        )

    return response


def get_proposal_service(
    db: Session,
    proposal_id: int,
):
    """
    Busca proposta
    """

    proposal = (
        db.query(Proposal)
        .filter(
            Proposal.id == proposal_id
        )
        .first()
    )

    if not proposal:
        return None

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