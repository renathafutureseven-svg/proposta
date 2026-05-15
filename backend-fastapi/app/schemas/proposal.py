from pydantic import BaseModel

class ProposalResponse(BaseModel):
    id: int
    status: str
