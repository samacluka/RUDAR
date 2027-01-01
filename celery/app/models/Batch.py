import json
from datetime import datetime
from typing import Optional
from sqlalchemy import DateTime, SmallInteger, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Batch(Base):
    __tablename__ = 'batches'

    cancelled_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    name: Mapped[str] = mapped_column(String(75))
    _request_json: Mapped[str] = mapped_column('request_json', Text, nullable=False)
    start_step_id: Mapped[int] = mapped_column(SmallInteger)
    end_step_id: Mapped[int] = mapped_column(SmallInteger)

    _column_aliases = {'_request_json': 'request_json'}

    _request = None

    start_step = None
    end_step = None

    def __init__(self, id=None, deleted_at=None, cancelled_at=None, name=None, start_step_id=None, end_step_id=None, request_json=None, request=None):
        super().__init__(id, deleted_at)
        self.cancelled_at = cancelled_at
        self.name = name
        self.start_step_id = start_step_id
        self.end_step_id = end_step_id

        if request_json is not None:
            self.request_json = request_json
        elif request is not None:
            self.request = request
        else:
            self._request = None
            self._request_json = None

    @property
    def request(self):
        if self._request is not None:
            return self._request
        elif self._request_json is not None:
            return json.loads(self._request_json)
        return None

    @request.setter
    def request(self, value):
        if isinstance(value, str):
            self._request = json.loads(value)
            self._request_json = value
        else:
            self._request = value
            self._request_json = json.dumps(value)

    @property
    def request_json(self):
        if self._request_json is not None:
            return self._request_json
        elif self._request is not None:
            return json.dumps(self._request)
        return None

    @request_json.setter
    def request_json(self, value):
        if isinstance(value, str):
            self._request = json.loads(value)
            self._request_json = value
        else:
            self._request = value
            self._request_json = json.dumps(value)
