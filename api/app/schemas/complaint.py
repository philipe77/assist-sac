from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class Categoria(str, Enum):
    COBRANCA_INDEVIDA = "Cobrança Indevida"
    FRAUDE = "Fraude/Transação Não Reconhecida"
    ATENDIMENTO = "Atendimento"
    RENEGOCIACAO = "Renegociação"
    FALHA_OPERACIONAL = "Falha Operacional"
    PRIVACIDADE = "Privacidade e Segurança"
    OUTROS = "Outros"


class Produto(str, Enum):
    CARTAO = "Cartão de Crédito"
    CONTA_CORRENTE = "Conta Corrente"
    PIX = "Pix"
    EMPRESTIMO = "Empréstimo/Financiamento"
    SEGURO = "Seguro"
    INVESTIMENTOS = "Investimentos"
    OUTROS = "Outros"


class Sentimento(str, Enum):
    POSITIVO = "Positivo"
    NEUTRO = "Neutro"
    NEGATIVO = "Negativo"
    CRITICO = "Crítico"


class Urgencia(str, Enum):
    BAIXA = "Baixa"
    MEDIA = "Média"
    ALTA = "Alta"
    CRITICA = "Crítica"


class ComplaintInput(BaseModel):
    texto: str = Field(min_length=10, max_length=5000)


class ComplaintAnalysis(BaseModel):
    categoria: Categoria
    produto: Produto
    sentimento: Sentimento
    urgencia: Urgencia
    resumo: str = Field(min_length=1, max_length=300)


class AnalysisMetadata(BaseModel):
    request_id: str
    provider: str
    processed_at: datetime


class ComplaintResponse(BaseModel):
    analysis: ComplaintAnalysis
    metadata: AnalysisMetadata

