from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from .database import Base, engine
from .exceptions import ResourceNotFound
from .routers.tasks import router as tasks_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Application startup
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield

    # Application shutdown
    await engine.dispose()


app = FastAPI(
    title="FastAPI Day 1 Task API",
    version="1.0.0",
    lifespan=lifespan,
)


# ---------------------------------------------------------
# CUSTOM EXCEPTION HANDLER
# ---------------------------------------------------------

@app.exception_handler(ResourceNotFound)
async def resource_not_found_handler(
    request: Request,
    exc: ResourceNotFound,
):
    return JSONResponse(
        status_code=404,
        content={
            "error": "RESOURCE_NOT_FOUND",
            "message": f"{exc.resource} with id {exc.resource_id} was not found",
        },
    )


# ---------------------------------------------------------
# ROUTES
# ---------------------------------------------------------

app.include_router(tasks_router)


@app.get("/")
async def root():
    return {
        "message": "FastAPI Day 1 Task API is running"
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy"
    }