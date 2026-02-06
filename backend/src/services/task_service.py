from typing import List, Optional
from sqlmodel import Session, select
from ..models.task import Task

class TaskService:
    def __init__(self, session: Session):
        self.session = session

    def create_task(self, user_id: int, title: str, description: Optional[str] = None) -> Task:
        task = Task(user_id=user_id, title=title, description=description)
        self.session.add(task)
        self.session.commit()
        self.session.refresh(task)
        return task

    def get_tasks_by_user(self, user_id: int, status: str = "all") -> List[Task]:
        statement = select(Task).where(Task.user_id == user_id)
        if status == "pending":
            statement = statement.where(Task.completed == False)
        elif status == "completed":
            statement = statement.where(Task.completed == True)
        statement = statement.order_by(Task.created_at.desc())
        return self.session.exec(statement).all()

    def get_task_by_id(self, task_id: int, user_id: int) -> Optional[Task]:
        statement = select(Task).where(Task.id == task_id, Task.user_id == user_id)
        return self.session.exec(statement).first()

    def update_task(self, user_id: int, task_id: int, title: Optional[str] = None, description: Optional[str] = None) -> Optional[Task]:
        task = self.get_task_by_id(task_id, user_id)
        if task:
            if title is not None:
                task.title = title
            if description is not None:
                task.description = description
            self.session.add(task)
            self.session.commit()
            self.session.refresh(task)
            return task
        return None

    def update_task_status(self, user_id: int, task_id: int, completed: bool) -> Optional[Task]:
        task = self.get_task_by_id(task_id, user_id)
        if task:
            task.completed = completed
            self.session.add(task)
            self.session.commit()
            self.session.refresh(task)
            return task
        return None

    def delete_task(self, user_id: int, task_id: int) -> bool:
        task = self.get_task_by_id(task_id, user_id)
        if task:
            self.session.delete(task)
            self.session.commit()
            return True
        return False