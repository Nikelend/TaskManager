from sqlalchemy.orm import Session
from app.models.task import Task
from app.schemas.task import TaskCreate, TaskUpdate, TaskPatch

def get_user_tasks(db: Session, user_id: int):
  return  db.query(Task).filter(Task.user_id == user_id).all()

def create_task(db: Session, task: TaskCreate, user_id: int):
  new_task = Task(title = task.title, description = task.description, priority = task.priority, user_id = user_id, status = "pending")
  db.add(new_task)
  db.commit()
  db.refresh(new_task)
  return new_task

def get_user_task(db: Session, task_id: int, user_id: int):
  return db.query(Task).filter(Task.id == task_id, Task.user_id == user_id).first()

def update_task(db: Session, db_task: Task, task: TaskUpdate):
  db_task.title = task.title
  db_task.description = task.description
  db_task.priority = task.priority
  db.commit()
  db.refresh(db_task)
  return db_task

def delete_task(db: Session, db_task: Task):
  db.delete(db_task)
  db.commit()

def patch_task(db: Session, db_task: Task, task: TaskPatch):
  update_data = task.model_dump(exclude_unset=True)
  for key, value in update_data.items():
      setattr(db_task, key, value)

  db.commit()
  db.refresh(db_task)
  return db_task