from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..exceptions import ResourceNotFound
from ..models import Task
from ..schemas import TaskCreate, TaskResponse, TaskUpdate


router = APIRouter(
    prefix="/tasks",
    tags=["Tasks"],
)


# ---------------------------------------------------------
# CREATE
# ---------------------------------------------------------

@router.post(
    "",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_task(
    task_data: TaskCreate,
    db: AsyncSession = Depends(get_db),
):
    task = Task(
        title=task_data.title,
        description=task_data.description,
        completed=task_data.completed,
    )

    db.add(task)

    await db.commit()
    await db.refresh(task)

    return task


# ---------------------------------------------------------
# GET ALL
# ---------------------------------------------------------

@router.get(
    "",
    response_model=list[TaskResponse],
)
async def get_tasks(
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Task)
    )

    tasks = result.scalars().all()

    return tasks


# ---------------------------------------------------------
# GET BY ID
# ---------------------------------------------------------

@router.get(
    "/{task_id}",
    response_model=TaskResponse,
)
async def get_task(
    task_id: int,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Task).where(Task.id == task_id)
    )

    task = result.scalar_one_or_none()

    if task is None:
        raise ResourceNotFound("Task", task_id)

    return task


# ---------------------------------------------------------
# UPDATE
# ---------------------------------------------------------

@router.put(
    "/{task_id}",
    response_model=TaskResponse,
)
async def update_task(
    task_id: int,
    task_data: TaskUpdate,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Task).where(Task.id == task_id)
    )

    task = result.scalar_one_or_none()

    if task is None:
        raise ResourceNotFound("Task", task_id)

    task.title = task_data.title
    task.description = task_data.description
    task.completed = task_data.completed

    await db.commit()
    await db.refresh(task)

    return task


# ---------------------------------------------------------
# DELETE
# ---------------------------------------------------------

@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_task(
    task_id: int,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Task).where(Task.id == task_id)
    )

    task = result.scalar_one_or_none()

    if task is None:
        raise ResourceNotFound("Task", task_id)

    await db.delete(task)
    await db.commit()

    return None