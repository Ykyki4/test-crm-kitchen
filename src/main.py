from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.routers import (
    activities_router,
    analytics_router,
    auth_router,
    contacts_router,
    deals_router,
    organizations_router,
    tasks_router,
)
from src.core.config import settings
from src.core.exceptions import (
    BusinessLogicError,
    ContactHasActiveDealsError,
    DealAmountTooLowError,
    DueDateInPastError,
    InsufficientPermissionsError,
    OrganizationMismatchError,
    business_logic_exception_handler,
    contact_has_active_deals_handler,
    deal_amount_too_low_handler,
    due_date_in_past_handler,
    insufficient_permissions_handler,
    organization_mismatch_handler,
)
from src.core.middleware import organization_middleware

app = FastAPI(
    title="Mini CRM API",
    version="1.0.0",
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

app.add_exception_handler(BusinessLogicError, business_logic_exception_handler)
app.add_exception_handler(ContactHasActiveDealsError, contact_has_active_deals_handler)
app.add_exception_handler(DealAmountTooLowError, deal_amount_too_low_handler)
app.add_exception_handler(DueDateInPastError, due_date_in_past_handler)
app.add_exception_handler(InsufficientPermissionsError, insufficient_permissions_handler)
app.add_exception_handler(OrganizationMismatchError, organization_mismatch_handler)

app.middleware("http")(organization_middleware)

# CORS
if settings.BACKEND_CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin) for origin in settings.BACKEND_CORS_ORIGINS],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["X-Organization-Id", "Authorization"],
    )

# Подключаем маршруты
app.include_router(auth_router, prefix=settings.API_V1_STR, tags=["auth"])
app.include_router(organizations_router, prefix=settings.API_V1_STR, tags=["organizations"])
app.include_router(contacts_router, prefix=settings.API_V1_STR, tags=["contacts"])
app.include_router(deals_router, prefix=settings.API_V1_STR, tags=["deals"])
app.include_router(tasks_router, prefix=settings.API_V1_STR, tags=["tasks"])
app.include_router(activities_router, prefix=settings.API_V1_STR, tags=["activities"])
app.include_router(analytics_router, prefix=settings.API_V1_STR, tags=["analytics"])

@app.get("/")
async def root():
    return {"message": "Welcome to Mini CRM API"}

@app.get("/health")
async def health_check():
    return {"status": "ok"}
