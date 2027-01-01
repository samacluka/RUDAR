from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class TaskStatus(Base):
    __tablename__ = 'task_statuses'

    QUEUED = 1
    EXECUTING = 2
    COMPLETED = 3
    CANCELLED = 4
    CRITICAL_FAILURE = 5
    GENERAL_FAILURE = 6

    name: Mapped[str] = mapped_column(String(50))
    description: Mapped[str] = mapped_column(String(250))

    def __init__(self, id=None, deleted_at=None, name=None, description=None):
        super().__init__(id, deleted_at)
        self.name = name
        self.description = description
