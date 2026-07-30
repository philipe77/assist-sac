import pytest
from pydantic import ValidationError

from app.schemas.complaint import (
    EscalationDecision,
    EscalationDestination,
    EscalationLevel,
    EscalationReason,
    EscalationRule,
    ExternalMention,
    ProviderComplaintAnalysis,
    RiskAnalysis,
    RiskAssessment,
    RiskSignals,
    RiskLevel,
)
from app.services.risk_engine import calculate_overall_risk, decide_escalation


def _assessment(**overrides: object) -> RiskAssessment:
    values: dict[str, object] = {
        "fraude": RiskLevel.BAIXO,
        "regulatorio": RiskLevel.BAIXO,
        "financeiro": RiskLevel.BAIXO,
        "reputacional": RiskLevel.BAIXO,
        "privacidade": RiskLevel.BAIXO,
        "fatores_detectados": [],
        "evidencias": [
            {
                "politica_id": "POL-001",
                "trecho_id": "POL-001#chunk-01",
                "justificativa": "Política aplicável ao caso.",
            }
        ],
        "sinais_detectados": RiskSignals(
            risco_juridico_explicito=False,
            mencoes_externas=[],
        ),
    }
    values.update(overrides)
    return RiskAssessment.model_validate(values)


def _risk(**overrides: object) -> RiskAnalysis:
    assessment = _assessment(**overrides)
    return RiskAnalysis(
        **assessment.model_dump(),
        nivel_geral=calculate_overall_risk(assessment),
    )


@pytest.mark.parametrize(
    "dimension",
    ["fraude", "regulatorio", "financeiro", "reputacional", "privacidade"],
)
def test_calculate_overall_risk_uses_highest_dimension(dimension: str) -> None:
    risk = _assessment(**{dimension: RiskLevel.CRITICO})

    assert calculate_overall_risk(risk) == RiskLevel.CRITICO


def test_calculate_overall_risk_returns_medium_when_it_is_the_maximum() -> None:
    risk = _assessment(financeiro=RiskLevel.MEDIO)

    assert calculate_overall_risk(risk) == RiskLevel.MEDIO


def test_privacy_critical_has_first_priority_and_keeps_all_reasons() -> None:
    risk = _risk(
        privacidade=RiskLevel.CRITICO,
        fraude=RiskLevel.CRITICO,
        regulatorio=RiskLevel.CRITICO,
        financeiro=RiskLevel.ALTO,
        evidencias=[],
        sinais_detectados=RiskSignals(
            risco_juridico_explicito=True,
            mencoes_externas=[
                ExternalMention.BANCO_CENTRAL,
                ExternalMention.PROCON,
            ],
        ),
    )

    decision = decide_escalation(risk)

    assert decision.regra_acionada == EscalationRule.ESC_003
    assert decision.destino == EscalationDestination.SEGURANCA_INFORMACAO
    assert decision.motivos == [
        EscalationReason.PRIVACIDADE_CRITICA,
        EscalationReason.FRAUDE_CRITICA,
        EscalationReason.REGULATORIO_CRITICO,
        EscalationReason.RISCO_JURIDICO,
        EscalationReason.BANCO_CENTRAL,
        EscalationReason.PROCON,
        EscalationReason.FINANCEIRO_ALTO,
        EscalationReason.AUSENCIA_POLITICA,
    ]


def test_fraud_critical_precedes_regulatory_critical() -> None:
    decision = decide_escalation(
        _risk(
            fraude=RiskLevel.CRITICO,
            regulatorio=RiskLevel.CRITICO,
        )
    )

    assert decision.regra_acionada == EscalationRule.ESC_001
    assert decision.destino == EscalationDestination.PREVENCAO_FRAUDES


def test_regulatory_critical_triggers_esc_002() -> None:
    decision = decide_escalation(_risk(regulatorio=RiskLevel.CRITICO))

    assert decision.regra_acionada == EscalationRule.ESC_002
    assert decision.destino == EscalationDestination.COMPLIANCE


def test_explicit_legal_risk_triggers_esc_004() -> None:
    decision = decide_escalation(
        _risk(
            sinais_detectados=RiskSignals(
                risco_juridico_explicito=True,
                mencoes_externas=[],
            )
        )
    )

    assert decision.regra_acionada == EscalationRule.ESC_004
    assert decision.destino == EscalationDestination.JURIDICO


@pytest.mark.parametrize("mention", list(ExternalMention))
def test_external_mentions_trigger_esc_005(mention: ExternalMention) -> None:
    decision = decide_escalation(
        _risk(
            sinais_detectados=RiskSignals(
                risco_juridico_explicito=False,
                mencoes_externas=[mention],
            )
        )
    )

    assert decision.regra_acionada == EscalationRule.ESC_005
    assert decision.destino == EscalationDestination.OUVIDORIA


