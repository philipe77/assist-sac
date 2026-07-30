import re
import unicodedata

from app.providers.base import ClassifierProvider
from app.schemas.complaint import (
    Categoria,
    ComplaintTriage,
    ExternalMention,
    Produto,
    RiskAssessment,
    RiskLevel,
    RiskSignals,
    Sentimento,
    Urgencia,
)


def _normalize(value: str) -> str:
    decomposed = unicodedata.normalize("NFKD", value)
    without_accents = "".join(char for char in decomposed if not unicodedata.combining(char))
    return re.sub(r"\s+", " ", without_accents.lower()).strip()


def _contains(text: str, *terms: str) -> bool:
    return any(term in text for term in terms)


class MockClassifierProvider(ClassifierProvider):
    name = "mock"

    async def triage(self, text: str) -> ComplaintTriage:
        normalized = _normalize(text)
        return ComplaintTriage(
            categoria=self._category(normalized),
            produto=self._product(normalized),
            sentimento=self._sentiment(normalized),
            urgencia=self._urgency(normalized),
            resumo=self._summary(text),
        )

    async def assess_risk(
        self,
        text: str,
        triage: ComplaintTriage,
    ) -> RiskAssessment:
        _ = triage
        return self._risk(_normalize(text))

    @staticmethod
    def _category(text: str) -> Categoria:
        if _contains(text, "cobranca", "cobrado", "tarifa", "fatura", "juros"):
            return Categoria.COBRANCA_INDEVIDA
        if _contains(text, "fraude", "nao reconheco", "nao reconhecida", "clonad"):
            return Categoria.FRAUDE
        if _contains(text, "lgpd", "dados pessoais", "vazamento", "privacidade", "senha"):
            return Categoria.PRIVACIDADE
        if _contains(text, "renegoci", "acordo", "parcelar divida"):
            return Categoria.RENEGOCIACAO
        if _contains(text, "atendente", "atendimento", "protocolo", "agencia"):
            return Categoria.ATENDIMENTO
        if _contains(text, "erro", "indisponivel", "nao funciona", "bloqueado"):
            return Categoria.FALHA_OPERACIONAL
        return Categoria.OUTROS

    @staticmethod
    def _product(text: str) -> Produto:
        if _contains(text, "cartao", "fatura", "limite"):
            return Produto.CARTAO
        if _contains(text, "pix"):
            return Produto.PIX
        if _contains(text, "emprestimo", "financiamento", "credito consignado"):
            return Produto.EMPRESTIMO
        if _contains(text, "seguro", "sinistro"):
            return Produto.SEGURO
        if _contains(text, "investimento", "aplicacao", "rendimento"):
            return Produto.INVESTIMENTOS
        if _contains(text, "conta", "saldo", "agencia", "tarifa"):
            return Produto.CONTA_CORRENTE
        return Produto.OUTROS

    @staticmethod
    def _sentiment(text: str) -> Sentimento:
        if _contains(text, "absurdo", "revoltad", "desesperad", "inadmissivel", "processo"):
            return Sentimento.CRITICO
        if _contains(text, "insatisfeit", "problema", "nao consigo", "erro", "reclamo"):
            return Sentimento.NEGATIVO
        if _contains(text, "agradeco", "satisfeit", "resolvido", "excelente"):
            return Sentimento.POSITIVO
        if _contains(text, "nao reconhec", "fraude", "bloquead"):
            return Sentimento.CRITICO
        return Sentimento.NEUTRO

    @staticmethod
    def _urgency(text: str) -> Urgencia:
        if _contains(text, "risco de vida", "todo meu dinheiro", "conta invadida"):
            return Urgencia.CRITICA
        if _contains(
            text,
            "urgente",
            "imediatamente",
            "fraude",
            "nao reconhec",
            "bloquead",
            "vazamento",
        ):
            return Urgencia.ALTA
        if _contains(text, "cobranca", "erro", "problema", "prazo", "atraso"):
            return Urgencia.MEDIA
        return Urgencia.BAIXA

    @staticmethod
    def _summary(text: str) -> str:
        clean_text = re.sub(r"\s+", " ", text).strip()
        if len(clean_text) > 177:
            clean_text = f"{clean_text[:177].rstrip()}..."
        first_letter_lower = clean_text[:1].lower() + clean_text[1:]
        return f"Cliente relata que {first_letter_lower.rstrip('.') }."

    @staticmethod
    def _risk(text: str) -> RiskAssessment:
        fraud_detected = _contains(
            text,
            "fraude",
            "nao reconhec",
            "clonad",
        )
        critical_fraud = _contains(
            text,
            "conta invadida",
            "todo meu dinheiro",
            "cartao clonado",
        )
        central_bank_mentioned = _contains(text, "banco central", "bacen")
        procon_mentioned = _contains(text, "procon")
        legal_action_mentioned = _contains(
            text,
            "acao judicial",
            "processo judicial",
            "processar",
        )
        explicit_legal_risk = _contains(
            text,
            "violacao legal",
            "violacao de lei",
            "descumprimento de lei",
            "descumprimento contratual",
            "responsabilidade juridica",
        )
        critical_financial_risk = _contains(
            text,
            "todo meu dinheiro",
            "perda total",
        )
        high_financial_risk = _contains(
            text,
            "prejuizo",
            "dinheiro sumiu",
            "perdi dinheiro",
        )
        medium_financial_risk = _contains(
            text,
            "cobranca",
            "fatura",
            "saldo",
            "valor",
        )
        reputational_risk = _contains(
            text,
            "imprensa",
            "redes sociais",
            "publicar",
            "expor o banco",
        )
        critical_privacy_risk = _contains(
            text,
            "vazamento",
            "dados expostos",
            "dados foram expostos",
            "senha vazada",
        )
        high_privacy_risk = _contains(
            text,
            "lgpd",
            "dados pessoais",
            "privacidade",
            "conta invadida",
        )

        if critical_fraud:
            fraud_level = RiskLevel.CRITICO
        elif fraud_detected:
            fraud_level = RiskLevel.ALTO
        else:
            fraud_level = RiskLevel.BAIXO

        if central_bank_mentioned:
            regulatory_level = RiskLevel.CRITICO
        elif procon_mentioned or explicit_legal_risk:
            regulatory_level = RiskLevel.ALTO
        else:
            regulatory_level = RiskLevel.BAIXO

        if critical_financial_risk:
            financial_level = RiskLevel.CRITICO
        elif high_financial_risk:
            financial_level = RiskLevel.ALTO
        elif medium_financial_risk:
            financial_level = RiskLevel.MEDIO
        else:
            financial_level = RiskLevel.BAIXO

        if critical_privacy_risk:
            privacy_level = RiskLevel.CRITICO
        elif high_privacy_risk:
            privacy_level = RiskLevel.ALTO
        else:
            privacy_level = RiskLevel.BAIXO

        factors: list[str] = []
        if fraud_detected or critical_fraud:
            factors.append("Possível fraude ou transação não reconhecida")
        if central_bank_mentioned or procon_mentioned:
            factors.append("Menção a órgão regulador ou de defesa do consumidor")
        if high_financial_risk or critical_financial_risk:
            factors.append("Possível prejuízo financeiro relevante")
        if reputational_risk:
            factors.append("Possível exposição pública")
        if high_privacy_risk or critical_privacy_risk:
            factors.append("Possível incidente de privacidade")
        if explicit_legal_risk:
            factors.append("Risco jurídico explícito")
        if legal_action_mentioned:
            factors.append("Ação judicial mencionada")

        external_mentions: list[ExternalMention] = []
        if central_bank_mentioned:
            external_mentions.append(ExternalMention.BANCO_CENTRAL)
        if procon_mentioned:
            external_mentions.append(ExternalMention.PROCON)
        if legal_action_mentioned:
            external_mentions.append(ExternalMention.ACAO_JUDICIAL)

        return RiskAssessment(
            fraude=fraud_level,
            regulatorio=regulatory_level,
            financeiro=financial_level,
            reputacional=(
                RiskLevel.ALTO if reputational_risk else RiskLevel.BAIXO
            ),
            privacidade=privacy_level,
            fatores_detectados=factors,
            sinais_detectados=RiskSignals(
                risco_juridico_explicito=explicit_legal_risk,
                mencoes_externas=external_mentions,
            ),
        )
