from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Task, TaskStatus


class TaskRepo:
    def __init__(self, db: Session):
        self.db = db

    def get(self, task_id: int) -> Task | None:
        return self.db.get(Task, task_id)

    def list(
        self,
        offset: int,
        limit: int,
        project_id: int | None,
        status: TaskStatus | None,
        assigned_to: int | None,
    ) -> tuple[list[Task], int]:
        base = select(Task)
        count_q = select(func.count(Task.id))
        if project_id is not None:
            base = base.where(Task.project_id == project_id)
            count_q = count_q.where(Task.project_id == project_id)
        if status is not None:
            base = base.where(Task.status == status)
            count_q = count_q.where(Task.status == status)
        if assigned_to is not None:
            base = base.where(Task.assigned_to == assigned_to)
            count_q = count_q.where(Task.assigned_to == assigned_to)

        total = self.db.execute(count_q).scalar_one()
        items = (
            self.db.execute(base.order_by(Task.id.desc()).offset(offset).limit(limit))
            .scalars()
            .all()
        )
        return list(items), total

    def add(self, task: Task) -> Task:
        self.db.add(task)
        self.db.flush()
        self.db.refresh(task)
        return task
