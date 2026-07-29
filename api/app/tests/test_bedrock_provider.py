from unittest.mock import Mock

import pytest
from botocore.exceptions import ClientError

from app.core.errors import InvalidProviderResponseError, ProviderUnavailableError
from app.providers.bedrock import BedrockClassifierProvider


def _response(text: str) -> dict:
    return {"output": {"message": {"content": [{"text": text}]}}}


@pytest.mark.asyncio
async def test_bedrock_validates_a_successful_response() -> None:
    client = Mock()
    client.converse.return_value = _response(
        """{
          "categoria": "Fraude/Transação Não Reconhecida",
          "produto": "Pix",
          "sentimento": "Crítico",
          "urgencia": "Alta",
          "resumo": "Cliente relata uma transferência Pix não reconhecida."
        }"""
    )
    provider = BedrockClassifierProvider(
        region="us-east-1",
        model_id="test-model",
        client=client,
    )

    result = await provider.classify("Não reconheço este Pix.")

    assert result.produto.value == "Pix"
    client.converse.assert_called_once()


@pytest.mark.asyncio
async def test_bedrock_rejects_invalid_json() -> None:
    client = Mock()
    client.converse.return_value = _response("não é json")
    provider = BedrockClassifierProvider(
        region="us-east-1",
        model_id="test-model",
        client=client,
    )

    with pytest.raises(InvalidProviderResponseError):
        await provider.classify("Uma reclamação válida para análise.")


@pytest.mark.asyncio
async def test_bedrock_reports_unavailability() -> None:
    client = Mock()
    client.converse.side_effect = ClientError(
        {"Error": {"Code": "ServiceUnavailable", "Message": "Unavailable"}},
        "Converse",
    )
    provider = BedrockClassifierProvider(
        region="us-east-1",
        model_id="test-model",
        client=client,
    )

    with pytest.raises(ProviderUnavailableError):
        await provider.classify("Uma reclamação válida para análise.")

