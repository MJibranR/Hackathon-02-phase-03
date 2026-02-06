# backend/src/api/tasks.py
from typing import Annotated, List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session

from ..db import get_session
from ..models.task import Task
from ..models.user import User
from ..auth.jwt import get_current_user
from ..services.task_service import TaskService # Import TaskService class
from ..schemas import TaskCreate, TaskRead, TaskUpdate, TaskCompletion

router = APIRouter()

@router.post("/{user_id}/tasks", response_model=TaskRead, status_code=status.HTTP_201_CREATED)  # added {user_id}
def create_task_for_user(
    user_id: int,  # str -> int
    task_create: TaskCreate,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[Session, Depends(get_session)]
):
    if user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to create tasks for this user."
        )
    
    task_service = TaskService(session) # Instantiate TaskService
    task = task_service.create_task(user_id=current_user.id, title=task_create.title, description=task_create.description)
    return task

@router.get("/{user_id}/tasks", response_model=List[TaskRead])  # added {user_id}
def read_tasks(
    user_id: int,  # str -> int
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[Session, Depends(get_session)]
):
    if user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view tasks for this user."
        )
    task_service = TaskService(session) # Instantiate TaskService
    tasks = task_service.get_tasks_by_user(user_id=current_user.id) # Use method on instance
    return tasks

@router.get("/{user_id}/tasks/{task_id}", response_model=TaskRead)  # added {user_id}
def read_single_task(
    user_id: int,  # str -> int
    task_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[Session, Depends(get_session)]
):
    if user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view tasks for this user."
        )
    task_service = TaskService(session) # Instantiate TaskService
    task = task_service.get_task_by_id(task_id=task_id, user_id=current_user.id) # Use method on instance
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task

@router.put("/{user_id}/tasks/{task_id}", response_model=TaskRead)  # added {user_id}
def update_existing_task(
    user_id: int,  # str -> int
    task_id: int,
    task_update: TaskUpdate,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[Session, Depends(get_session)]
):
    if user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update tasks for this user."
        )
    task_service = TaskService(session) # Instantiate TaskService
    task = task_service.update_task(user_id=current_user.id, task_id=task_id, title=task_update.title, description=task_update.description) # Use method on instance
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    
    return task

@router.delete("/{user_id}/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)  # added {user_id}
def delete_existing_task(
    user_id: int,  # str -> int
    task_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[Session, Depends(get_session)]
):
    if user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete tasks for this user."
        )
    task_service = TaskService(session) # Instantiate TaskService
    success = task_service.delete_task(user_id=current_user.id, task_id=task_id) # Use method on instance
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return

@router.patch("/{user_id}/tasks/{task_id}/complete", response_model=TaskRead)  # added {user_id}
def toggle_task_completion_status(
    user_id: int,  # str -> int
    task_id: int,
    task_completion: TaskCompletion,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[Session, Depends(get_session)]
):
    if user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to modify tasks for this user."
        )
    task_service = TaskService(session) # Instantiate TaskService
    task = task_service.update_task_status(user_id=current_user.id, task_id=task_id, completed=task_completion.completed) # Use method on instance
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    
    return task