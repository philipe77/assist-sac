import pytest

from app.providers.mock import MockClassifierProvider
from app.schemas.complaint import ExternalMention, RiskLevel


@pytest.mark.asyncio
async def test_mock_detects_regulatory_and_external_risk() -> None:
    result = await MockClassifierProvider().classify(
        "Vou denunciar esta cobrança ao Banco Central imediatamente."
    )

    assert result.risco.regulatorio == RiskLevel.CRITICO
    assert result.risco.sinais_detectados.mencoes_externas == [
        ExternalMention.BANCO_CENTRAL
    ]


@pytest.mark.asyncio
async def test_mock_separates_legal_risk_from_legal_action() -> None:
    provider = MockClassifierProvider()

    legal_risk = await provider.classify(
        "Houve descumprimento contratual e responsabilidade jurídica do banco."
    )
    legal_action = await provider.classify(
        "Vou processar o banco por este problema que continua sem solução."
    )

    assert legal_risk.risco.sinais_detectados.risco_juridico_explicito is True
    assert legal_risk.risco.sinais_detectados.mencoes_externas == []
    assert legal_action.risco.sinais_detectados.risco_juridico_explicito is False
    assert legal_action.risco.sinais_detectados.mencoes_externas == [
        ExternalMention.ACAO_JUDICIAL
    ]


@pytest.mark.asyncio
async def test_mock_detects_financial_reputational_and_privacy_risks() -> None:
    result = await MockClassifierProvider().classify(
        "Meus dados foram expostos, perdi todo meu dinheiro e vou publicar "
        "o caso nas redes sociais."
    )

    assert result.risco.fraude == RiskLevel.CRITICO
    assert result.risco.financeiro == RiskLevel.CRITICO
    assert result.risco.reputacional == RiskLevel.ALTO
    assert result.risco.privacidade == RiskLevel.CRITICO
    assert result.risco.evidencias == []


@pytest.mark.asyncio
async def test_mock_uses_medium_financial_risk_for_routine_charge() -> None:
    result = await MockClassifierProvider().classify(
        "Gostaria de entender o valor exibido na fatura deste mês."
    )

    assert result.risco.financeiro == RiskLevel.MEDIO
