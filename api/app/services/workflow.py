from typing_extensions import NotRequired, TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph

from app.providers.base import ClassifierProvider
from app.schemas.complaint import (
    ComplaintAnalysis,
    ComplaintTriage,
    RiskAnalysis,
    RiskAssessment,
    RiskEvidence,
)
from app.services.risk_engine import calculate_overall_risk, decide_escalation


class ComplaintWorkflowState(TypedDict):
    text: str
    triage: NotRequired[ComplaintTriage]
    risk_assessment: NotRequired[RiskAssessment]
    evidences: NotRequired[list[RiskEvidence]]
    analysis: NotRequired[ComplaintAnalysis]


class ComplaintWorkflow:
    def __init__(self, provider: ClassifierProvider) -> None:
        self.provider = provider
        self._graph = self._build_graph()

    def _build_graph(self) -> CompiledStateGraph:
        builder = StateGraph(ComplaintWorkflowState)
        builder.add_node("triage_agent", self._triage_agent)
        builder.add_node("risk_agent", self._risk_agent)
        builder.add_node("policy_agent", self._policy_agent)
        builder.add_node("decision_engine", self._decision_engine)
        builder.add_edge(START, "triage_agent")
        builder.add_edge("triage_agent", "risk_agent")
        builder.add_edge("risk_agent", "policy_agent")
        builder.add_edge("policy_agent", "decision_engine")
        builder.add_edge("decision_engine", END)
        return builder.compile()

    async def _triage_agent(
        self,
        state: ComplaintWorkflowState,
    ) -> dict[str, ComplaintTriage]:
        triage = await self.provider.triage(state["text"])
        return {"triage": triage}

    async def _risk_agent(
        self,
        state: ComplaintWorkflowState,
    ) -> dict[str, RiskAssessment]:
        risk = await self.provider.assess_risk(
            state["text"],
            state["triage"],
        )
        return {"risk_assessment": risk}

    async def _policy_agent(
        self,
        state: ComplaintWorkflowState,
    ) -> dict[str, list[RiskEvidence]]:
        _ = (
            state["text"],
            state["triage"],
            state["risk_assessment"],
        )
        return {"evidences": []}

    async def _decision_engine(
        self,
        state: ComplaintWorkflowState,
    ) -> dict[str, ComplaintAnalysis]:
        assessment = state["risk_assessment"]
        risk = RiskAnalysis(
            **assessment.model_dump(),
            evidencias=state["evidences"],
            nivel_geral=calculate_overall_risk(assessment),
        )
        analysis = ComplaintAnalysis(
            **state["triage"].model_dump(),
            risco=risk,
            escalacao=decide_escalation(risk),
        )
        return {"analysis": analysis}

    async def run(self, text: str) -> ComplaintAnalysis:
        result: ComplaintWorkflowState = await self._graph.ainvoke(
            {"text": text}
        )
        return result["analysis"]
