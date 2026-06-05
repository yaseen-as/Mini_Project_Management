from sqlalchemy.orm import Session

from app.exceptions import AppError
from app.models import Project, User, UserRole
from app.repositories.project_repo import ProjectRepo
from app.repositories.user_repo import UserRepo
from app.schemas.project import ProjectCreate, ProjectUpdate


class ProjectService:
    def __init__(self, db: Session):
        self.db = db
        self.projects = ProjectRepo(db)
        self.users = UserRepo(db)

    def create(self, payload: ProjectCreate, current_user: User) -> Project:
        members = self._resolve_members(payload.member_ids)
        project = Project(
            name=payload.name,
            description=payload.description,
            created_by=current_user.id,
            members=members,
        )
        with self.db.begin_nested():
            self.projects.add(project)
        return project

    def _resolve_members(self, member_ids: list[int]) -> list[User]:
        unique_ids = list(dict.fromkeys(member_ids))
        if not unique_ids:
            return []
        users = self.users.get_many(unique_ids)
        missing = set(unique_ids) - {u.id for u in users}
        if missing:
            raise AppError(
                404,
                "member_not_found",
                f"User(s) not found: {sorted(missing)}.",
            )
        return users

    def list(
        self, page: int, size: int, q: str | None, current_user: User
    ) -> tuple[list[Project], int]:
        # Admins see every project; developers see only their member projects.
        member_user_id = None if current_user.role == UserRole.admin else current_user.id
        return self.projects.list(
            offset=(page - 1) * size,
            limit=size,
            q=q,
            member_user_id=member_user_id,
        )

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
