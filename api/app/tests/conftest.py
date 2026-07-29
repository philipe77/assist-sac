import pytest
from httpx import ASGITransport, AsyncClient

from app.core.config import Settings
from app.main import create_app


@pytest.fixture
async def client():
    app = create_app(
        Settings(
            app_env="test",
            classifier_provider="mock",
            cors_origins=["http://localhost:5173"],
        )
    )
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as async_client:
        yield async_client
