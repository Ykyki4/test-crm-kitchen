import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_contacts_crud_flow(client: AsyncClient):
    # Сначала регистрируем пользователя и получаем токен
    register_response = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "contact_test@example.com",
            "password": "password123",
            "name": "Contact Test",
            "organization_name": "Contact Org"
        }
    )

    assert register_response.status_code == 200
    token_data = register_response.json()
    access_token = token_data["access_token"]

    headers = {
        "Authorization": f"Bearer {access_token}",
        "X-Organization-Id": "1"  # ID организации из регистрации
    }

    # Создаём контакт
    create_response = await client.post(
        "/api/v1/contacts/",
        json={
            "name": "John Doe",
            "email": "john@example.com",
            "phone": "+1234567890"
        },
        headers=headers
    )

    assert create_response.status_code == 200
    contact_data = create_response.json()
    assert contact_data["name"] == "John Doe"
    assert contact_data["email"] == "john@example.com"

    contact_id = contact_data["id"]

    # Получаем список контактов
    list_response = await client.get("/api/v1/contacts/", headers=headers)
    assert list_response.status_code == 200
    contacts_list = list_response.json()
    assert contacts_list["total"] >= 1

    # Получаем конкретный контакт
    get_response = await client.get(f"/api/v1/contacts/{contact_id}", headers=headers)
    assert get_response.status_code == 200
    retrieved_contact = get_response.json()
    assert retrieved_contact["id"] == contact_id
    assert retrieved_contact["name"] == "John Doe"

    # Обновляем контакт
    update_response = await client.put(
        f"/api/v1/contacts/{contact_id}",
        json={
            "name": "John Updated",
            "email": "john.updated@example.com"
        },
        headers=headers
    )

    assert update_response.status_code == 200
    updated_contact = update_response.json()
    assert updated_contact["name"] == "John Updated"
    assert updated_contact["email"] == "john.updated@example.com"

    # Удаляем контакт
    delete_response = await client.delete(f"/api/v1/contacts/{contact_id}", headers=headers)
    assert delete_response.status_code == 204