@pytest.mark.parametrize(
    ("dimension", "level", "destination"),
    [
        (
            "privacidade",
            RiskLevel.ALTO,
            EscalationDestination.SEGURANCA_INFORMACAO,
        ),
        ("fraude", RiskLevel.ALTO, EscalationDestination.PREVENCAO_FRAUDES),
        ("regulatorio", RiskLevel.ALTO, EscalationDestination.COMPLIANCE),
        (
            "financeiro",
            RiskLevel.ALTO,
            EscalationDestination.ATENDIMENTO_ESPECIALIZADO,
        ),
        ("reputacional", RiskLevel.ALTO, EscalationDestination.OUVIDORIA),
        (
            "financeiro",
            RiskLevel.CRITICO,
            EscalationDestination.ATENDIMENTO_ESPECIALIZADO,
        ),
        ("reputacional", RiskLevel.CRITICO, EscalationDestination.OUVIDORIA),
    ],
)
def test_esc_006_maps_high_risks_to_the_corresponding_area(
    dimension: str,
    level: RiskLevel,
    destination: EscalationDestination,
) -> None:
    decision = decide_escalation(_risk(**{dimension: level}))

    assert decision.regra_acionada == EscalationRule.ESC_006
    assert decision.destino == destination


def test_esc_006_uses_severity_before_dimension_priority() -> None:
    decision = decide_escalation(
        _risk(
            fraude=RiskLevel.ALTO,
            financeiro=RiskLevel.CRITICO,
        )
    )

    assert decision.destino == EscalationDestination.ATENDIMENTO_ESPECIALIZADO
    assert decision.motivos[:2] == [
        EscalationReason.FINANCEIRO_CRITICO,
        EscalationReason.FRAUDE_ALTA,
    ]


def test_esc_006_uses_fixed_priority_to_break_a_tie() -> None:
    decision = decide_escalation(
        _risk(
            privacidade=RiskLevel.ALTO,
            fraude=RiskLevel.ALTO,
        )
    )

    assert decision.destino == EscalationDestination.SEGURANCA_INFORMACAO


def test_missing_evidence_triggers_normal_human_review() -> None:
    decision = decide_escalation(_risk(evidencias=[]))

    assert decision == EscalationDecision(
        necessaria=True,
        nivel=EscalationLevel.NORMAL,
        destino=EscalationDestination.ATENDIMENTO_ESPECIALIZADO,
        motivos=[EscalationReason.AUSENCIA_POLITICA],
        regra_acionada=EscalationRule.ESC_007,
        revisao_humana=True,
    )


def test_low_or_medium_risks_with_evidence_do_not_escalate() -> None:
    decision = decide_escalation(_risk(financeiro=RiskLevel.MEDIO))

    assert decision == EscalationDecision(
        necessaria=False,
        nivel=EscalationLevel.SEM_ESCALACAO,
        destino=None,
        motivos=[],
        regra_acionada=EscalationRule.ESC_008,
        revisao_humana=False,
    )


def test_escalation_decision_rejects_inconsistent_rule_contract() -> None:
    with pytest.raises(ValidationError, match="ESC-008"):
        EscalationDecision(
            necessaria=True,
            nivel=EscalationLevel.NORMAL,
            destino=EscalationDestination.ATENDIMENTO_ESPECIALIZADO,
            motivos=[EscalationReason.AUSENCIA_POLITICA],
            regra_acionada=EscalationRule.ESC_008,
            revisao_humana=True,
        )


def test_escalation_decision_requires_a_controlled_reason() -> None:
    with pytest.raises(ValidationError, match="ao menos um motivo"):
        EscalationDecision(
            necessaria=True,
            nivel=EscalationLevel.NORMAL,
            destino=EscalationDestination.ATENDIMENTO_ESPECIALIZADO,
            motivos=[],
            regra_acionada=EscalationRule.ESC_007,
            revisao_humana=True,
        )


def test_no_escalation_rejects_reasons() -> None:
    with pytest.raises(ValidationError, match="não pode conter motivos"):
        EscalationDecision(
            necessaria=False,
            nivel=EscalationLevel.SEM_ESCALACAO,
            destino=None,
            motivos=[EscalationReason.AUSENCIA_POLITICA],
            regra_acionada=EscalationRule.ESC_008,
            revisao_humana=False,
        )


def test_esc_006_rejects_a_destination_without_dimension_mapping() -> None:
    with pytest.raises(ValidationError, match="ESC-006"):
        EscalationDecision(
            necessaria=True,
            nivel=EscalationLevel.PRIORITARIA,
            destino=EscalationDestination.JURIDICO,
            motivos=[EscalationReason.FINANCEIRO_ALTO],
            regra_acionada=EscalationRule.ESC_006,
            revisao_humana=True,
        )


def test_escalation_decision_rejects_free_decision_values() -> None:
    with pytest.raises(ValidationError, match="Input should be"):
        EscalationDecision.model_validate(
            {
                "necessaria": True,
                "nivel": "Urgentíssima",
                "destino": "Gerência",
                "motivos": ["Decisão do modelo"],
                "regra_acionada": "ESC-999",
                "revisao_humana": True,
            }
        )


def test_provider_contract_rejects_backend_decision_fields() -> None:
    payload = {
        "categoria": "Atendimento",
        "produto": "Outros",
        "sentimento": "Neutro",
        "urgencia": "Baixa",
        "resumo": "Cliente solicita informações sobre atendimento.",
        "risco": {
            **_assessment().model_dump(mode="json"),
            "nivel_geral": "Baixo",
        },
        "escalacao": {
            "necessaria": False,
        },
    }

    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        ProviderComplaintAnalysis.model_validate(payload)
