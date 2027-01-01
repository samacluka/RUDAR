import logging
logger = logging.getLogger(__name__)

from typing import Optional
from sqlalchemy import BigInteger, Float
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Similarity(Base):
    __tablename__ = 'similarities'

    report_id: Mapped[int] = mapped_column(BigInteger)
    block_id: Mapped[int] = mapped_column(BigInteger)
    prompt_id: Mapped[int] = mapped_column(BigInteger)
    relatedness: Mapped[Optional[float]] = mapped_column(Float)

    _pseudo_attr_defaults = {'report': None, 'block': None, 'prompt': None}

    def __init__(self, id=None, deleted_at=None, report_id=None, block_id=None, prompt_id=None, relatedness=None):
        super().__init__(id, deleted_at)
        self._assign(report_id=report_id, block_id=block_id, prompt_id=prompt_id,
                     relatedness=relatedness)

    def __repr__(self):
        return f"Similarity(report_id={self.report_id}, block_id={self.block_id}, prompt_id={self.prompt_id}, relatedness={self.relatedness})"

    @classmethod
    def beforeInsertHook(cls, session, insert_instances):
        logger.info(f"Deleting old similarities by report and prompt")
        seen = set()
        for instance in insert_instances:
            values = (instance.report_id, instance.prompt_id)
            if values in seen or not all(values):
                print(f"Skipping deletion hook for: {values}")
                continue
            seen.add(values)
            cls.call_procedure(session, "CALL _delete_similarities_by_report_and_prompt(:report_id, :prompt_id);",
                               {"report_id": instance.report_id, "prompt_id": instance.prompt_id})
