from typing import Awaitable, Callable

from fastapi import Request
from fastapi.responses import JSONResponse


async def organization_middleware(
        request: Request,
        call_next: Callable[[Request], Awaitable]
):
    """
    Middleware для обработки X-Organization-Id заголовка
    """
    # Извлекаем ID организации из заголовка
    organization_id = request.headers.get("X-Organization-Id")

    if organization_id:
        try:
            organization_id = int(organization_id)
            request.state.organization_id = organization_id
        except ValueError:
            return JSONResponse(
                status_code=400,
                content={"detail": "Invalid X-Organization-Id header"}
            )
    else:
        # Для некоторых эндпоинтов (например, регистрации) организация может быть не указана
        request.state.organization_id = None

    response = await call_next(request)
    return response
