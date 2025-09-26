from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from jira_assistent.backend.app.services.llm_service import invoke_agent


router = APIRouter()


class InvokeRequest(BaseModel):
    message: str


@router.post("/invoke")
def invoke(request: InvokeRequest):
    try:
        response_text = invoke_agent(request.message)
        return {"response": response_text}
    except Exception as exc:  # pragma: no cover - surface error message
        raise HTTPException(status_code=500, detail=str(exc))


