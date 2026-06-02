from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.models import Project


class ProjectRepo:
    def __init__(self, db: Session):
        self.db = db

    def get(self, project_id: int) -> Project | None:
        return self.db.get(Project, project_id)

    def list(self, offset: int, limit: int, q: str | None) -> tuple[list[Project], int]:
        base = select(Project)
        count_q = select(func.count(Project.id))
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

    def add(self, project: Project) -> Project:
        self.db.add(project)
        self.db.flush()
        self.db.refresh(project)
        return project

    def delete(self, project: Project) -> None:
        self.db.delete(project)
