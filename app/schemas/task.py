from pydantic import BaseModel, ConfigDict, field_validator
from app.enums import Priority, TaskStatus


class TaskCreate(BaseModel):
  title: str
  description: str
  priority: Priority



class TaskResponse(BaseModel):
  model_config = ConfigDict(from_attributes=True)

  id: int
  title: str
  description: str
  status: TaskStatus
  priority: Priority
  user_id: int

class TaskUpdate(BaseModel):
  title: str
  description: str
  priority: Priority

 

class TaskPatch(BaseModel):
  title: str | None = None
  description: str | None = None
  priority: Priority | None = None

  @field_validator("title", "description")
  @classmethod
  def validate_fields(cls, value):
    if value is None:
      raise ValueError("Field cannot be null")
    if not value.strip():
      raise ValueError("Field cannot be empty")
    return value
  @field_validator("priority", mode="before")
  @classmethod
  def validate_priority(cls, value):
    if value is None:
      raise ValueError("Priority cannot be null")
    return value

