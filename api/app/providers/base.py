from abc import ABC, abstractmethod

from app.schemas.complaint import ProviderComplaintAnalysis


class ClassifierProvider(ABC):
    name: str

    @abstractmethod
    async def classify(self, text: str) -> ProviderComplaintAnalysis:
        """Classify one complaint."""
