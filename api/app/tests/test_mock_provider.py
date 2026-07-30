import pytest

from app.providers.mock import MockClassifierProvider
from app.schemas.complaint import ExternalMention, RiskAssessment, RiskLevel


async def _assess(text: str) -> RiskAssessment:
    provider = MockClassifierProvider()
    triage = await provider.triage(text)
    return await provider.assess_risk(text, triage)


@pytest.mark.asyncio
async def test_mock_triage_preserves_the_controlled_taxonomy() -> None:
    result = await MockClassifierProvider().triage(
        "Não reconheço esta cobrança na fatura do meu cartão."
    )

    assert result.categoria.value == "Cobrança Indevida"
    assert result.produto.value == "Cartão de Crédito"


@pytest.mark.asyncio
async def test_mock_detects_regulatory_and_external_risk() -> None:
    result = await _assess(
        "Vou denunciar esta cobrança ao Banco Central imediatamente."
    )

    assert result.regulatorio == RiskLevel.CRITICO
    assert result.sinais_detectados.mencoes_externas == [
        ExternalMention.BANCO_CENTRAL
    ]


@pytest.mark.asyncio
async def test_mock_separates_legal_risk_from_legal_action() -> None:
    legal_risk = await _assess(
        "Houve descumprimento contratual e responsabilidade jurídica do banco."
    )
    legal_action = await _assess(
        "Vou processar o banco por este problema que continua sem solução."
    )

    assert legal_risk.sinais_detectados.risco_juridico_explicito is True
    assert legal_risk.sinais_detectados.mencoes_externas == []
    assert legal_action.sinais_detectados.risco_juridico_explicito is False
    assert legal_action.sinais_detectados.mencoes_externas == [
        ExternalMention.ACAO_JUDICIAL
    ]


@pytest.mark.asyncio
async def test_mock_detects_financial_reputational_and_privacy_risks() -> None:
    result = await _assess(
        "Meus dados foram expostos, perdi todo meu dinheiro e vou publicar "
        "o caso nas redes sociais."
    )

    assert result.fraude == RiskLevel.CRITICO
    assert result.financeiro == RiskLevel.CRITICO
    assert result.reputacional == RiskLevel.ALTO
    assert result.privacidade == RiskLevel.CRITICO


@pytest.mark.asyncio
async def test_mock_uses_medium_financial_risk_for_routine_charge() -> None:
    result = await _assess(
        "Gostaria de entender o valor exibido na fatura deste mês."
    )

    assert result.financeiro == RiskLevel.MEDIO
