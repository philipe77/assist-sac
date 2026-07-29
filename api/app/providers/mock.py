import re
import unicodedata

from app.providers.base import ClassifierProvider
from app.schemas.complaint import (
    Categoria,
    ComplaintAnalysis,
    Produto,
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

    async def classify(self, text: str) -> ComplaintAnalysis:
        normalized = _normalize(text)
        return ComplaintAnalysis(
            categoria=self._category(normalized),
            produto=self._product(normalized),
            sentimento=self._sentiment(normalized),
            urgencia=self._urgency(normalized),
            resumo=self._summary(text),
        )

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

