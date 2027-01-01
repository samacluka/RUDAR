import json

from sqlalchemy import String, Text, func
from sqlalchemy.types import TypeDecorator


class VectorText(TypeDecorator):
    """
    MariaDB `vector(N)` column stored as JSON text.

    Writes are wrapped in VEC_FromText(...) and reads in VEC_ToText(...),
    matching the previous Column(vector_size=N) behavior.
    """
    impl = Text
    cache_ok = True

    def __init__(self, size=None, **kwargs):
        super().__init__(**kwargs)
        self.size = size

    def process_bind_param(self, value, dialect):
        return json.dumps(value) if value is not None else None

    def process_result_value(self, value, dialect):
        return json.loads(value) if value else None

    def bind_expression(self, bindvalue):
        return func.VEC_FromText(bindvalue)

    def column_expression(self, col):
        return func.VEC_ToText(col, type_=self)


class TruncatedString(String):
    """
    String that silently truncates values to `truncate_at` characters on write,
    preserving the old Column(max_length=N) to_db_mapper behavior.
    """
    cache_ok = True

    def __init__(self, length=None, truncate_at=None, **kwargs):
        super().__init__(length, **kwargs)
        self._truncate_at = truncate_at if truncate_at is not None else length

    def bind_processor(self, dialect):
        super_proc = super().bind_processor(dialect)

        def process(value):
            if value is None:
                return None
            value = super_proc(value) if super_proc else value
            if self._truncate_at is not None:
                value = value[:self._truncate_at]
            return value

        return process
