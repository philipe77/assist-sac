from app.schemas.complaint import (
    EscalationDecision,
    EscalationDestination,
    EscalationLevel,
    EscalationReason,
    EscalationRule,
    ExternalMention,
    RiskAnalysis,
    RiskAssessment,
    RiskLevel,
)

RISK_WEIGHT = {
    RiskLevel.BAIXO: 1,
    RiskLevel.MEDIO: 2,
    RiskLevel.ALTO: 3,
    RiskLevel.CRITICO: 4,
}

DIMENSION_PRIORITY = (
    "privacidade",
    "fraude",
    "regulatorio",
    "financeiro",
    "reputacional",
)

HIGH_RISK_DESTINATIONS = {
    "privacidade": EscalationDestination.SEGURANCA_INFORMACAO,
    "fraude": EscalationDestination.PREVENCAO_FRAUDES,
    "regulatorio": EscalationDestination.COMPLIANCE,
    "financeiro": EscalationDestination.ATENDIMENTO_ESPECIALIZADO,
    "reputacional": EscalationDestination.OUVIDORIA,
}

HIGH_RISK_REASONS = {
    ("privacidade", RiskLevel.ALTO): EscalationReason.PRIVACIDADE_ALTA,
    ("fraude", RiskLevel.ALTO): EscalationReason.FRAUDE_ALTA,
    ("regulatorio", RiskLevel.ALTO): EscalationReason.REGULATORIO_ALTO,
    ("financeiro", RiskLevel.ALTO): EscalationReason.FINANCEIRO_ALTO,
    ("reputacional", RiskLevel.ALTO): EscalationReason.REPUTACIONAL_ALTO,
    ("financeiro", RiskLevel.CRITICO): EscalationReason.FINANCEIRO_CRITICO,
    ("reputacional", RiskLevel.CRITICO): EscalationReason.REPUTACIONAL_CRITICO,
}

EXTERNAL_REASONS = {
    ExternalMention.BANCO_CENTRAL: EscalationReason.BANCO_CENTRAL,
    ExternalMention.PROCON: EscalationReason.PROCON,
    ExternalMention.ACAO_JUDICIAL: EscalationReason.ACAO_JUDICIAL,
}


def calculate_overall_risk(risk: RiskAssessment) -> RiskLevel:
    dimensions = (
        risk.fraude,
        risk.regulatorio,
        risk.financeiro,
        risk.reputacional,
        risk.privacidade,
    )
    return max(dimensions, key=RISK_WEIGHT.__getitem__)


def decide_escalation(risk: RiskAnalysis) -> EscalationDecision:
    reasons: list[EscalationReason] = []
    decision: tuple[
        EscalationRule,
        EscalationLevel,
        EscalationDestination,
    ] | None = None

    critical_rules = (
        (
            "privacidade",
            EscalationReason.PRIVACIDADE_CRITICA,
            EscalationRule.ESC_003,
            EscalationDestination.SEGURANCA_INFORMACAO,
        ),
        (
            "fraude",
            EscalationReason.FRAUDE_CRITICA,
            EscalationRule.ESC_001,
            EscalationDestination.PREVENCAO_FRAUDES,
        ),
        (
            "regulatorio",
            EscalationReason.REGULATORIO_CRITICO,
            EscalationRule.ESC_002,
            EscalationDestination.COMPLIANCE,
        ),
    )
    critical_dimensions: set[str] = set()
    for dimension, reason, rule, destination in critical_rules:
        if getattr(risk, dimension) == RiskLevel.CRITICO:
            critical_dimensions.add(dimension)
            reasons.append(reason)
            if decision is None:
                decision = (
                    rule,
                    EscalationLevel.IMEDIATA,
                    destination,
                )

    if risk.sinais_detectados.risco_juridico_explicito:
        reasons.append(EscalationReason.RISCO_JURIDICO)
        if decision is None:
            decision = (
                EscalationRule.ESC_004,
                EscalationLevel.PRIORITARIA,
                EscalationDestination.JURIDICO,
            )

    has_external_mention = False
    external_mentions = set(risk.sinais_detectados.mencoes_externas)
    for mention in ExternalMention:
        if mention in external_mentions:
            has_external_mention = True
            reasons.append(EXTERNAL_REASONS[mention])
    if decision is None and has_external_mention:
        decision = (
            EscalationRule.ESC_005,
            EscalationLevel.PRIORITARIA,
            EscalationDestination.OUVIDORIA,
        )

    high_risk_dimensions = [
        dimension
        for dimension in DIMENSION_PRIORITY
        if dimension not in critical_dimensions
        and RISK_WEIGHT[getattr(risk, dimension)] >= RISK_WEIGHT[RiskLevel.ALTO]
    ]
    high_risk_dimensions.sort(
        key=lambda dimension: RISK_WEIGHT[getattr(risk, dimension)],
        reverse=True,
    )
    for dimension in high_risk_dimensions:
        reasons.append(HIGH_RISK_REASONS[(dimension, getattr(risk, dimension))])

    if decision is None and high_risk_dimensions:
        selected_dimension = high_risk_dimensions[0]
        decision = (
            EscalationRule.ESC_006,
            EscalationLevel.PRIORITARIA,
            HIGH_RISK_DESTINATIONS[selected_dimension],
        )

    if not risk.evidencias:
        reasons.append(EscalationReason.AUSENCIA_POLITICA)
        if decision is None:
            decision = (
                EscalationRule.ESC_007,
                EscalationLevel.NORMAL,
                EscalationDestination.ATENDIMENTO_ESPECIALIZADO,
            )

    if decision is None:
        return EscalationDecision(
            necessaria=False,
            nivel=EscalationLevel.SEM_ESCALACAO,
            destino=None,
            motivos=[],
            regra_acionada=EscalationRule.ESC_008,
            revisao_humana=False,
        )

    rule, level, destination = decision
    return EscalationDecision(
        necessaria=True,
        nivel=level,
        destino=destination,
        motivos=reasons,
        regra_acionada=rule,
        revisao_humana=True,
    )
