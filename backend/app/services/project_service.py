from sqlalchemy.orm import Session

from app.exceptions import AppError
from app.models import Project, User
from app.repositories.project_repo import ProjectRepo
from app.schemas.project import ProjectCreate, ProjectUpdate


class ProjectService:
    def __init__(self, db: Session):
        self.db = db
        self.projects = ProjectRepo(db)

    def create(self, payload: ProjectCreate, current_user: User) -> Project:
        project = Project(
            name=payload.name,
            description=payload.description,
            created_by=current_user.id,
        )
        with self.db.begin_nested():
            self.projects.add(project)
        return project

    def list(self, page: int, size: int, q: str | None) -> tuple[list[Project], int]:
        return self.projects.list(offset=(page - 1) * size, limit=size, q=q)

    def update(self, project_id: int, payload: ProjectUpdate) -> Project:
        project = self.projects.get(project_id)
        if not project:
            raise AppError(404, "not_found", "Project not found.")
        if payload.name is not None:
            project.name = payload.name
        if payload.description is not None:
            project.description = payload.description
        self.db.flush()
        self.db.refresh(project)
        return project

    def delete(self, project_id: int) -> None:
        project = self.projects.get(project_id)
        if not project:
            raise AppError(404, "not_found", "Project not found.")
        self.projects.delete(project)
