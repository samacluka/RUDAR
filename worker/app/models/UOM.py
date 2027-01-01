import logging
logger = logging.getLogger(__name__)

from typing import List, Optional
from sqlalchemy import BigInteger, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class UOM(Base):
    __tablename__ = 'uoms'

    name: Mapped[Optional[str]] = mapped_column(String(100))
    symbol: Mapped[Optional[str]] = mapped_column(String(50))
    dimension_id: Mapped[Optional[int]] = mapped_column(BigInteger)

    _pseudo_attr_defaults = {'dimension': None}

    def __init__(self, id=None, deleted_at=None, name=None, symbol=None, dimension_id=None):
        super().__init__(id, deleted_at)
        self._assign(name=name, symbol=symbol, dimension_id=dimension_id)

    def get_name(self) -> str:
        return self.name or self.symbol or None

    @classmethod
    def get_by_name(cls, name) -> 'UOM':
        logger.info(f"Getting UOM by name: {name}")

        if name is None:
            return None

        query = f"""SELECT *
                    FROM uoms
                    WHERE (name = %s OR symbol = %s) AND is_deleted = 0
                    """
        list_of_one = UOM.execute_select_query(query, (name, name))

        if list_of_one is not None and len(list_of_one) > 0:
            return list_of_one[0]

        return None
