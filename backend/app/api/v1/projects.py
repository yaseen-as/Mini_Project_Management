from math import ceil

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db, require_admin
from app.models import User
from app.schemas.common import Page
from app.schemas.project import ProjectCreate, ProjectOut, ProjectUpdate
from app.services.project_service import ProjectService

router = APIRouter(prefix="/projects", tags=["projects"])


@router.post("", response_model=ProjectOut, status_code=status.HTTP_201_CREATED)
def create_project(
    payload: ProjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
) -> ProjectOut:
    project = ProjectService(db).create(payload, current_user)
    return ProjectOut.model_validate(project)


@router.get("", response_model=Page[ProjectOut])
def list_projects(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    q: str | None = Query(None, description="Search in name/description"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Page[ProjectOut]:
    items, total = ProjectService(db).list(page, size, q, current_user)
    return Page[ProjectOut](
        items=[ProjectOut.model_validate(p) for p in items],
        total=total,
        page=page,
        size=size,
        pages=max(1, ceil(total / size)) if total else 0,
    )


@router.patch("/{project_id}", response_model=ProjectOut)
def update_project(
    project_id: int,
    payload: ProjectUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> ProjectOut:
    project = ProjectService(db).update(project_id, payload)
    return ProjectOut.model_validate(project)


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(
    project_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> None:
    ProjectService(db).delete(project_id)
