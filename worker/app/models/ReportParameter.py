import logging
logger = logging.getLogger(__name__)

from datetime import datetime
from typing import Optional
from sqlalchemy import BigInteger, DateTime, Numeric, SmallInteger, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base
from app.models import DataType


class ReportParameter(Base):
    __tablename__ = 'report_parameters'

    batch_id: Mapped[Optional[int]] = mapped_column(BigInteger)
    report_id: Mapped[int] = mapped_column(BigInteger)
    parameter_id: Mapped[int] = mapped_column(BigInteger)
    prompt_id: Mapped[int] = mapped_column(BigInteger)
    processing_cost: Mapped[Optional[float]] = mapped_column(Numeric(15, 10))
    error_notes: Mapped[Optional[str]] = mapped_column(String(300))
    verified: Mapped[Optional[int]] = mapped_column(SmallInteger)
    date_value: Mapped[Optional[datetime]] = mapped_column(DateTime)
    string_value: Mapped[Optional[str]] = mapped_column(String(250))
    number_value: Mapped[Optional[float]] = mapped_column(Numeric(50, 20))
    boolean_value: Mapped[Optional[int]] = mapped_column(SmallInteger)

    # `verified` is user input owned by the UI; the worker only reads it.
    _readonly_attrs = frozenset({'verified'})

    _pseudo_attr_defaults = {'report': None, 'parameter': None, 'prompt': None,
                             'data_type': None, 'uom': None}

    def __init__(self, id=None, deleted_at=None, batch_id=None, report_id=None, parameter_id=None, prompt_id=None, processing_cost=None, error_notes=None, verified=None, date_value=None, string_value=None, number_value=None, boolean_value=None):
        super().__init__(id, deleted_at)
        self._assign(batch_id=batch_id, report_id=report_id, parameter_id=parameter_id,
                     prompt_id=prompt_id, processing_cost=processing_cost,
                     error_notes=error_notes, verified=verified, date_value=date_value,
                     string_value=string_value, number_value=number_value,
                     boolean_value=boolean_value)

    def getValue(self, dataTypeId: int):
        if(dataTypeId == DataType.STRING): return self.string_value
        elif(dataTypeId == DataType.NUMBER): return self.number_value
        elif(dataTypeId == DataType.DATE): return self.date_value
        elif(dataTypeId == DataType.BOOLEAN): return self.boolean_value
        return None

    @classmethod
    def beforeInsertHook(cls, session, insert_instances):
        logger.info(f"Deleting old report parameters by report and parameter")
        seen = set()
        for instance in insert_instances:
            values = (instance.report_id, instance.parameter_id)
            if values in seen or not all(values):
                print(f"Skipping deletion hook for: {values}")
                continue
            seen.add(values)
            cls.call_procedure(session, "CALL _delete_report_parameters_by_report_and_parameter(:report_id, :parameter_id);",
                               {"report_id": instance.report_id, "parameter_id": instance.parameter_id})
