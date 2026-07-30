# FinGuard

Assistente inteligente para classificar reclamações recebidas por instituições
financeiras. O projeto reúne uma API FastAPI e uma aplicação React no mesmo
repositório. A navegação SPA usa a History API do navegador, sem dependência de
roteamento no bundle.

## Estrutura

```text
.
├── api/
│   ├── app/
│   │   ├── api/routes/
│   │   ├── core/
│   │   ├── providers/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── tests/
│   │   └── main.py
│   ├── requirements.txt
│   └── requirements-dev.txt
└── apps/
    └── web/
        ├── public/
        ├── src/
        ├── tests/
        └── package.json
```

O MVP não persiste reclamações. O Dashboard e o Processamento em lote são rotas
preparadas para evoluções futuras.

## Requisitos

- Python 3.10+
- Node.js 20+
- npm 10+

## Backend

Crie o ambiente virtual e instale as dependências:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r api/requirements-dev.txt
```

Copie a configuração de exemplo:

```bash
cp api/.env.example api/.env
```

Inicie a API:

```bash
.venv/bin/uvicorn app.main:app --app-dir api --reload
```

A documentação interativa estará em
[http://localhost:8000/docs](http://localhost:8000/docs).

### Endpoints

- `GET /api/v1/health`
- `POST /api/v1/complaints/analyze`

Exemplo de requisição:

```bash
curl -X POST http://localhost:8000/api/v1/complaints/analyze \
  -H 'Content-Type: application/json' \
  -d '{"texto":"Existe uma cobrança não reconhecida na fatura do meu cartão."}'
```

### Providers

O provider `bedrock` é o padrão. Ele usa o Amazon Nova Lite em chamadas
independentes para os agentes de triagem e risco. O guardrail do FinGuard é
aplicado tanto à entrada quanto à saída de cada chamada. O provider `mock`
continua disponível para desenvolvimento e testes isolados, selecionando
`CLASSIFIER_PROVIDER=mock`.

O modelo não decide a escalação. O backend recalcula o risco geral pelo maior
nível entre as dimensões e aplica uma matriz determinística.

### Orquestração LangGraph

Cada análise executa um `StateGraph` compilado e reutilizável:

```text
START
  → triage_agent
  → risk_agent
  → policy_agent
  → decision_engine
  → END
```

- `triage_agent`: classifica categoria, produto, sentimento, urgência e resumo.
- `risk_agent`: avalia as cinco dimensões, fatores e sinais estruturados.
- `policy_agent`: ponto de extensão para o RAG; no MVP retorna `evidencias: []`.
- `decision_engine`: calcula `nivel_geral` e aplica as regras ESC-001 a ESC-008.

O grafo mantém estado apenas durante a requisição e não usa checkpointer ou
memória persistente. A ausência de política aplicável gera revisão humana normal
pela regra `ESC-007`, salvo quando uma regra de maior prioridade já tiver sido
acionada.

Configuração do AWS Bedrock em `api/.env`:

```dotenv
CLASSIFIER_PROVIDER=bedrock
AWS_REGION=us-east-1
BEDROCK_MODEL_ID=amazon.nova-lite-v1:0
BEDROCK_GUARDRAIL_ID=gwn1vqw2xuuh
BEDROCK_GUARDRAIL_VERSION=DRAFT
```

As credenciais são obtidas pela cadeia padrão do `boto3`, como perfil local,
variáveis de ambiente ou IAM Role. Quando Bedrock está selecionado, falhas são
retornadas explicitamente; não há fallback silencioso para o Mock.

Quando o guardrail bloqueia uma entrada ou saída, a API responde com status 422:

```json
{
  "error": {
    "code": "guardrail_intervened",
    "message": "Não foi possível processar essa solicitação porque o conteúdo não atende às regras de segurança do FinGuard.",
    "request_id": "550e8400-e29b-41d4-a716-446655440000"
  }
}
```

`CORS_ORIGINS` deve ser uma lista JSON:

```dotenv
CORS_ORIGINS=["http://localhost:5173"]
```

## Frontend

Instale as dependências localmente:

```bash
npm --prefix apps/web install
```

Copie a configuração e inicie o Vite:

```bash
cp apps/web/.env.example apps/web/.env
npm --prefix apps/web run dev
```

Acesse [http://localhost:5173](http://localhost:5173).

Variáveis disponíveis:

- `VITE_API_URL`: base versionada da API.
- `VITE_APP_ENV`: identificação exibida no cabeçalho.

## Testes e qualidade

Backend:

```bash
.venv/bin/pytest
```

Frontend:

```bash
npm --prefix apps/web test
npm --prefix apps/web run typecheck
npm --prefix apps/web run build
```

## Contrato principal

A API recebe:

```json
{
  "texto": "Texto da reclamação"
}
```

E retorna a triagem, a análise de risco, a escalação calculada e metadados
rastreáveis:

```json
{
  "analysis": {
    "categoria": "Cobrança Indevida",
    "produto": "Cartão de Crédito",
    "sentimento": "Crítico",
    "urgencia": "Alta",
    "resumo": "Cliente relata cobrança não reconhecida.",
    "risco": {
      "fraude": "Alto",
      "regulatorio": "Baixo",
      "financeiro": "Médio",
      "reputacional": "Baixo",
      "privacidade": "Baixo",
      "fatores_detectados": [
        "Possível fraude ou transação não reconhecida"
      ],
      "evidencias": [],
      "sinais_detectados": {
        "risco_juridico_explicito": false,
        "mencoes_externas": []
      },
      "nivel_geral": "Alto"
    },
    "escalacao": {
      "necessaria": true,
      "nivel": "Prioritária",
      "destino": "Prevenção a Fraudes",
      "motivos": [
        "Risco de fraude alto",
        "Ausência de política aplicável"
      ],
      "regra_acionada": "ESC-006",
      "revisao_humana": true
    }
  },
  "metadata": {
    "request_id": "550e8400-e29b-41d4-a716-446655440000",
    "provider": "mock",
    "processed_at": "2026-07-29T12:00:00Z"
  }
}
```

### Matriz de escalação

As regras são avaliadas nesta ordem:

| Prioridade | Regra | Condição | Nível | Destino |
| --- | --- | --- | --- | --- |
| 1 | ESC-003 | Privacidade crítica | Imediata | Segurança da Informação |
| 2 | ESC-001 | Fraude crítica | Imediata | Prevenção a Fraudes |
| 3 | ESC-002 | Regulatório crítico | Imediata | Compliance |
| 4 | ESC-004 | Risco jurídico explícito | Prioritária | Jurídico |
| 5 | ESC-005 | Banco Central, Procon ou ação judicial | Prioritária | Ouvidoria |
| 6 | ESC-006 | Outro risco alto ou crítico | Prioritária | Área correspondente |
| 7 | ESC-007 | Ausência de política aplicável | Normal | Atendimento Especializado |
| 8 | ESC-008 | Somente riscos baixos ou médios, com evidência | Sem escalação | — |

Na `ESC-006`, o backend escolhe primeiro a maior severidade e desempata por
privacidade, fraude, regulatório, financeiro e reputacional. Risco financeiro
vai para Atendimento Especializado e risco reputacional para Ouvidoria.

Erros seguem o formato:

```json
{
  "error": {
    "code": "validation_error",
    "message": "Verifique os dados enviados e tente novamente.",
    "request_id": "550e8400-e29b-41d4-a716-446655440000"
  }
}
```
