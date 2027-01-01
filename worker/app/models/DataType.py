from typing import Optional
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class DataType(Base):
    __tablename__ = 'data_types'

    STRING = 1
    DATE = 2
    NUMBER = 3
    BOOLEAN = 4

    name: Mapped[Optional[str]] = mapped_column(String(250))

    def __init__(self, id=None, deleted_at=None, name=None):
        super().__init__(id, deleted_at)
        self._assign(name=name)
