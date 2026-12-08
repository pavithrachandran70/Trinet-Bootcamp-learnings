from strawberry.dataloader import DataLoader
from sqlalchemy import select

from app.database import AsyncSessionLocal
from app.models import User


async def load_users(keys: list[int]):

    async with AsyncSessionLocal() as db:

        result = await db.execute(
            select(User).where(
                User.id.in_(keys)
            )
        )

        users = result.scalars().all()

        user_map = {
            user.id: user
            for user in users
        }

        return [
            user_map.get(key)
            for key in keys
        ]


user_loader = DataLoader(
    load_fn=load_users
)