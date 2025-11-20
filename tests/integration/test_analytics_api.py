import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_analytics_endpoints(client: AsyncClient):
    # Сначала регистрируем пользователя и получаем токен
    register_response = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "analytics_test@example.com",
            "password": "password123",
            "name": "Analytics Test",
            "organization_name": "Analytics Org"
        }
    )

    assert register_response.status_code == 200
    token_data = register_response.json()
    access_token = token_data["access_token"]

    headers = {
        "Authorization": f"Bearer {access_token}",
        "X-Organization-Id": "1"  # ID организации из регистрации
    }

    # Создаём несколько контактов
    contacts_data = [
        {"name": "Contact 1", "email": "contact1@example.com"},
        {"name": "Contact 2", "email": "contact2@example.com"},
        {"name": "Contact 3", "email": "contact3@example.com"},
        {"name": "Contact 4", "email": "contact3@example.com"}
    ]

    contact_ids = []
    for contact_data in contacts_data:
        contact_response = await client.post(
            "/api/v1/contacts/",
            json=contact_data,
            headers=headers
        )
        assert contact_response.status_code == 200
        contact_ids.append(contact_response.json()["id"])

    # Создаём несколько сделок с разными статусами
    deals_data = [
        {"contact_id": contact_ids[0], "title": "Deal 1", "amount": 1000.0, "status": "won", "stage": "closed"},
        {"contact_id": contact_ids[1], "title": "Deal 2", "amount": 2000.0, "status": "in_progress", "stage": "negotiation"},
        {"contact_id": contact_ids[2], "title": "Deal 3", "amount": 3000.0, "status": "new", "stage": "qualification"},
        {"contact_id": contact_ids[3], "title": "Deal 4", "amount": 4000.0, "status": "in_progress", "stage": "proposal"},
    ]

    for deal_data in deals_data:
        deal_response = await client.post(
            "/api/v1/deals/",
            json=deal_data,
            headers=headers
        )
        assert deal_response.status_code == 200

    # Проверяем аналитику по сделкам
    summary_response = await client.get("/api/v1/analytics/deals/summary", headers=headers)
    assert summary_response.status_code == 200
    summary_data = summary_response.json()

    # Проверяем, что есть данные по разным статусам
    assert "counts_by_status" in summary_data
    assert "new" in summary_data["counts_by_status"]
    assert "in_progress" in summary_data["counts_by_status"]
    assert "won" in summary_data["counts_by_status"]

    # Проверяем воронку продаж
    funnel_response = await client.get("/api/v1/analytics/deals/funnel", headers=headers)
    assert funnel_response.status_code == 200
    funnel_data = funnel_response.json()

    # Проверяем, что есть данные по стадиям
    assert "qualification" in funnel_data
    assert "proposal" in funnel_data
    assert "negotiation" in funnel_data
    assert "closed" in funnel_data