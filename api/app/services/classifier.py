from datetime import datetime, timezone

from app.core.config import Settings
from app.providers.base import ClassifierProvider
from app.providers.bedrock import BedrockClassifierProvider
from app.providers.mock import MockClassifierProvider
from app.schemas.complaint import (
    AnalysisMetadata,
    ComplaintAnalysis,
    ComplaintResponse,
    RiskAnalysis,
)
from app.services.risk_engine import calculate_overall_risk, decide_escalation


class ClassifierService:
    def __init__(self, provider: ClassifierProvider) -> None:
        self.provider = provider

    @property
    def provider_name(self) -> str:
        return self.provider.name

    async def analyze(self, text: str, request_id: str) -> ComplaintResponse:
        provider_analysis = await self.provider.classify(text)
        risk = RiskAnalysis(
            **provider_analysis.risco.model_dump(),
            nivel_geral=calculate_overall_risk(provider_analysis.risco),
        )
        analysis = ComplaintAnalysis(
            **provider_analysis.model_dump(exclude={"risco"}),
            risco=risk,
            escalacao=decide_escalation(risk),
        )
        return ComplaintResponse(
            analysis=analysis,
            metadata=AnalysisMetadata(
                request_id=request_id,
                provider=self.provider_name,
                processed_at=datetime.now(timezone.utc),
            ),
        )


def build_classifier(settings: Settings) -> ClassifierService:
    if settings.classifier_provider == "bedrock":
        provider: ClassifierProvider = BedrockClassifierProvider(
            region=settings.aws_region,
            model_id=settings.bedrock_model_id,
            guardrail_id=settings.bedrock_guardrail_id,
            guardrail_version=settings.bedrock_guardrail_version,
        )
    else:
        provider = MockClassifierProvider()
    return ClassifierService(provider)
