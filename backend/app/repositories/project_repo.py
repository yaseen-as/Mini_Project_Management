from __future__ import annotations

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.models import Project, project_members


class ProjectRepo:
    def __init__(self, db: Session):
        self.db = db

    def get(self, project_id: int) -> Project | None:
        return self.db.get(Project, project_id)

    def list(
        self,
        offset: int,
        limit: int,
        q: str | None,
        member_user_id: int | None = None,
    ) -> tuple[list[Project], int]:
        base = select(Project)
        count_q = select(func.count(func.distinct(Project.id)))
        # member_user_id scopes the result to projects that user belongs to.
        # Leave it None for admins, who can see every project.
        if member_user_id is not None:
            join_cond = project_members.c.project_id == Project.id
            base = base.join(project_members, join_cond).where(
                project_members.c.user_id == member_user_id
            )
            count_q = count_q.join(project_members, join_cond).where(
                project_members.c.user_id == member_user_id
            )
        if q:
            like = f"%{q}%"
            cond = or_(Project.name.ilike(like), Project.description.ilike(like))
            base = base.where(cond)
            count_q = count_q.where(cond)

        total = self.db.execute(count_q).scalar_one()
        items = (
            self.db.execute(base.order_by(Project.id.desc()).offset(offset).limit(limit))
            .scalars()
            .all()
        )
        return list(items), total

    def member_project_ids(self, user_id: int) -> list[int]:
        rows = self.db.execute(
            select(project_members.c.project_id).where(
                project_members.c.user_id == user_id
            )
        ).scalars()
        return list(rows)

    def is_member(self, project_id: int, user_id: int) -> bool:
        row = self.db.execute(
            select(project_members.c.user_id).where(
                project_members.c.project_id == project_id,
                project_members.c.user_id == user_id,
            )
        ).first()
        return row is not None

    def add(self, project: Project) -> Project:
        self.db.add(project)
        self.db.flush()
        self.db.refresh(project)
        return project

    def delete(self, project: Project) -> None:
        self.db.delete(project)
