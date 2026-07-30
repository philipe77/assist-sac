import pytest

from app.providers.base import ClassifierProvider
from app.schemas.complaint import (
    ComplaintTriage,
    EscalationRule,
    RiskAssessment,
    RiskLevel,
    RiskSignals,
)
from app.services.workflow import ComplaintWorkflow


class RecordingProvider(ClassifierProvider):
    name = "recording"

    def __init__(self) -> None:
        self.events: list[str] = []

    async def triage(self, text: str) -> ComplaintTriage:
        self.events.append("triage")
        return ComplaintTriage(
            categoria="Atendimento",
            produto="Outros",
            sentimento="Neutro",
            urgencia="Baixa",
            resumo=f"Cliente solicita atendimento: {text[:40]}",
        )

    async def assess_risk(
        self,
        text: str,
        triage: ComplaintTriage,
    ) -> RiskAssessment:
        assert text
        assert triage.categoria.value == "Atendimento"
        self.events.append("risk")
        return RiskAssessment(
            fraude=RiskLevel.BAIXO,
            regulatorio=RiskLevel.BAIXO,
            financeiro=RiskLevel.MEDIO,
            reputacional=RiskLevel.BAIXO,
            privacidade=RiskLevel.BAIXO,
            fatores_detectados=[],
            sinais_detectados=RiskSignals(
                risco_juridico_explicito=False,
                mencoes_externas=[],
            ),
        )


def test_workflow_compiles_the_expected_agent_topology() -> None:
    workflow = ComplaintWorkflow(RecordingProvider())
    graph = workflow._graph.get_graph()

    assert set(graph.nodes) == {
        "__start__",
        "triage_agent",
        "risk_agent",
        "policy_agent",
        "decision_engine",
        "__end__",
    }
    assert {(edge.source, edge.target) for edge in graph.edges} == {
        ("__start__", "triage_agent"),
        ("triage_agent", "risk_agent"),
        ("risk_agent", "policy_agent"),
        ("policy_agent", "decision_engine"),
        ("decision_engine", "__end__"),
    }


@pytest.mark.asyncio
async def test_workflow_runs_all_nodes_and_can_be_reused() -> None:
    provider = RecordingProvider()
    workflow = ComplaintWorkflow(provider)

    first = await workflow.run("Preciso de informações sobre meu atendimento.")
    second = await workflow.run("Quero acompanhar meu protocolo de atendimento.")

    assert provider.events == ["triage", "risk", "triage", "risk"]
    assert first.risco.nivel_geral == RiskLevel.MEDIO
    assert first.risco.evidencias == []
    assert first.escalacao.regra_acionada == EscalationRule.ESC_007
    assert second.resumo.startswith("Cliente solicita atendimento")
