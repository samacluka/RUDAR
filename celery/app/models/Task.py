from datetime import datetime
from typing import Optional
from sqlalchemy import BigInteger, DateTime, Integer, Numeric, SmallInteger, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Task(Base):
    __tablename__ = 'tasks'

    cancelled_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    batch_id: Mapped[int] = mapped_column(BigInteger)
    report_id: Mapped[int] = mapped_column(BigInteger)
    last_completed_step_id: Mapped[Optional[int]] = mapped_column(SmallInteger)
    task_status_id: Mapped[int] = mapped_column(SmallInteger)
    reviewed: Mapped[int] = mapped_column(SmallInteger)
    error_notes: Mapped[Optional[str]] = mapped_column(Text)
    processing_milliseconds: Mapped[Optional[int]] = mapped_column(Integer)
    processing_cost: Mapped[Optional[float]] = mapped_column(Numeric(15, 10))

    def __init__(self, id=None, deleted_at=None, cancelled_at=None, batch_id=None, report_id=None, last_completed_step_id=None, task_status_id=None, reviewed=None, error_notes=None, processing_milliseconds=None, processing_cost=None):
        super().__init__(id, deleted_at)
        self.cancelled_at = cancelled_at
        self.batch_id = batch_id
        self.report_id = report_id
        self.last_completed_step_id = last_completed_step_id
        self.task_status_id = task_status_id
        self.reviewed = reviewed
        self.error_notes = error_notes
        self.processing_milliseconds = processing_milliseconds
        self.processing_cost = processing_cost

    def __repr__(self):
        return f"Task(cancelled_at={self.cancelled_at}, batch_id={self.batch_id}, report_id={self.report_id}, last_completed_step_id={self.last_completed_step_id}, task_status_id={self.task_status_id}, error_notes={self.error_notes}, processing_milliseconds={self.processing_milliseconds}, processing_cost={self.processing_cost})"

    def __add_error_note_body(self, body: str):
        if body is None:
            return

        loc = self.error_notes.find(body) if self.error_notes is not None else -1
        if loc == -1:
            self.error_notes = f"{self.error_notes}\n- {body}" if self.error_notes is not None else f"{body}"

    def __add_error_note_header(self, header: str):
        if header is None:
            return

        lines = self.error_notes.splitlines() if self.error_notes is not None else []
        if len(lines) == 0:
            lines.append("")

        header_line = lines[0]
        loc = header_line.find(header)

        if loc == -1:
            if header_line:
                header_line = f"{header_line}, {header}"
            else:
                header_line = header

        lines[0] = header_line
        self.error_notes = "\n".join(lines)


    def add_error_note(self, body: str, header: str = "ERROR"):
        self.__add_error_note_header(header)
        self.__add_error_note_body(body)

    def save_error_note(self, body: str, header: str = "ERROR"):
        self.add_error_note(body, header)
        self.save()
