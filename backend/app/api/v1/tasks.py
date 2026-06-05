from math import ceil

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db, require_admin
from app.models import TaskStatus, User
from app.schemas.common import Page
from app.schemas.task import TaskAssign, TaskCreate, TaskOut, TaskStatusUpdate
from app.services.task_service import TaskService

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", response_model=TaskOut, status_code=status.HTTP_201_CREATED)
def create_task(
    payload: TaskCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> TaskOut:
    task = TaskService(db).create(payload)
    return TaskOut.model_validate(task)


@router.get("", response_model=Page[TaskOut])
def list_tasks(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    project_id: int | None = Query(None),
    status_: TaskStatus | None = Query(None, alias="status"),
    assigned_to: int | None = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Page[TaskOut]:
    items, total = TaskService(db).list(
        page, size, project_id, status_, assigned_to, current_user
    )
    return Page[TaskOut](
        items=[TaskOut.model_validate(t) for t in items],
        total=total,
        page=page,
        size=size,
        pages=max(1, ceil(total / size)) if total else 0,
    )


@router.patch("/{task_id}/assign", response_model=TaskOut)
def assign_task(
    task_id: int,
    payload: TaskAssign,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> TaskOut:
    task = TaskService(db).assign(task_id, payload.assigned_to)
    return TaskOut.model_validate(task)


@router.patch("/{task_id}/status", response_model=TaskOut)
def update_task_status(
    task_id: int,
    payload: TaskStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> TaskOut:
    task = TaskService(db).update_status(task_id, payload.status, current_user)
    return TaskOut.model_validate(task)
