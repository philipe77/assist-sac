from abc import ABC, abstractmethod

from app.schemas.complaint import ComplaintTriage, RiskAssessment


class ClassifierProvider(ABC):
    name: str

    @abstractmethod
    async def triage(self, text: str) -> ComplaintTriage:
        """Triage one complaint."""

    @abstractmethod
    async def assess_risk(
        self,
        text: str,
        triage: ComplaintTriage,
    ) -> RiskAssessment:
        """Assess risk dimensions and structured signals."""
