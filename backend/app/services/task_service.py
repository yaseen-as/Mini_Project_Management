from sqlalchemy.orm import Session

from app.exceptions import AppError
from app.models import Task, TaskStatus, User, UserRole
from app.repositories.project_repo import ProjectRepo
from app.repositories.task_repo import TaskRepo
from app.repositories.user_repo import UserRepo
from app.schemas.task import TaskCreate


class TaskService:
    def __init__(self, db: Session):
        self.db = db
        self.tasks = TaskRepo(db)
        self.projects = ProjectRepo(db)
        self.users = UserRepo(db)

    def create(self, payload: TaskCreate) -> Task:
        if not self.projects.get(payload.project_id):
            raise AppError(404, "project_not_found", "Project does not exist.")
        if payload.assigned_to is not None and not self.users.get(payload.assigned_to):
            raise AppError(404, "assignee_not_found", "Assignee user does not exist.")
        task = Task(
            title=payload.title,
            description=payload.description,
            status=payload.status,
            project_id=payload.project_id,
            assigned_to=payload.assigned_to,
            due_date=payload.due_date,
        )
        with self.db.begin_nested():
            self.tasks.add(task)
        return task

    def assign(self, task_id: int, assigned_to: int | None) -> Task:
        task = self.tasks.get(task_id)
        if not task:
            raise AppError(404, "not_found", "Task not found.")
        if assigned_to is not None and not self.users.get(assigned_to):
            raise AppError(404, "assignee_not_found", "Assignee user does not exist.")
        task.assigned_to = assigned_to
        self.db.flush()
        self.db.refresh(task)
        return task

    def update_status(self, task_id: int, status: TaskStatus, current_user: User) -> Task:
        task = self.tasks.get(task_id)
        if not task:
            raise AppError(404, "not_found", "Task not found.")
        if current_user.role != UserRole.admin and task.assigned_to != current_user.id:
            raise AppError(
                403,
                "forbidden",
                "Only the assignee or an admin can update this task's status.",
            )
        task.status = status
        self.db.flush()
        self.db.refresh(task)
        return task

    def list(
        self,
        page: int,
        size: int,
        project_id: int | None,
        status: TaskStatus | None,
        assigned_to: int | None,
        current_user: User,
    ) -> tuple[list[Task], int]:
        # Admins see every task; developers see only tasks in their projects.
        member_user_id = None if current_user.role == UserRole.admin else current_user.id
        return self.tasks.list(
            offset=(page - 1) * size,
            limit=size,
            project_id=project_id,
            status=status,
            assigned_to=assigned_to,
            member_user_id=member_user_id,
        )
