import pytest


@pytest.mark.asyncio
async def test_register(client):

    response = await client.post(
        "/register",
        json={
            "username": "testuser",
            "password": "password123",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["username"] == "testuser"
    assert "id" in data


@pytest.mark.asyncio
async def test_login(client):

    await client.post(
        "/register",
        json={
            "username": "testuser",
            "password": "password123",
        },
    )

    response = await client.post(
        "/login",
        data={
            "username": "testuser",
            "password": "password123",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert "access_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_me(client):

    await client.post(
        "/register",
        json={
            "username": "testuser",
            "password": "password123",
        },
    )

    login_response = await client.post(
        "/login",
        data={
            "username": "testuser",
            "password": "password123",
        },
    )

    token = login_response.json()[
        "access_token"
    ]

    response = await client.get(
        "/me",
        headers={
            "Authorization": f"Bearer {token}"
        },
    )

    assert response.status_code == 200
    assert response.json()["username"] == "testuser"