import pytest


async def get_token(client):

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

    return response.json()["access_token"]


@pytest.mark.asyncio
async def test_create_product(client):

    token = await get_token(client)

    response = await client.post(
        "/products",
        json={
            "name": "Laptop",
            "price": 50000,
            "category": "electronics",
            "stock": 10,
        },
        headers={
            "Authorization": f"Bearer {token}"
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["name"] == "Laptop"
    assert data["price"] == 50000
    assert data["category"] == "electronics"


@pytest.mark.asyncio
async def test_get_products(client):

    token = await get_token(client)

    await client.post(
        "/products",
        json={
            "name": "Laptop",
            "price": 50000,
            "category": "electronics",
            "stock": 10,
        },
        headers={
            "Authorization": f"Bearer {token}"
        },
    )

    response = await client.get(
        "/products",
        headers={
            "Authorization": f"Bearer {token}"
        },
    )

    assert response.status_code == 200

    products = response.json()

    assert len(products) == 1
    assert products[0]["name"] == "Laptop"


@pytest.mark.asyncio
async def test_get_product_not_found(client):

    token = await get_token(client)

    response = await client.get(
        "/products/999",
        headers={
            "Authorization": f"Bearer {token}"
        },
    )

    assert response.status_code == 404

    assert response.json()["detail"] == "Product not found"


@pytest.mark.asyncio
async def test_products_requires_authentication(client):

    response = await client.get(
        "/products"
    )

    assert response.status_code == 401