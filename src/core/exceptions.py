from fastapi import status
from fastapi.responses import JSONResponse


class BusinessLogicError(Exception):
    """Базовый класс для бизнес-логических ошибок"""
    pass


class ContactHasActiveDealsError(BusinessLogicError):
    """Ошибка: контакт имеет активные сделки и не может быть удален"""
    pass


class DealAmountTooLowError(BusinessLogicError):
    """Ошибка: сумма сделки слишком мала для статуса 'won'"""
    pass


class DueDateInPastError(BusinessLogicError):
    """Ошибка: дата выполнения задачи в прошлом"""
    pass


class InsufficientPermissionsError(BusinessLogicError):
    """Ошибка: недостаточно прав для выполнения действия"""
    pass


class OrganizationMismatchError(BusinessLogicError):
    """Ошибка: сущности принадлежат разным организациям"""
    pass


# Обработчики исключений
async def business_logic_exception_handler(request, exc: BusinessLogicError):
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"detail": str(exc)}
    )


async def contact_has_active_deals_handler(request, exc: ContactHasActiveDealsError):
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"detail": "Cannot delete contact with active deals"}
    )


async def deal_amount_too_low_handler(request, exc: DealAmountTooLowError):
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"detail": "Deal amount must be greater than 0 for 'won' status"}
    )


async def due_date_in_past_handler(request, exc: DueDateInPastError):
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"detail": "Due date cannot be in the past"}
    )


async def insufficient_permissions_handler(request, exc: InsufficientPermissionsError):
    return JSONResponse(
        status_code=status.HTTP_403_FORBIDDEN,
        content={"detail": str(exc)}
    )


async def organization_mismatch_handler(request, exc: OrganizationMismatchError):
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"detail": str(exc)}
    )
