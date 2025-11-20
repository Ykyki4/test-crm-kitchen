
from fastapi import Depends, HTTPException, Request, status

from src.auth.security import security, verify_token
from src.schemas.auth import TokenData


async def get_current_user(
        request: Request,
        credentials=Depends(security)
) -> TokenData:
    token = credentials.credentials
    token_data = verify_token(token)

    if token_data is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Добавляем organization_id из middleware в токен
    if hasattr(request.state, 'organization_id') and request.state.organization_id:
        token_data.organization_id = request.state.organization_id

    return token_data


def get_current_user_with_org():
    """
    Декоратор для получения текущего пользователя с обязательной организацией
    """

    async def _get_current_user_with_org(
            request: Request,
            credentials=Depends(security)
    ) -> TokenData:
        token = credentials.credentials
        token_data = verify_token(token)

        if token_data is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )

        # Проверяем, что organization_id есть либо в токене, либо в заголовке
        organization_id = (
                getattr(request.state, 'organization_id', None)
        )

        if not organization_id and not token_data.organization_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Organization context required",
                headers={"WWW-Authenticate": "Bearer"},
            )
        else:
            organization_id = token_data.organization_id

        token_data.organization_id = organization_id
        return token_data

    return _get_current_user_with_org
