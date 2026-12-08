import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import (
    create_async_engine,
    async_sessionmaker,
)
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db


TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


test_engine = create_async_engine(
    TEST_DATABASE_URL,
    connect_args={
        "check_same_thread": False,
    },
    poolclass=StaticPool,
)


TestSessionLocal = async_sessionmaker(
    test_engine,
    expire_on_commit=False,
)


async def override_get_db():

    async with TestSessionLocal() as session:
        yield session


@pytest.fixture
async def client():

    app.dependency_overrides[
        get_db
    ] = override_get_db

    async with test_engine.begin() as conn:
        await conn.run_sync(
            Base.metadata.create_all
        )

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as client:

        yield client

    async with test_engine.begin() as conn:
        await conn.run_sync(
            Base.metadata.drop_all
        )

    app.dependency_overrides.clear()