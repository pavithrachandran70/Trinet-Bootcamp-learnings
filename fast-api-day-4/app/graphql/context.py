# from fastapi import Request
# from sqlalchemy.ext.asyncio import AsyncSession

# from app.database import AsyncSessionLocal
# from app.dependencies import get_current_user


# async def get_context(request: Request):

#     db: AsyncSession = AsyncSessionLocal()

#     current_user = await get_current_user(
#         request=request,
#         db=db,
#     )

#     return {
#         "request": request,
#         "db": db,
#         "current_user": current_user,
#     }

from fastapi import Request, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import AsyncSessionLocal
from app.dependencies import get_current_user_from_token


async def get_context(request: Request):

    db: AsyncSession = AsyncSessionLocal()

    authorization = request.headers.get("Authorization")

    # Allow GraphiQL UI to load without authentication.
    # Authentication is required when executing
    # protected GraphQL queries/mutations.
    if not authorization:
        return {
            "request": request,
            "db": db,
            "current_user": None,
        }

    try:
        scheme, token = authorization.split(" ", 1)

    except ValueError:
        await db.close()

        raise HTTPException(
            status_code=401,
            detail="Invalid authorization header",
        )

    if scheme.lower() != "bearer":
        await db.close()

        raise HTTPException(
            status_code=401,
            detail="Invalid authentication scheme",
        )

    current_user = await get_current_user_from_token(
        token,
        db,
    )

    return {
        "request": request,
        "db": db,
        "current_user": current_user,
    }