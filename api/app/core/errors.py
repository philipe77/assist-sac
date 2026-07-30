from typing import Any

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


class AppError(Exception):
    def __init__(self, code: str, message: str, status_code: int) -> None:
        self.code = code
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class ProviderUnavailableError(AppError):
    def __init__(self, message: str = "O provedor de IA está indisponível.") -> None:
        super().__init__("provider_unavailable", message, 503)


class InvalidProviderResponseError(AppError):
    def __init__(
        self, message: str = "O provedor retornou uma resposta inválida."
    ) -> None:
        super().__init__("invalid_provider_response", message, 502)


class GuardrailInterventionError(AppError):
    def __init__(
        self,
        message: str = (
            "Não foi possível processar essa solicitação porque o conteúdo "
            "não atende às regras de segurança do FinGuard."
        ),
    ) -> None:
        super().__init__("guardrail_intervened", message, 422)


def _error_response(
    request: Request,
    *,
    code: str,
    message: str,
    status_code: int,
    details: Any | None = None,
) -> JSONResponse:
    error: dict[str, Any] = {
        "code": code,
        "message": message,
        "request_id": getattr(request.state, "request_id", "unknown"),
    }
    if details is not None:
        error["details"] = details
    return JSONResponse(status_code=status_code, content={"error": error})


async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    return _error_response(
        request,
        code=exc.code,
        message=exc.message,
        status_code=exc.status_code,
    )


async def validation_error_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    return _error_response(
        request,
        code="validation_error",
        message="Verifique os dados enviados e tente novamente.",
        status_code=422,
        details=exc.errors(),
    )


async def unhandled_error_handler(request: Request, exc: Exception) -> JSONResponse:
    return _error_response(
        request,
        code="internal_error",
        message="Não foi possível concluir a solicitação.",
        status_code=500,
    )
