import logging
logger = logging.getLogger(__name__)

from datetime import datetime
from functools import lru_cache
from typing import List, Dict, Any, Optional

import pandas as pd
from sqlalchemy import BigInteger, DateTime, insert, delete, event, func, inspect, select, text, update
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from app.db import engine, SessionLocal
from .types import VectorText

_DIALECT = engine.dialect


class _ColumnInfo:
    """Compatibility wrapper exposing the attributes services expect from Column."""
    __slots__ = ('key', 'db_column_name', 'model_attr', 'column', 'nullable')

    def __init__(self, key, db_column_name, model_attr, column, nullable):
        self.key = key
        self.db_column_name = db_column_name
        self.model_attr = model_attr
        self.column = column
        self.nullable = nullable

    def __repr__(self):
        return f"_ColumnInfo(db_column_name={self.db_column_name}, model_attr={self.model_attr})"


class Base(DeclarativeBase):
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    _batch_size = 100

    # Attribute names that are readable but never written by saveAll
    # (e.g. user-input columns owned by the UI).
    _readonly_attrs = frozenset()

    # Plain (non-column) attributes populated manually by services, e.g.
    # `report`, `prompt`, `similarities`. Declared as {name: default};
    # callables (e.g. `list`) are invoked per instance. Initialized both in
    # __init__ and on ORM load (which bypasses __init__ — see _on_load).
    _pseudo_attr_defaults = {}

    def _init_pseudo_attrs(self):
        for name, default in type(self)._pseudo_attr_defaults.items():
            setattr(self, name, default() if callable(default) else default)

    def __init__(self, id=None, deleted_at=None):
        super().__init__()
        self._init_pseudo_attrs()
        # Only assign non-None values: unset attributes are omitted from
        # INSERT/UPDATE so DB defaults apply and existing data is preserved.
        if id is not None:
            self.id = id
        if deleted_at is not None:
            self.deleted_at = deleted_at

    def _assign(self, **kwargs):
        for key, value in kwargs.items():
            if value is not None:
                setattr(self, key, value)

    ###################### SQL ######################
    ###################### SQL ######################
    ###################### SQL ######################

    @classmethod
    def get_columns(cls, include_transient=False) -> Dict[str, _ColumnInfo]:
        """
        Get a dictionary of mapped attributes to their column metadata.
        `include_transient` is accepted for backwards compatibility; transient
        attributes are plain Python attributes and were never Column-mapped.
        """
        return _column_infos(cls)

    @classmethod
    def _get_columns_str(cls) -> str:
        """
        Helper method to generate a comma-separated string of column names.
        """
        parts = []
        for info in _column_infos(cls).values():
            col = info.column
            if isinstance(col.type, VectorText):
                parts.append(f"VEC_ToText(`{col.name}`) AS {info.model_attr}")
            else:
                parts.append(f"`{col.name}` AS {info.model_attr}")
        return ', '.join(parts)

    @classmethod
    def execute_select_query(cls, query: str, params: List[Any], raw: bool = False):
        """
        Helper method to execute a SQL query and return the results.
        """
        query = query.replace('$columns$', cls._get_columns_str()) \
                    .replace('$table_name$', cls.__tablename__)

        # exec_driver_sql requires a tuple for positional params; callers pass lists
        if isinstance(params, list):
            params = tuple(params)

        with engine.connect() as connection:
            result = connection.exec_driver_sql(query, params if params is not None else ())
            try:
                rows = result.mappings().all()
            finally:
                result.close()

        if raw:
            return rows
        return cls.from_mysql_dict_list(rows)

    @classmethod
    def execute_select_query_in_batches(cls, query_template: str, params: List[Any], raw: bool = False) -> List['Base']:
        """
        Executes a SQL query in batches using the class's `_batch_size` for the limit.
        The method loops until no more results are returned, incrementing the offset each time.
        """
        results = []
        offset = 0

        if isinstance(params, list):
            params = tuple(params)

        while True:
            query = query_template.replace('$columns$', cls._get_columns_str()) \
                                    .replace('$table_name$', cls.__tablename__) \
                                    .replace('$limit$', str(cls._batch_size)) \
                                    .replace('$offset$', str(offset))

            with engine.connect() as connection:
                result = connection.exec_driver_sql(query, params if params is not None else ())
                try:
                    batch = result.mappings().all()
                finally:
                    result.close()

            if not batch:
                break

            if raw:
                results.extend(batch)
            else:
                results.extend(cls.from_mysql_dict_list(batch))

            offset += cls._batch_size

        return results

    @classmethod
    def getById(cls, id):
        row = cls.getByIds([id])
        return row[0] if row else None

    @classmethod
    def getByIds(cls, ids: List[Any]) -> List['Base']:
        """
        Fetches records from the database by their IDs.
        """
        if not ids:
            return []

        with SessionLocal() as session:
            return list(session.scalars(select(cls).where(cls.id.in_(ids))))

    @classmethod
    def getAll(cls, excludeDeleted: bool = True) -> List['Base']:
        """
        Fetches all records from the database, optionally excluding deleted records.
        """
        results = []
        offset = 0

        with SessionLocal() as session:
            stmt = select(cls)
            if excludeDeleted:
                stmt = stmt.where(cls.deleted_at.is_(None))

            while True:
                batch = session.scalars(stmt.limit(cls._batch_size).offset(offset)).all()
                if not batch:
                    break
                results.extend(batch)
                if len(batch) < cls._batch_size:
                    break
                offset += cls._batch_size

        return results

    def save(self, skip_hooks: bool = False):
        saved = self.__class__.saveAll([self], skip_hooks=skip_hooks)
        return saved[0] if saved is not None and len(saved) > 0 else None

    @classmethod
    def saveAll(cls, instances: List['Base'], skip_hooks: bool = False) -> List['Base']:
        """
        Save a list of instances to the database. Handles both inserts and updates.
        """
        if not instances:
            return []

        insert_instances = [inst for inst in instances if inst.id is None]
        update_instances = [inst for inst in instances if inst.id is not None]
        readonly = getattr(cls, '_readonly_attrs', frozenset())
        mapped_keys = {a.key for a in inspect(cls).column_attrs}
        vector_keys = set(_vector_attr_keys(cls))

        def column_values(instance):
            # Only attributes actually set on the instance are written.
            # Unset columns keep their DB value (no accidental NULL overwrite).
            values = {}
            for key in instance.__dict__:
                if key not in mapped_keys or key == 'id' or key in readonly:
                    continue
                value = getattr(instance, key)
                if key in vector_keys and value is None:
                    continue
                values[getattr(cls, key)] = value
            return values

        try:
            with SessionLocal() as session:
                with session.begin():
                    if not skip_hooks and insert_instances and hasattr(cls, 'beforeInsertHook'):
                        cls.beforeInsertHook(session, insert_instances)

                    for instance in insert_instances:
                        result = session.execute(insert(cls).values(column_values(instance)))
                        primary_key = result.inserted_primary_key
                        if primary_key:
                            instance.id = primary_key[0]

                    for instance in update_instances:
                        values = column_values(instance)
                        if values:
                            session.execute(
                                update(cls)
                                .where(cls.id == instance.id)
                                .values(values)
                                .execution_options(synchronize_session=False)
                            )

                    if not skip_hooks and hasattr(cls, 'afterInsertOrUpdateHook'):
                        cls.afterInsertOrUpdateHook(session, instances)

            return instances

        except Exception as e:
            logger.error(f"An error occurred while saving to table {cls.__tablename__}: {e}")
            raise

    def delete(self, hard=True):
        self.__class__.deleteById(self.id, hard)

    @classmethod
    def deleteAll(cls, all_instances, hard=True):
        ids = [instance.id for instance in all_instances]
        cls.deleteByIds(ids, hard)

    @classmethod
    def deleteById(cls, id, hard=True):
        cls.deleteByIds([id], hard)

    @classmethod
    def deleteByIds(cls, ids, hard=True):
        if not ids:
            return

        for i in range(0, len(ids), cls._batch_size):
            batch = ids[i:i + cls._batch_size]
            with SessionLocal() as session:
                with session.begin():
                    if hard:
                        session.execute(
                            delete(cls)
                            .where(cls.id.in_(batch), cls.deleted_at.is_(None))
                            .execution_options(synchronize_session=False)
                        )
                    else:
                        session.execute(
                            update(cls)
                            .values(deleted_at=func.now())
                            .where(cls.id.in_(batch), cls.deleted_at.is_(None))
                            .execution_options(synchronize_session=False)
                        )

    @classmethod
    def for_each_in(
        cls,
        query_method: callable,
        query_kwargs: dict,
        task_method: callable,
        task_kwargs: dict,
        batch_size: int = -1,
        results_kw: str = "results"
    ):
        if batch_size < 1:
            batch_size = cls._batch_size

        outputs = []
        offset = 0
        while True:
            # Update pagination parameters
            query_kwargs.update({"offset": offset, "limit": batch_size})

            # Execute query
            results = query_method(**query_kwargs)
            if not results:  # Handles empty list/None/empty queryset
                break

            # Pass results to task
            task_kwargs[results_kw] = results
            output = task_method(**task_kwargs)
            outputs.append(output)

            # Stop if batch is smaller than limit (last page)
            if len(results) < batch_size:
                break

            offset += batch_size

        return outputs

    ###################### HELPERS ######################
    ###################### HELPERS ######################
    ###################### HELPERS ######################

    @classmethod
    def call_procedure(cls, session, sql: str, params: dict):
        """
        Execute a stored procedure inside the current session/transaction.
        Drains any result sets so the connection is clean for the next statement.
        """
        result = session.execute(text(sql), params)
        if result.returns_rows:
            result.all()

    @classmethod
    def from_mysql_dict(cls, data: Dict[str, Any]) -> 'Base':
        """
        Converts a single database result dictionary into an instance of the model class.
        """
        if not data:
            return None

        instance = cls()

        for info in _column_infos(cls).values():
            db_value = data.get(info.model_attr)
            if db_value is not None:
                column = info.column
                processor = column.type.result_processor(_DIALECT, column.type)
                if processor is not None:
                    db_value = processor(db_value)
                setattr(instance, info.model_attr, db_value)

        return instance

    @classmethod
    def from_mysql_dict_list(cls, data_list: List[Dict[str, Any]]) -> List['Base']:
        """
        Converts a list of database result dictionaries into a list of model instances.
        """
        return [cls.from_mysql_dict(data) for data in data_list]

    #########################
    ### EMBEDDING HELPERS ###
    #########################

    def to_dict(self) -> Dict[str, Any]:
        columns = self.__class__.get_columns(include_transient=True)
        return {column.model_attr: getattr(self, column.model_attr, None) for column in columns.values()}

    @classmethod
    def from_dict(cls, data_dict: Dict[str, Any]) -> Any:
        columns = cls.get_columns(include_transient=True)
        instance = cls()
        for column in columns.values():
            value = data_dict.get(column.model_attr)
            if value is not None:
                setattr(instance, column.model_attr, value)
        return instance

    @classmethod
    def to_dict_list(cls, instances: List[Any]) -> List[Dict[str, Any]]:
        return [instance.to_dict() for instance in instances]

    @classmethod
    def from_dict_list(cls, data_dicts: List[Dict[str, Any]]) -> List[Any]:
        return [cls.from_dict(dict) for dict in data_dicts]

    @classmethod
    def from_dataframe(cls, df: pd.DataFrame) -> List[Any]:
        return cls.from_dict_list(df.to_dict('records'))

    @classmethod
    def to_dataframe(cls, instances: List) -> pd.DataFrame:
        return pd.DataFrame(cls.to_dict_list(instances))


@event.listens_for(Base, "load", propagate=True)
def _init_pseudo_attrs_on_load(instance, context):
    """
    ORM loads bypass __init__, so pseudo-attrs declared in
    `_pseudo_attr_defaults` (e.g. `batch._request`, `prompt.similarities`)
    must be initialized here as well.
    """
    instance._init_pseudo_attrs()


@lru_cache(maxsize=None)
def _vector_attr_keys(cls):
    return tuple(
        prop.key for prop in inspect(cls).column_attrs
        if isinstance(prop.columns[0].type, VectorText)
    )


@lru_cache(maxsize=None)
def _column_infos(cls) -> Dict[str, _ColumnInfo]:
    mapper = inspect(cls)
    aliases = getattr(cls, '_column_aliases', {})
    infos = {}
    for prop in mapper.column_attrs:
        column = prop.columns[0]
        model_attr = aliases.get(prop.key, prop.key)
        infos[prop.key] = _ColumnInfo(
            key=prop.key,
            db_column_name=column.name,
            model_attr=model_attr,
            column=column,
            nullable=column.nullable,
        )
    return infos
