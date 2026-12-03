from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.task import TaskResponse, TaskCreate, TaskUpdate, TaskPatch
from app.services.dependencies import get_current_user
from app.models.user import User
from app.services.tasks import get_user_tasks, create_task as create_task_service, get_user_task as get_user_task_service, update_task as update_task_service, delete_task as delete_task_service, patch_task as patch_task_service

router = APIRouter()

@router.get("/tasks", response_model=list[TaskResponse])
def get_tasks(current_user: User = Depends(get_current_user),db: Session = Depends(get_db)):
  tasks = get_user_tasks(db, current_user.id)
  return tasks

@router.post("/tasks", response_model=TaskResponse)
def create_task(task: TaskCreate,current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
  new_task = create_task_service(db, task, current_user.id)
  return new_task

@router.get("/tasks/{task_id}", response_model=TaskResponse)
def get_task(task_id: int, current_user: User = Depends(get_current_user), db:Session=Depends(get_db)):
  task = get_user_task_service(db, task_id, current_user.id)
  if task is None:
    raise HTTPException(status_code=404, detail="Task not found")
  return task

@router.put("/tasks/{task_id}", response_model=TaskResponse)
def update_task(task_id: int, task: TaskUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
  db_task = get_user_task_service(db, task_id, current_user.id)
  if db_task is None:
    raise HTTPException(status_code=404, detail="Task not found")
  updated_task = update_task_service(db, db_task, task)
  return updated_task

@router.delete("/tasks/{task_id}")
def delete_task(task_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
  db_delete_task = get_user_task_service(db, task_id, current_user.id)
  if db_delete_task is None:
    raise HTTPException(status_code=404, detail="Task not found")
  delete_task_service(db, db_delete_task)
  return {"message": "Task deleted successfully"}

@router.patch("/tasks/{task_id}", response_model=TaskResponse)
def patch_task(task_id: int, task: TaskPatch, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
  db_patch_task = get_user_task_service(db, task_id, current_user.id)
  if db_patch_task is None:
    raise HTTPException(status_code=404, detail="Task not found")
  patched_task = patch_task_service(db, db_patch_task, task)
  return patched_task

  