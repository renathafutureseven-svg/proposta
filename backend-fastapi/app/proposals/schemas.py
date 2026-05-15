# app/proposals/schemas.py

from pydantic import BaseModel
from typing import Optional, List, Any


class AIAnalysisSchema(
    BaseModel,
):
    success: bool

    cpf_regex: Optional[str] = None

    cnpj_regex: Optional[str] = None

    possible_name: Optional[str] = None

    ai: Optional[Any] = None

    error: Optional[str] = None


class DocumentSchema(
    BaseModel,
):
    file: str

    stored_name: Optional[str] = None

    ocr: Optional[str] = None

    analysis: Optional[
        AIAnalysisSchema
    ] = None


class ProposalCreateSchema(
    BaseModel,
):
    name: str

    cpf: str

    salary: float


class ProposalResponseSchema(
    BaseModel,
):
    id: int

    status: str

    data: dict


class ProposalListSchema(
    BaseModel,
):
    proposals: List[
        ProposalResponseSchema
    ]


class ProposalApproveSchema(
    BaseModel,
):
    proposal_id: int

    approved: bool = True

    message: str


class ProposalRejectSchema(
    BaseModel,
):
    proposal_id: int

    rejected: bool = True

    reason: str


class OCRResponseSchema(
    BaseModel,
):
    success: bool

    documents_processed: int

    data: List[DocumentSchema]