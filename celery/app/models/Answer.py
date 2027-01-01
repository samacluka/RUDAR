import logging
logger = logging.getLogger(__name__)

from typing import Optional
from sqlalchemy import BigInteger, Numeric, SmallInteger, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Answer(Base):
    __tablename__ = 'answers'

    batch_id: Mapped[Optional[int]] = mapped_column(BigInteger)
    report_id: Mapped[int] = mapped_column(BigInteger)
    prompt_id: Mapped[int] = mapped_column(BigInteger)
    answer: Mapped[Optional[str]] = mapped_column(Text)
    verified: Mapped[Optional[int]] = mapped_column(SmallInteger)
    processing_cost: Mapped[Optional[float]] = mapped_column(Numeric(15, 10))

    # `verified` is user input owned by the UI; the worker only reads it.
    _readonly_attrs = frozenset({'verified'})

    _pseudo_attr_defaults = {'report': None, 'prompt': None}

    def __init__(self, id=None, deleted_at=None, batch_id=None, report_id=None, prompt_id=None, answer=None, verified=None, processing_cost=None):
        super().__init__(id, deleted_at)
        self._assign(batch_id=batch_id, report_id=report_id, prompt_id=prompt_id,
                     answer=answer, verified=verified, processing_cost=processing_cost)

    @classmethod
    def beforeInsertHook(cls, session, insert_instances):
        logger.info(f"Deleting old answers by report and prompt")
        seen = set()
        for instance in insert_instances:
            values = (instance.report_id, instance.prompt_id)
            if values in seen or not all(values):
                print(f"Skipping deletion hook for: {values}")
                continue
            seen.add(values)
            cls.call_procedure(session, "CALL _delete_answers_by_report_and_prompt(:report_id, :prompt_id);",
                               {"report_id": instance.report_id, "prompt_id": instance.prompt_id})
