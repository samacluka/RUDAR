import logging
logger = logging.getLogger(__name__)

import json
from typing import Optional
from sqlalchemy import BigInteger, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base
from app.models.base.types import VectorText


class Block(Base):
    __tablename__ = 'blocks'

    report_id: Mapped[int] = mapped_column(BigInteger)
    page_number: Mapped[Optional[int]] = mapped_column(Integer)
    text: Mapped[Optional[str]] = mapped_column(Text)

    embedding_768: Mapped[Optional[list]] = mapped_column(VectorText(768))
    embedding_1024: Mapped[Optional[list]] = mapped_column(VectorText(1024))
    embedding_4096: Mapped[Optional[list]] = mapped_column(VectorText(4096))

    _pseudo_attr_defaults = {'report': None}

    def __init__(self, id=None, deleted_at=None, report_id=None, page_number=None, text=None, embedding=None, embedding_768=None, embedding_1024=None, embedding_4096=None):
        super().__init__(id, deleted_at)
        self._assign(report_id=report_id, page_number=page_number, text=text,
                     embedding_768=embedding_768, embedding_1024=embedding_1024,
                     embedding_4096=embedding_4096)
        if embedding is not None:
            self.embedding = embedding

    def __repr__(self):
        return f"Block(report_id={self.report_id}, page_number={self.page_number}, text={self.text}, embedding_768.length={len(self.embedding_768) if self.embedding_768 else 0}), embedding_1024.length={len(self.embedding_1024) if self.embedding_1024 else 0}), embedding_4096.length={len(self.embedding_4096) if self.embedding_4096 else 0})"

    @property
    def embedding(self):
        if hasattr(self, 'embedding_768') and self.embedding_768:
            return self.embedding_768
        elif hasattr(self, 'embedding_1024') and self.embedding_1024:
            return self.embedding_1024
        elif hasattr(self, 'embedding_4096') and self.embedding_4096:
            return self.embedding_4096
        return None

    @embedding.setter
    def embedding(self, value):
        if value is None:
            self.embedding_768 = None
            self.embedding_1024 = None
            self.embedding_4096 = None
        elif len(value) == 768:
            self.embedding_768 = value
        elif len(value) == 1024:
            self.embedding_1024 = value
        elif len(value) == 4096:
            self.embedding_4096 = value
        else:
            raise ValueError('Vector must be of length 768, 1024, or 4096')

    @classmethod
    def beforeInsertHook(cls, session, insert_instances):
        logger.info(f"Deleting old blocks by report")
        seen = set()
        for instance in insert_instances:
            values = (instance.report_id,)
            if values in seen or not all(values):
                print(f"Skipping deletion hook for: {values}")
                continue
            seen.add(values)
            cls.call_procedure(session, "CALL _delete_blocks_by_report(:report_id);", {"report_id": instance.report_id})

    @classmethod
    def afterInsertOrUpdateHook(cls, session, instances):
        logger.info(f"Updating report flags")
        seen = set()
        for instance in instances:
            values = (instance.report_id,)
            if values in seen or not all(values):
                print(f"Skipping deletion hook for: {values}")
                continue
            seen.add(values)
            cls.call_procedure(session, "CALL _update_report_flags(:report_id);", {"report_id": instance.report_id})
