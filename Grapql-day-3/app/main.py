# from contextlib import asynccontextmanager

# from fastapi import FastAPI

# from app.database import Base, engine
# from app.models import User, Task


# @asynccontextmanager
# async def lifespan(app: FastAPI):

#     async with engine.begin() as conn:
#         await conn.run_sync(
#             Base.metadata.create_all
#         )

#     yield


# app = FastAPI(
#     lifespan=lifespan
# )


# FastAPI starts
#      ↓
# lifespan()
#      ↓
# create_all()
#      ↓
# users table
# tasks table





from contextlib import asynccontextmanager

from fastapi import FastAPI
from strawberry.fastapi import GraphQLRouter

from app.database import Base, engine
from app.graphql.schema import schema


@asynccontextmanager
async def lifespan(app: FastAPI):

    async with engine.begin() as conn:
        await conn.run_sync(
            Base.metadata.create_all
        )

    yield


app = FastAPI(
    lifespan=lifespan
)


graphql_app = GraphQLRouter(schema)

app.include_router(
    graphql_app,
    prefix="/graphql",
)