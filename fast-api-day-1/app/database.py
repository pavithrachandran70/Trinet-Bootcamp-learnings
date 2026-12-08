# from sqlalchemy.ext.asyncio import (
#     AsyncSession,
#     async_sessionmaker,
#     create_async_engine,
# )
# from sqlalchemy.orm import DeclarativeBase


# # DATABASE_URL = "sqlite+aiosqlite:///./tasks.db"
# # Now
# DATABASE_URL = "mysql+aiomysql://root:ZetaRecruit%123@localhost:3306/tasks_db"


# # Async database engine
# engine = create_async_engine(
#     DATABASE_URL,
#     echo=True,
# )


# # Creates AsyncSession objects
# AsyncSessionLocal = async_sessionmaker(
#     bind=engine,
#     class_=AsyncSession,
#     expire_on_commit=False,
# )


# # Base class for SQLAlchemy models
# class Base(DeclarativeBase):
#     pass


# # Dependency-This gives each request a database session.
# async def get_db():
#     async with AsyncSessionLocal() as session:
#         yield session



# # Request
# #    ↓
# # get_db()
# #    ↓
# # Create DB session
# #    ↓
# # Endpoint uses session
# #    ↓
# # Request finishes
# #    ↓
# # Session closes

# # This is your yield-based dependency lifecycle.




import os
from urllib.parse import quote_plus

from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "tasks_db")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")

DATABASE_URL = (
    f"mysql+aiomysql://{DB_USER}:{quote_plus(DB_PASSWORD)}"
    f"@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)
print("HOST:", DB_HOST)
print("PORT:", DB_PORT)
print("DATABASE:", DB_NAME)
print("USER:", DB_USER)
print("PASSWORD EXISTS:", DB_PASSWORD is not None)
print("PASSWORD LENGTH:", len(DB_PASSWORD) if DB_PASSWORD else 0)


engine = create_async_engine(
    DATABASE_URL,
    echo=True,
)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

class Base(DeclarativeBase):
    pass


async def get_db():
    async with AsyncSessionLocal() as session:
        yield session