from sqlalchemy import String, Integer, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from typing import TYPE_CHECKING
from sqlalchemy import Enum as SQLAlchemyEnum
from app.enums import Priority, TaskStatus

if TYPE_CHECKING:
  from app.models.user import User

class Task(Base):
  __tablename__ = "tasks"

  id: Mapped[int] = mapped_column(Integer, primary_key=True)
  title: Mapped[str] = mapped_column(String(100), nullable=False)
  description: Mapped[str] = mapped_column(Text, nullable=True)
  status: Mapped[TaskStatus] = mapped_column(SQLAlchemyEnum(TaskStatus, values_callable=lambda enum_class: [member.value for member in enum_class]), nullable=False)
  priority: Mapped[Priority] = mapped_column(SQLAlchemyEnum(Priority, values_callable=lambda enum_class: [member.value for member in enum_class]), nullable=False)
  user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
  user: Mapped["User"] = relationship(back_populates="tasks")
