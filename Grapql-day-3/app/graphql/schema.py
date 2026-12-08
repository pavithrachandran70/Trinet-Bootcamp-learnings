# import strawberry
# from sqlalchemy import select

# from app.database import AsyncSessionLocal
# from app.models import Task, User
# from app.graphql.loaders import user_loader


# # ============================================================
# # GraphQL Types
# # ============================================================

# @strawberry.type
# class UserType:
#     id: int
#     name: str
#     email: str


# @strawberry.type
# class TaskType:
#     id: int
#     title: str
#     description: str | None
#     owner_id: int

#     @strawberry.field
#     async def owner(self) -> UserType | None:
#         """
#         Get the owner of this task.

#         For now, this directly queries the database.
#         Later we will replace this with DataLoader
#         to solve the N+1 problem.
#         """

#         async with AsyncSessionLocal() as db:

#             result = await db.execute(
#                 select(User).where(
#                     User.id == self.owner_id
#                 )
#             )

#             user = result.scalar_one_or_none()

#             if not user:
#                 return None

#             return UserType(
#                 id=user.id,
#                 name=user.name,
#                 email=user.email,
#             )


# # ============================================================
# # GraphQL Input Types
# # ============================================================

# @strawberry.input
# class TaskInput:
#     title: str
#     description: str | None = None
#     owner_id: int


# # ============================================================
# # Query
# # ============================================================

# @strawberry.type
# class Query:

#     # --------------------------------------------------------
#     # Get all tasks
#     # --------------------------------------------------------

#     @strawberry.field
#     async def tasks(self) -> list[TaskType]:

#         async with AsyncSessionLocal() as db:

#             result = await db.execute(
#                 select(Task)
#             )

#             tasks = result.scalars().all()

#             return [
#                 TaskType(
#                     id=task.id,
#                     title=task.title,
#                     description=task.description,
#                     owner_id=task.owner_id,
#                 )
#                 for task in tasks
#             ]

#     # --------------------------------------------------------
#     # Get task by ID
#     # --------------------------------------------------------

#     @strawberry.field
#     async def task(
#         self,
#         id: int,
#     ) -> TaskType | None:

#         async with AsyncSessionLocal() as db:

#             result = await db.execute(
#                 select(Task).where(
#                     Task.id == id
#                 )
#             )

#             task = result.scalar_one_or_none()

#             if not task:
#                 return None

#             return TaskType(
#                 id=task.id,
#                 title=task.title,
#                 description=task.description,
#                 owner_id=task.owner_id,
#             )


# # ============================================================
# # Mutation
# # ============================================================

# @strawberry.type
# class Mutation:

#     # --------------------------------------------------------
#     # Create task
#     # --------------------------------------------------------

#     @strawberry.mutation
#     async def create_task(
#         self,
#         input: TaskInput,
#     ) -> TaskType:

#         async with AsyncSessionLocal() as db:

#             # Create SQLAlchemy model
#             task = Task(
#                 title=input.title,
#                 description=input.description,
#                 owner_id=input.owner_id,
#             )

#             # Add to session
#             db.add(task)

#             # Save to database
#             await db.commit()

#             # Get generated ID
#             await db.refresh(task)

#             # Return GraphQL type
#             return TaskType(
#                 id=task.id,
#                 title=task.title,
#                 description=task.description,
#                 owner_id=task.owner_id,
#             )

#     # --------------------------------------------------------
#     # Update task
#     # --------------------------------------------------------

#     @strawberry.mutation
#     async def update_task(
#         self,
#         id: int,
#         input: TaskInput,
#     ) -> TaskType | None:

#         async with AsyncSessionLocal() as db:

#             # Find task
#             result = await db.execute(
#                 select(Task).where(
#                     Task.id == id
#                 )
#             )

#             task = result.scalar_one_or_none()

#             # Task doesn't exist
#             if not task:
#                 return None

#             # Update fields
#             task.title = input.title
#             task.description = input.description
#             task.owner_id = input.owner_id

#             # Save changes
#             await db.commit()

#             # Refresh object
#             await db.refresh(task)

#             # Return updated task
#             return TaskType(
#                 id=task.id,
#                 title=task.title,
#                 description=task.description,
#                 owner_id=task.owner_id,
#             )

#     # --------------------------------------------------------
#     # Delete task
#     # --------------------------------------------------------

#     @strawberry.mutation
#     async def delete_task(
#         self,
#         id: int,
#     ) -> bool:

