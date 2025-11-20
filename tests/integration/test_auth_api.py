import pytest
from unittest.mock import AsyncMock, patch
from fastapi import HTTPException

from src.services.auth import AuthService
from src.repositories.user import UserRepository
from src.schemas.auth import UserLogin, UserRegister
from src.auth.security import get_password_hash


@pytest.mark.asyncio
async def test_auth_service_register_user(db_session):
    user_repo = UserRepository(db_session)
    auth_service = AuthService(user_repo)

    user_data = {
        "email": "newuser@example.com",
        "password": "password123",
        "name": "New User",
        "organization_name": "New Organization"
    }

    # Регистрируем нового пользователя
    token = await auth_service.register_user(**user_data)

    assert token.access_token is not None
    assert token.token_type == "bearer"
    assert token.refresh_token is not None

    # Проверяем, что пользователь действительно создан
    created_user = await user_repo.get_by_email("newuser@example.com")
    assert created_user is not None
    assert created_user.name == "New User"
    assert created_user.email == "newuser@example.com"


@pytest.mark.asyncio
async def test_auth_service_register_existing_user(db_session):
    user_repo = UserRepository(db_session)
    auth_service = AuthService(user_repo)

    # Сначала регистрируем пользователя
    await auth_service.register_user(
        email="existing@example.com",
        password="password123",
        name="Existing User",
        organization_name="Existing Organization"
    )

    # Пытаемся зарегистрировать того же пользователя снова
    with pytest.raises(HTTPException) as exc_info:
        await auth_service.register_user(
            email="existing@example.com",
            password="password123",
            name="Existing User",
            organization_name="Existing Organization"
        )

    assert exc_info.value.status_code == 400
    assert "already exists" in exc_info.value.detail


@pytest.mark.asyncio
async def test_auth_service_authenticate_user(db_session):
    user_repo = UserRepository(db_session)
    auth_service = AuthService(user_repo)

    # Сначала регистрируем пользователя
    await auth_service.register_user(
        email="auth@example.com",
        password="password123",
        name="Auth User",
        organization_name="Auth Organization"
    )

    login_data = UserLogin(email="auth@example.com", password="password123")
    token = await auth_service.authenticate_user(login_data)

    assert token.access_token is not None
    assert token.token_type == "bearer"


@pytest.mark.asyncio
async def test_auth_service_authenticate_invalid_credentials(db_session):
    user_repo = UserRepository(db_session)
    auth_service = AuthService(user_repo)

    # Регистрируем пользователя
    await auth_service.register_user(
        email="wrong@example.com",
        password="password123",
        name="Wrong User",
        organization_name="Wrong Organization"
    )

    # Пытаемся аутентифицироваться с неправильным паролем
    login_data = UserLogin(email="wrong@example.com", password="wrongpassword")

    with pytest.raises(HTTPException) as exc_info:
        await auth_service.authenticate_user(login_data)

    assert exc_info.value.status_code == 401
    assert "Incorrect email or password" in exc_info.value.detail