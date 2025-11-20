from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth.user_jwt import get_current_user_with_org
from src.core.database import get_db
from src.repositories.deal import DealRepository
from src.repositories.task import TaskRepository
from src.schemas.auth import TokenData
from src.schemas.task import TaskCreate, TaskListResponse, TaskResponse, TaskUpdate
from src.services.deal import DealService

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.get("/", response_model=TaskListResponse)
async def get_tasks(
        deal_id: Optional[int] = Query(None),
        only_open: bool = Query(False),
        due_before: Optional[date] = Query(None),
        due_after: Optional[date] = Query(None),
        skip: int = Query(0, ge=0),
        limit: int = Query(100, ge=1, le=1000),
        current_user: TokenData = Depends(get_current_user_with_org()),
        db: AsyncSession = Depends(get_db)
):
    task_repo = TaskRepository(db)
    tasks = await task_repo.get_by_organization(
        organization_id=current_user.organization_id,
        deal_id=deal_id,
        only_open=only_open
    )

    # Применяем фильтры по дате
    if due_before:
        tasks = [t for t in tasks if t.due_date and t.due_date <= due_before]
    if due_after:
        tasks = [t for t in tasks if t.due_date and t.due_date >= due_after]

    # Применяем пагинацию
    paginated_tasks = tasks[skip:skip + limit]
    total = len(tasks)

    return TaskListResponse(
        tasks=paginated_tasks,
        total=total,
        page=skip // limit + 1,
        page_size=limit
    )


@router.post("/", response_model=TaskResponse)
async def create_task(
        task_data: TaskCreate,
        current_user: TokenData = Depends(get_current_user_with_org()),
        db: AsyncSession = Depends(get_db)
):
    task_repo = TaskRepository(db)
    deal_repo = DealRepository(db)
    activity_repo = ActivityRepository(db)
    deal_service = DealService(deal_repo, ContactRepository(db), activity_repo)

    # Проверяем, что сделка принадлежит организации
    deal = await deal_service.get_deal(
        deal_id=task_data.deal_id,
        organization_id=current_user.organization_id
    )

    # Проверяем права (member может создавать задачи только для своих сделок)
    org_repo = OrganizationRepository(db)
    org_service = OrganizationService(org_repo)
    org_member = await org_service.check_user_permission(
        user_id=current_user.user_id,
        organization_id=current_user.organization_id
    )

    if org_member.role == "member" and deal.owner_id != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Member can only create tasks for their own deals"
        )

    task = Task(
        deal_id=task_data.deal_id,
        title=task_data.title,
        description=task_data.description,
        due_date=task_data.due_date,
        is_done=task_data.is_done
    )

    return await task_repo.create(task)


@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(
        task_id: int,
        current_user: TokenData = Depends(get_current_user_with_org()),
        db: AsyncSession = Depends(get_db)
):
    task_repo = TaskRepository(db)
    task = await task_repo.get(Task, task_id)

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    # Проверяем, что задача принадлежит сделке в нужной организации
    if task.deal.organization_id != current_user.organization_id:
        raise HTTPException(status_code=404, detail="Task not found in this organization")

    return task


@router.put("/{task_id}", response_model=TaskResponse)
async def update_task(
        task_id: int,
        task_data: TaskUpdate,
        current_user: TokenData = Depends(get_current_user_with_org()),
        db: AsyncSession = Depends(get_db)
):
    task_repo = TaskRepository(db)
    task = await task_repo.get(Task, task_id)

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    # Проверяем, что задача принадлежит сделке в нужной организации
    if task.deal.organization_id != current_user.organization_id:
        raise HTTPException(status_code=404, detail="Task not found in this organization")

    # Проверяем дату
    if task_data.due_date and task_data.due_date < date.today():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Due date cannot be in the past"
        )

    update_data = task_data.dict(exclude_unset=True)
    return await task_repo.update(Task, task_id, **update_data)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
        task_id: int,
        current_user: TokenData = Depends(get_current_user_with_org()),
        db: AsyncSession = Depends(get_db)
):
    task_repo = TaskRepository(db)
    task = await task_repo.get(Task, task_id)

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    # Проверяем, что задача принадлежит сделке в нужной организации
    if task.deal.organization_id != current_user.organization_id:
        raise HTTPException(status_code=404, detail="Task not found in this organization")

    await task_repo.delete(Task, task_id)
