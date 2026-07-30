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

O provider `bedrock` é o padrão. Ele usa o Amazon Nova Lite e aplica o guardrail
do FinGuard tanto à entrada quanto à saída. O provider `mock` continua disponível
para desenvolvimento e testes isolados, selecionando
`CLASSIFIER_PROVIDER=mock`.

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

E retorna a classificação acompanhada de metadados rastreáveis:

```json
{
  "analysis": {
    "categoria": "Cobrança Indevida",
    "produto": "Cartão de Crédito",
    "sentimento": "Crítico",
    "urgencia": "Alta",
    "resumo": "Cliente relata cobrança não reconhecida."
  },
  "metadata": {
    "request_id": "550e8400-e29b-41d4-a716-446655440000",
    "provider": "mock",
    "processed_at": "2026-07-29T12:00:00Z"
  }
}
```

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
