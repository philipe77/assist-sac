from fastapi import APIRouter, Request

from app.schemas.complaint import ComplaintInput, ComplaintResponse
from app.services.classifier import ClassifierService

router = APIRouter(prefix="/complaints", tags=["complaints"])


@router.post("/analyze", response_model=ComplaintResponse)
async def analyze_complaint(
    payload: ComplaintInput,
    request: Request,
) -> ComplaintResponse:
    classifier: ClassifierService = request.app.state.classifier
    return await classifier.analyze(payload.texto, request.state.request_id)

