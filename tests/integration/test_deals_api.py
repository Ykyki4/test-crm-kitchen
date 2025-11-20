import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_deals_crud_flow(client: AsyncClient):
    # Сначала регистрируем пользователя и получаем токен
    register_response = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "deal_test@example.com",
            "password": "password123",
            "name": "Deal Test",
            "organization_name": "Deal Org"
        }
    )

    assert register_response.status_code == 200
    token_data = register_response.json()
    access_token = token_data["access_token"]

    headers = {
        "Authorization": f"Bearer {access_token}",
        "X-Organization-Id": "1"  # ID организации из регистрации
    }

    # Сначала создаём контакт для сделки
    contact_response = await client.post(
        "/api/v1/contacts/",
        json={
            "name": "Deal Contact",
            "email": "deal@example.com"
        },
        headers=headers
    )

    assert contact_response.status_code == 200
    contact_data = contact_response.json()
    contact_id = contact_data["id"]

    # Создаём сделку
    create_response = await client.post(
        "/api/v1/deals/",
        json={
            "contact_id": contact_id,
            "title": "Website Redesign",
            "amount": 5000.0,
            "currency": "USD"
        },
        headers=headers
    )

    assert create_response.status_code == 200
    deal_data = create_response.json()
    assert deal_data["title"] == "Website Redesign"
    assert float(deal_data["amount"]) == 5000.0
    assert deal_data["contact_id"] == contact_id

    deal_id = deal_data["id"]

    # Получаем список сделок
    list_response = await client.get("/api/v1/deals/", headers=headers)
    assert list_response.status_code == 200
    deals_list = list_response.json()
    assert deals_list["total"] >= 1

    # Получаем конкретную сделку
    get_response = await client.get(f"/api/v1/deals/{deal_id}", headers=headers)
    assert get_response.status_code == 200
    retrieved_deal = get_response.json()
    assert retrieved_deal["id"] == deal_id
    assert retrieved_deal["title"] == "Website Redesign"

    # Обновляем сделку
    update_response = await client.patch(
        f"/api/v1/deals/{deal_id}",
        json={
            "status": "in_progress",
            "stage": "proposal"
        },
        headers=headers
    )

    assert update_response.status_code == 200
    updated_deal = update_response.json()
    assert updated_deal["status"] == "in_progress"
    assert updated_deal["stage"] == "proposal"

    # Проверяем, что нельзя установить статус 'won' с нулевой суммой
    # Сначала обнуляем сумму
    zero_amount_response = await client.patch(
        f"/api/v1/deals/{deal_id}",
        json={"amount": 0.0},
        headers=headers
    )
    assert zero_amount_response.status_code == 200

    # Пытаемся установить статус 'won' с нулевой суммой
    won_response = await client.patch(
        f"/api/v1/deals/{deal_id}",
        json={"status": "won"},
        headers=headers
    )

    assert won_response.status_code == 400
    assert "amount <= 0" in won_response.json()["detail"]