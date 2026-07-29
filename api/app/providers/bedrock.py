import asyncio
import json
from typing import Any

import boto3
from botocore.exceptions import BotoCoreError, ClientError
from pydantic import ValidationError

from app.core.errors import InvalidProviderResponseError, ProviderUnavailableError
from app.providers.base import ClassifierProvider
from app.schemas.complaint import ComplaintAnalysis

SYSTEM_PROMPT = """Você classifica reclamações de instituições financeiras.
Responda exclusivamente com um objeto JSON válido, sem markdown, contendo:
categoria, produto, sentimento, urgencia e resumo.

Valores permitidos:
- categoria: Cobrança Indevida; Fraude/Transação Não Reconhecida; Atendimento;
  Renegociação; Falha Operacional; Privacidade e Segurança; Outros
- produto: Cartão de Crédito; Conta Corrente; Pix; Empréstimo/Financiamento;
  Seguro; Investimentos; Outros
- sentimento: Positivo; Neutro; Negativo; Crítico
- urgencia: Baixa; Média; Alta; Crítica

O resumo deve ser objetivo, em português, e ter no máximo 300 caracteres.
Não inclua dados ou campos que não estejam no texto enviado."""


class BedrockClassifierProvider(ClassifierProvider):
    name = "bedrock"

    def __init__(
        self,
        *,
        region: str,
        model_id: str,
        client: Any | None = None,
    ) -> None:
        if not model_id:
            raise ProviderUnavailableError(
                "BEDROCK_MODEL_ID deve ser configurado para usar o Bedrock."
            )
        self.model_id = model_id
        self._client = client or boto3.client("bedrock-runtime", region_name=region)

    async def classify(self, text: str) -> ComplaintAnalysis:
        try:
            response = await asyncio.to_thread(
                self._client.converse,
                modelId=self.model_id,
                system=[{"text": SYSTEM_PROMPT}],
                messages=[
                    {
                        "role": "user",
                        "content": [{"text": f"Reclamação:\n{text}"}],
                    }
                ],
                inferenceConfig={"temperature": 0, "maxTokens": 500},
            )
        except (BotoCoreError, ClientError) as exc:
            raise ProviderUnavailableError(
                "Não foi possível consultar o AWS Bedrock."
            ) from exc

        try:
            content = response["output"]["message"]["content"]
            raw_text = next(item["text"] for item in content if "text" in item)
            payload = json.loads(raw_text)
            return ComplaintAnalysis.model_validate(payload)
        except (KeyError, StopIteration, TypeError, json.JSONDecodeError, ValidationError) as exc:
            raise InvalidProviderResponseError() from exc

