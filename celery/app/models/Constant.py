from typing import Optional
from sqlalchemy import BigInteger, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Constant(Base):
    __tablename__ = 'constants'

    variable_name: Mapped[Optional[str]] = mapped_column(String(75))
    display_name: Mapped[Optional[str]] = mapped_column(String(100))
    short_description: Mapped[Optional[str]] = mapped_column(String(250))
    value: Mapped[Optional[float]] = mapped_column(Numeric(50, 20))
    uom_id: Mapped[Optional[int]] = mapped_column(BigInteger)
    order_number: Mapped[int] = mapped_column(Integer)

    _pseudo_attr_defaults = {'report': None}

    def __init__(self, id=None, deleted_at=None, variable_name=None, display_name=None, short_description=None, value=None, uom_id=None, order_number=None):
        super().__init__(id, deleted_at)
        self._assign(variable_name=variable_name, display_name=display_name,
                     short_description=short_description, value=value,
                     uom_id=uom_id, order_number=order_number)
