from typing import Optional
from sqlalchemy import BigInteger, Integer, SmallInteger, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Expression(Base):
    __tablename__ = 'expressions'

    variable_name: Mapped[Optional[str]] = mapped_column(String(75))
    display_name: Mapped[Optional[str]] = mapped_column(String(100))
    short_description: Mapped[Optional[str]] = mapped_column(String(250))
    expression: Mapped[Optional[str]] = mapped_column(Text)
    uom_id: Mapped[Optional[int]] = mapped_column(BigInteger)
    data_type_id: Mapped[int] = mapped_column(SmallInteger)
    order_number: Mapped[int] = mapped_column(Integer)

    report = None
    evaluation = None

    def __init__(self, id=None, deleted_at=None, variable_name=None, display_name=None, short_description=None, expression=None, uom_id=None, data_type_id=None, order_number=None):
        super().__init__(id, deleted_at)
        self.variable_name = variable_name
        self.display_name = display_name
        self.short_description = short_description
        self.expression = expression
        self.uom_id = uom_id
        self.data_type_id = data_type_id
        self.order_number = order_number
