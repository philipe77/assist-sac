from abc import ABC, abstractmethod

from app.schemas.complaint import ComplaintAnalysis


class ClassifierProvider(ABC):
    name: str

    @abstractmethod
    async def classify(self, text: str) -> ComplaintAnalysis:
        """Classify one complaint."""

