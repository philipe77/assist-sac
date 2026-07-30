import asyncio
import json
from typing import Any

import boto3
from botocore.exceptions import BotoCoreError, ClientError
from pydantic import ValidationError

from app.core.errors import (
    GuardrailInterventionError,
    InvalidProviderResponseError,
    ProviderUnavailableError,
)
from app.providers.base import ClassifierProvider
from app.schemas.complaint import ProviderComplaintAnalysis

SYSTEM_PROMPT = """Você avalia reclamações de instituições financeiras.
Responda exclusivamente com um objeto JSON válido, sem markdown, no formato:
{
  "categoria": "...",
  "produto": "...",
  "sentimento": "...",
  "urgencia": "...",
  "resumo": "...",
  "risco": {
    "fraude": "...",
    "regulatorio": "...",
    "financeiro": "...",
    "reputacional": "...",
    "privacidade": "...",
    "fatores_detectados": ["..."],
    "evidencias": [],
    "sinais_detectados": {
      "risco_juridico_explicito": false,
      "mencoes_externas": ["..."]
    }
  }
}

Valores permitidos:
- categoria: Cobrança Indevida; Fraude/Transação Não Reconhecida; Atendimento;
  Renegociação; Falha Operacional; Privacidade e Segurança; Outros
- produto: Cartão de Crédito; Conta Corrente; Pix; Empréstimo/Financiamento;
  Seguro; Investimentos; Outros
- sentimento: Positivo; Neutro; Negativo; Crítico
- urgencia: Baixa; Média; Alta; Crítica
- fraude, regulatorio, financeiro, reputacional e privacidade:
  Baixo; Médio; Alto; Crítico
- mencoes_externas: Banco Central; Procon; Ação judicial

O resumo deve ser objetivo, em português, e ter no máximo 300 caracteres.
Liste somente fatores observáveis no texto.
Marque risco_juridico_explicito apenas quando houver alegação de violação legal,
contratual ou responsabilidade jurídica. Ameaça ou existência de processo deve
ser representada somente pela menção externa "Ação judicial".
Não há políticas recuperadas nesta etapa: evidencias deve ser sempre [].
Nunca invente politica_id ou trecho_id.
Não inclua nivel_geral, escalacao ou qualquer campo além dos especificados."""


class BedrockClassifierProvider(ClassifierProvider):
    name = "bedrock"

    def __init__(
        self,
        *,
        region: str,
        model_id: str,
        guardrail_id: str,
        guardrail_version: str,
        client: Any | None = None,
    ) -> None:
        if not model_id:
            raise ProviderUnavailableError(
                "BEDROCK_MODEL_ID deve ser configurado para usar o Bedrock."
            )
        if not guardrail_id or not guardrail_version:
            raise ProviderUnavailableError(
                "BEDROCK_GUARDRAIL_ID e BEDROCK_GUARDRAIL_VERSION devem ser "
                "configurados para usar o Bedrock."
            )
        self.model_id = model_id
        self.guardrail_id = guardrail_id
        self.guardrail_version = guardrail_version
        self._client = client or boto3.client("bedrock-runtime", region_name=region)

    async def classify(self, text: str) -> ProviderComplaintAnalysis:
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
                inferenceConfig={"temperature": 0, "maxTokens": 1500},
                guardrailConfig={
                    "guardrailIdentifier": self.guardrail_id,
                    "guardrailVersion": self.guardrail_version,
                    "trace": "enabled",
                },
            )
        except (BotoCoreError, ClientError) as exc:
            raise ProviderUnavailableError(
                "Não foi possível consultar o AWS Bedrock."
            ) from exc

        if response.get("stopReason") == "guardrail_intervened":
            raise GuardrailInterventionError(self._guardrail_message(response))

        try:
            content = response["output"]["message"]["content"]
            raw_text = next(item["text"] for item in content if "text" in item)
            payload = self._parse_json_object(raw_text)
            return ProviderComplaintAnalysis.model_validate(payload)
        except (KeyError, StopIteration, TypeError, json.JSONDecodeError, ValidationError) as exc:
            raise InvalidProviderResponseError() from exc

    @staticmethod
    def _parse_json_object(raw_text: str) -> dict[str, Any]:
        start = raw_text.find("{")
        end = raw_text.rfind("}")
        if start == -1 or end < start:
            raise json.JSONDecodeError("JSON object not found", raw_text, 0)
        return json.loads(raw_text[start : end + 1])

    @staticmethod
    def _guardrail_message(response: dict[str, Any]) -> str:
        default_message = (
            "Não foi possível processar essa solicitação porque o conteúdo "
            "não atende às regras de segurança do FinGuard."
        )
        try:
            content = response["output"]["message"]["content"]
            message = next(
                item["text"].strip()
                for item in content
                if isinstance(item.get("text"), str) and item["text"].strip()
            )
            return message
        except (KeyError, StopIteration, TypeError):
            return default_message
