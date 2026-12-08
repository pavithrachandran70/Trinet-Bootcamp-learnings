# from contextlib import asynccontextmanager
# from fastapi import FastAPI
# from app.database import Base, engine
# from app.routers import auth, products


# @asynccontextmanager
# async def lifespan(app: FastAPI):

#     async with engine.begin() as conn:
#         await conn.run_sync(
#             Base.metadata.create_all
#         )

#     yield


# app = FastAPI(
#     title="Day 2 FastAPI",
#     lifespan=lifespan,
# )


# app.include_router(auth.router)
# app.include_router(products.router)








from contextlib import asynccontextmanager

from fastapi import FastAPI
from strawberry.fastapi import GraphQLRouter

from app.database import Base, engine
from app.routers import auth, products
from app.graphql.schema import schema
from app.graphql.context import get_context


@asynccontextmanager
async def lifespan(app: FastAPI):

    async with engine.begin() as conn:
        await conn.run_sync(
            Base.metadata.create_all
        )

    yield


app = FastAPI(
    title="Day 2 + GraphQL FastAPI",
    lifespan=lifespan,
)


app.include_router(auth.router)
app.include_router(products.router)


graphql_app = GraphQLRouter(
    schema,
    context_getter=get_context,
)


app.include_router(
    graphql_app,
    prefix="/graphql",
)