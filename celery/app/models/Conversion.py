import logging
logger = logging.getLogger(__name__)

from typing import Optional
from sqlalchemy import BigInteger, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Conversion(Base):
    __tablename__ = 'conversions'

    from_uom_id: Mapped[Optional[int]] = mapped_column(BigInteger)
    to_uom_id: Mapped[Optional[int]] = mapped_column(BigInteger)
    expression: Mapped[Optional[str]] = mapped_column(Text)

    def __init__(self, id=None, deleted_at=None, from_uom_id=None, to_uom_id=None, expression=None):
        super().__init__(id, deleted_at)
        self.from_uom_id = from_uom_id
        self.to_uom_id = to_uom_id
        self.expression = expression
