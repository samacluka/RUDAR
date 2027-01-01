from typing import Optional
from sqlalchemy import Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Prompt(Base):
    __tablename__ = 'prompts'

    name: Mapped[Optional[str]] = mapped_column(String(100))
    text: Mapped[Optional[str]] = mapped_column(Text)
    order_number: Mapped[int] = mapped_column(Integer)

    _pseudo_attr_defaults = {'similarities': list, 'parameters': list, 'chained_answers': list}

    def __init__(self, id=None, deleted_at=None, name=None, text=None, order_number=None):
        super().__init__(id, deleted_at)
        self._assign(name=name, text=text, order_number=order_number)

    def __repr__(self):
        return f"Prompt(name={self.name}, text={self.text}, order_number={self.order_number})"
