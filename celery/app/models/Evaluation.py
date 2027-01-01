import logging
logger = logging.getLogger(__name__)

from datetime import datetime
from typing import Optional
from sqlalchemy import BigInteger, DateTime, Integer, Numeric, SmallInteger, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base
from app.models.base.types import TruncatedString


class Evaluation(Base):
    __tablename__ = 'evaluations'

    report_id: Mapped[int] = mapped_column(BigInteger)
    expression_id: Mapped[int] = mapped_column(BigInteger)
    data_type_id: Mapped[int] = mapped_column(SmallInteger)
    verified: Mapped[int] = mapped_column(SmallInteger)
    date_value: Mapped[Optional[datetime]] = mapped_column(DateTime)
    string_value: Mapped[Optional[str]] = mapped_column(String(250))
    number_value: Mapped[Optional[float]] = mapped_column(Numeric(50, 20))
    boolean_value: Mapped[Optional[int]] = mapped_column(SmallInteger)
    error_notes: Mapped[Optional[str]] = mapped_column(TruncatedString(300))
    order_number: Mapped[int] = mapped_column(Integer)

    report = None

    def __init__(self, id=None, deleted_at=None, report_id=None, expression_id=None, data_type_id=None, verified=None, date_value=None, string_value=None, number_value=None, boolean_value=None, error_notes=None, order_number=None):
        super().__init__(id, deleted_at)
        self.report_id = report_id
        self.expression_id = expression_id
        self.data_type_id = data_type_id
        self.verified = verified
        self.date_value = date_value
        self.string_value = string_value
        self.number_value = number_value
        self.boolean_value = boolean_value
        self.error_notes = error_notes
        self.order_number = order_number

    @classmethod
    def beforeInsertHook(cls, session, insert_instances):
        logger.info(f"Deleting old evaluations by report and expression")
        seen = set()
        for instance in insert_instances:
            values = (instance.report_id, instance.expression_id)
            if values in seen or not all(values):
                print(f"Skipping deletion hook for: {values}")
                continue
            seen.add(values)
            cls.call_procedure(session, "CALL _delete_evaluations_by_report_and_expression(:report_id, :expression_id);",
                               {"report_id": instance.report_id, "expression_id": instance.expression_id})
