from typing import Optional
from sqlalchemy import BigInteger, Integer, SmallInteger, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Parameter(Base):
    __tablename__ = 'parameters'

    variable_name: Mapped[Optional[str]] = mapped_column(String(75))
    display_name: Mapped[Optional[str]] = mapped_column(String(100))
    short_description: Mapped[Optional[str]] = mapped_column(String(250))
    data_type_id: Mapped[int] = mapped_column(SmallInteger)
    prompt_id: Mapped[Optional[int]] = mapped_column(BigInteger)
    uom_id: Mapped[Optional[int]] = mapped_column(BigInteger)
    dimension_id: Mapped[Optional[int]] = mapped_column(BigInteger)
    order_number: Mapped[int] = mapped_column(Integer)

    data_type = None
    prompt = None
    uom = None
    dimension = None

    def __init__(self, id=None, deleted_at=None, variable_name=None, display_name=None, short_description=None, data_type_id=None, prompt_id=None, uom_id=None, dimension_id=None, order_number=None):
        super().__init__(id, deleted_at)
        self.variable_name = variable_name
        self.display_name = display_name
        self.short_description = short_description
        self.data_type_id = data_type_id
        self.prompt_id = prompt_id
        self.uom_id = uom_id
        self.dimension_id = dimension_id
        self.order_number = order_number
