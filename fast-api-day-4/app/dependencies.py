# from fastapi import Depends, HTTPException, status
# from fastapi.security import OAuth2PasswordBearer
# from jose import JWTError
# from sqlalchemy import select
# from sqlalchemy.ext.asyncio import AsyncSession

# from app.auth import decode_access_token
# from app.database import get_db
# from app.models import User


# oauth2_scheme = OAuth2PasswordBearer(
#     tokenUrl="/login"
# )


# async def get_current_user(
#     token: str = Depends(oauth2_scheme),
#     db: AsyncSession = Depends(get_db),
# ):

#     credentials_exception = HTTPException(
#         status_code=status.HTTP_401_UNAUTHORIZED,
#         detail="Invalid authentication credentials",
#         headers={
#             "WWW-Authenticate": "Bearer"
#         },
#     )

#     try:
#         payload = decode_access_token(token)

#         username = payload.get("sub")

#         if username is None:
#             raise credentials_exception

#     except JWTError:
#         raise credentials_exception

#     result = await db.execute(
#         select(User).where(
#             User.username == username
#         )
#     )

#     user = result.scalar_one_or_none()

#     if user is None:
#         raise credentials_exception

#     return user







from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import decode_access_token
from app.database import get_db
from app.models import User


oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/login"
)


async def get_current_user_from_token(
    token: str,
    db: AsyncSession,
):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid authentication credentials",
        headers={
            "WWW-Authenticate": "Bearer"
        },
    )

    try:
        payload = decode_access_token(token)

        username = payload.get("sub")

        if username is None:
            raise credentials_exception

    except JWTError:
        raise credentials_exception

    result = await db.execute(
        select(User).where(
            User.username == username
        )
    )

    user = result.scalar_one_or_none()

    if user is None:
        raise credentials_exception

    return user


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
):
    return await get_current_user_from_token(
        token,
        db,
    )