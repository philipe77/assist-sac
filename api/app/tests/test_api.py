from uuid import UUID

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_health(client: AsyncClient) -> None:
    response = await client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "environment": "test",
        "provider": "mock",
    }
    UUID(response.headers["X-Request-ID"])


@pytest.mark.asyncio
async def test_analyzes_complaint_with_controlled_taxonomy(
    client: AsyncClient,
) -> None:
    response = await client.post(
        "/api/v1/complaints/analyze",
        json={
            "texto": (
                "Estou revoltado com uma cobrança não reconhecida "
                "na fatura do meu cartão. Preciso de ajuda urgente."
            )
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["analysis"]["categoria"] == "Cobrança Indevida"
    assert payload["analysis"]["produto"] == "Cartão de Crédito"
    assert payload["analysis"]["sentimento"] == "Crítico"
    assert payload["analysis"]["urgencia"] == "Alta"
    assert payload["metadata"]["provider"] == "mock"
    UUID(payload["metadata"]["request_id"])


@pytest.mark.asyncio
async def test_mock_is_deterministic(client: AsyncClient) -> None:
    complaint = {"texto": "Meu Pix está bloqueado e não consigo fazer pagamentos."}

    first = (await client.post("/api/v1/complaints/analyze", json=complaint)).json()
    second = (await client.post("/api/v1/complaints/analyze", json=complaint)).json()

    assert first["analysis"] == second["analysis"]
    assert first["analysis"]["produto"] == "Pix"
    assert first["analysis"]["categoria"] == "Falha Operacional"


@pytest.mark.asyncio
async def test_rejects_short_complaint_with_standard_error(
    client: AsyncClient,
) -> None:
    response = await client.post(
        "/api/v1/complaints/analyze",
        json={"texto": "curto"},
    )

    assert response.status_code == 422
    payload = response.json()
    assert payload["error"]["code"] == "validation_error"
    assert payload["error"]["message"]
    UUID(payload["error"]["request_id"])
    assert payload["error"]["details"]


@pytest.mark.asyncio
async def test_rejects_complaint_over_limit(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/complaints/analyze",
        json={"texto": "a" * 5001},
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"