#         async with AsyncSessionLocal() as db:

#             # Find task
#             result = await db.execute(
#                 select(Task).where(
#                     Task.id == id
#                 )
#             )

#             task = result.scalar_one_or_none()

#             # Task doesn't exist
#             if not task:
#                 return False

#             # Delete task
#             await db.delete(task)

#             # Save changes
#             await db.commit()

#             return True


# # ============================================================
# # Strawberry Schema
# # ============================================================

# schema = strawberry.Schema(
#     query=Query,
#     mutation=Mutation,
# )











# after loader
import strawberry

from sqlalchemy import select

from app.database import AsyncSessionLocal
from app.models import Task
from app.graphql.loaders import user_loader


# ============================================================
# GraphQL Types
# ============================================================

@strawberry.type
class UserType:
    id: int
    name: str
    email: str


@strawberry.type
class TaskType:
    id: int
    title: str
    description: str | None
    owner_id: int

    # --------------------------------------------------------
    # Get task owner using DataLoader
    # --------------------------------------------------------

    @strawberry.field
    async def owner(self) -> UserType | None:

        # DataLoader batches multiple owner_id requests
        user = await user_loader.load(self.owner_id)

        if not user:
            return None

        return UserType(
            id=user.id,
            name=user.name,
            email=user.email,
        )


# ============================================================
# GraphQL Input Types
# ============================================================

@strawberry.input
class TaskInput:
    title: str
    description: str | None = None
    owner_id: int


# ============================================================
# Query
# ============================================================

@strawberry.type
class Query:

    # --------------------------------------------------------
    # Get all tasks
    # --------------------------------------------------------

    @strawberry.field
    async def tasks(self) -> list[TaskType]:

        async with AsyncSessionLocal() as db:

            result = await db.execute(
                select(Task)
            )

            tasks = result.scalars().all()

            return [
                TaskType(
                    id=task.id,
                    title=task.title,
                    description=task.description,
                    owner_id=task.owner_id,
                )
                for task in tasks
            ]

    # --------------------------------------------------------
    # Get task by ID
    # --------------------------------------------------------

    @strawberry.field
    async def task(
        self,
        id: int,
    ) -> TaskType | None:

        async with AsyncSessionLocal() as db:

            result = await db.execute(
                select(Task).where(
                    Task.id == id
                )
            )

            task = result.scalar_one_or_none()

            if not task:
                return None

            return TaskType(
                id=task.id,
                title=task.title,
                description=task.description,
                owner_id=task.owner_id,
            )


# ============================================================
# Mutation
# ============================================================

@strawberry.type
class Mutation:

    # --------------------------------------------------------
    # Create task
    # --------------------------------------------------------

    @strawberry.mutation
    async def create_task(
        self,
        input: TaskInput,
    ) -> TaskType:

        async with AsyncSessionLocal() as db:

            task = Task(
                title=input.title,
                description=input.description,
                owner_id=input.owner_id,
            )

            db.add(task)

            await db.commit()

            await db.refresh(task)

            return TaskType(
                id=task.id,
                title=task.title,
                description=task.description,
                owner_id=task.owner_id,
            )

    # --------------------------------------------------------
    # Update task
    # --------------------------------------------------------

    @strawberry.mutation
    async def update_task(
        self,
        id: int,
        input: TaskInput,
    ) -> TaskType | None:

        async with AsyncSessionLocal() as db:

            result = await db.execute(
                select(Task).where(
                    Task.id == id
                )
            )

            task = result.scalar_one_or_none()

            if not task:
                return None

            task.title = input.title
            task.description = input.description
            task.owner_id = input.owner_id

            await db.commit()

            await db.refresh(task)

            return TaskType(
                id=task.id,
                title=task.title,
                description=task.description,
                owner_id=task.owner_id,
            )

    # --------------------------------------------------------
    # Delete task
    # --------------------------------------------------------

    @strawberry.mutation
    async def delete_task(
        self,
        id: int,
    ) -> bool:

        async with AsyncSessionLocal() as db:

            result = await db.execute(
                select(Task).where(
                    Task.id == id
                )
            )

            task = result.scalar_one_or_none()

            if not task:
                return False

            await db.delete(task)

            await db.commit()

            return True


# ============================================================
# Strawberry Schema
# ============================================================

schema = strawberry.Schema(
    query=Query,
    mutation=Mutation,
)

