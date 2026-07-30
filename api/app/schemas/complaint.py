from __future__ import annotations

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, model_validator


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


class RiskLevel(str, Enum):
    BAIXO = "Baixo"
    MEDIO = "Médio"
    ALTO = "Alto"
    CRITICO = "Crítico"


class ExternalMention(str, Enum):
    BANCO_CENTRAL = "Banco Central"
    PROCON = "Procon"
    ACAO_JUDICIAL = "Ação judicial"


class EscalationLevel(str, Enum):
    IMEDIATA = "Imediata"
    PRIORITARIA = "Prioritária"
    NORMAL = "Normal"
    SEM_ESCALACAO = "Sem escalação"


class EscalationDestination(str, Enum):
    PREVENCAO_FRAUDES = "Prevenção a Fraudes"
    COMPLIANCE = "Compliance"
    SEGURANCA_INFORMACAO = "Segurança da Informação"
    JURIDICO = "Jurídico"
    OUVIDORIA = "Ouvidoria"
    ATENDIMENTO_ESPECIALIZADO = "Atendimento Especializado"


class EscalationRule(str, Enum):
    ESC_001 = "ESC-001"
    ESC_002 = "ESC-002"
    ESC_003 = "ESC-003"
    ESC_004 = "ESC-004"
    ESC_005 = "ESC-005"
    ESC_006 = "ESC-006"
    ESC_007 = "ESC-007"
    ESC_008 = "ESC-008"


class EscalationReason(str, Enum):
    PRIVACIDADE_CRITICA = "Risco de privacidade crítico"
    FRAUDE_CRITICA = "Risco de fraude crítico"
    REGULATORIO_CRITICO = "Risco regulatório crítico"
    RISCO_JURIDICO = "Risco jurídico explícito"
    BANCO_CENTRAL = "Menção ao Banco Central"
    PROCON = "Menção ao Procon"
    ACAO_JUDICIAL = "Ação judicial mencionada"
    PRIVACIDADE_ALTA = "Risco de privacidade alto"
    FRAUDE_ALTA = "Risco de fraude alto"
    REGULATORIO_ALTO = "Risco regulatório alto"
    FINANCEIRO_ALTO = "Risco financeiro alto"
    REPUTACIONAL_ALTO = "Risco reputacional alto"
    FINANCEIRO_CRITICO = "Risco financeiro crítico"
    REPUTACIONAL_CRITICO = "Risco reputacional crítico"
    AUSENCIA_POLITICA = "Ausência de política aplicável"


class ComplaintInput(BaseModel):
    texto: str = Field(min_length=10, max_length=5000)


class ComplaintTriage(BaseModel):
    model_config = ConfigDict(extra="forbid")

    categoria: Categoria
    produto: Produto
    sentimento: Sentimento
    urgencia: Urgencia
    resumo: str = Field(min_length=1, max_length=300)


class RiskEvidence(BaseModel):
    model_config = ConfigDict(extra="forbid")

    politica_id: str = Field(min_length=1)
    trecho_id: str = Field(min_length=1)
    justificativa: str = Field(min_length=1)


class RiskSignals(BaseModel):
    model_config = ConfigDict(extra="forbid")

    risco_juridico_explicito: bool
    mencoes_externas: list[ExternalMention]


class RiskAssessment(BaseModel):
    model_config = ConfigDict(extra="forbid")

    fraude: RiskLevel
    regulatorio: RiskLevel
    financeiro: RiskLevel
    reputacional: RiskLevel
    privacidade: RiskLevel
    fatores_detectados: list[str]
    evidencias: list[RiskEvidence]
    sinais_detectados: RiskSignals


class RiskAnalysis(RiskAssessment):
    nivel_geral: RiskLevel


class ProviderComplaintAnalysis(ComplaintTriage):
    risco: RiskAssessment


class EscalationDecision(BaseModel):
    model_config = ConfigDict(extra="forbid")

    necessaria: bool
    nivel: EscalationLevel
    destino: EscalationDestination | None
    motivos: list[EscalationReason]
    regra_acionada: EscalationRule
    revisao_humana: bool

    @model_validator(mode="after")
    def validate_rule_contract(self) -> EscalationDecision:
        fixed_contracts = {
            EscalationRule.ESC_001: (
                True,
                EscalationLevel.IMEDIATA,
                EscalationDestination.PREVENCAO_FRAUDES,
                True,
            ),
            EscalationRule.ESC_002: (
                True,
                EscalationLevel.IMEDIATA,
                EscalationDestination.COMPLIANCE,
                True,
            ),
            EscalationRule.ESC_003: (
                True,
                EscalationLevel.IMEDIATA,
                EscalationDestination.SEGURANCA_INFORMACAO,
                True,
            ),
            EscalationRule.ESC_004: (
                True,
                EscalationLevel.PRIORITARIA,
                EscalationDestination.JURIDICO,
                True,
            ),
            EscalationRule.ESC_005: (
                True,
                EscalationLevel.PRIORITARIA,
                EscalationDestination.OUVIDORIA,
                True,
            ),
            EscalationRule.ESC_007: (
                True,
                EscalationLevel.NORMAL,
                EscalationDestination.ATENDIMENTO_ESPECIALIZADO,
                True,
            ),
            EscalationRule.ESC_008: (
                False,
                EscalationLevel.SEM_ESCALACAO,
                None,
                False,
            ),
        }
        actual_contract = (
            self.necessaria,
            self.nivel,
            self.destino,
            self.revisao_humana,
        )

        if self.regra_acionada == EscalationRule.ESC_006:
            valid_destinations = {
                EscalationDestination.PREVENCAO_FRAUDES,
                EscalationDestination.COMPLIANCE,
                EscalationDestination.SEGURANCA_INFORMACAO,
                EscalationDestination.OUVIDORIA,
                EscalationDestination.ATENDIMENTO_ESPECIALIZADO,
            }
            if (
                actual_contract[0] is not True
                or actual_contract[1] != EscalationLevel.PRIORITARIA
                or actual_contract[2] not in valid_destinations
                or actual_contract[3] is not True
            ):
                raise ValueError("Decisão inconsistente com a regra ESC-006.")
        elif actual_contract != fixed_contracts[self.regra_acionada]:
            raise ValueError(
                f"Decisão inconsistente com a regra {self.regra_acionada.value}."
            )

        if self.regra_acionada == EscalationRule.ESC_008:
            if self.motivos:
                raise ValueError("ESC-008 não pode conter motivos de escalação.")
        elif not self.motivos:
            raise ValueError("Uma escalação deve conter ao menos um motivo.")

        return self


class ComplaintAnalysis(ComplaintTriage):
    risco: RiskAnalysis
    escalacao: EscalationDecision


class AnalysisMetadata(BaseModel):
    request_id: str
    provider: str
    processed_at: datetime


class ComplaintResponse(BaseModel):
    analysis: ComplaintAnalysis
    metadata: AnalysisMetadata
