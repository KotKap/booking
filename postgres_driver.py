import dataclasses
import os
from dataclasses import fields, is_dataclass
from datetime import datetime
from typing import Any, Dict, Iterable, List, Optional, Tuple, Type, Union, get_args, get_origin

import psycopg2
from psycopg2 import Error, sql
from dotenv import load_dotenv

load_dotenv()


class PostgresDBDriver:
    """Простой драйвер PostgreSQL для внешнего использования."""

    def __init__(
        self,
        host: Optional[str] = None,
        database: Optional[str] = None,
        user: Optional[str] = None,
        password: Optional[str] = None,
        port: Optional[str] = None,
    ) -> None:
        self.host = host or os.getenv("DB_HOST", "localhost")
        self.database = database or os.getenv("DB_NAME", "postgres")
        self.user = user or os.getenv("DB_USER", "postgres")
        self.password = password or os.getenv("DB_PASSWORD", "password")
        self.port = port or os.getenv("DB_PORT", "5432")

        self.conn: Optional[psycopg2.extensions.connection] = None
        self.cursor: Optional[psycopg2.extensions.cursor] = None

    def connect(self) -> None:
        """Устанавливает подключение к базе данных."""
        if self.conn and self.conn.closed == 0:
            return

        self.conn = psycopg2.connect(
            host=self.host,
            database=self.database,
            user=self.user,
            password=self.password,
            port=self.port,
        )
        self.cursor = self.conn.cursor()

    def close(self) -> None:
        """Закрывает курсор и соединение."""
        if self.cursor:
            self.cursor.close()
            self.cursor = None
        if self.conn:
            self.conn.close()
            self.conn = None

    def _ensure_connection(self) -> None:
        if not self.conn or self.conn.closed != 0:
            self.connect()

    def _is_optional(self, annotation: Any) -> bool:
        origin = get_origin(annotation)
        if origin is Union:
            return type(None) in get_args(annotation)
        return False

    def _resolve_type(self, annotation: Any) -> str:
        origin = get_origin(annotation)
        if origin is Union:
            args = [arg for arg in get_args(annotation) if arg is not type(None)]
            if len(args) == 1:
                return self._resolve_type(args[0])
        if annotation is int:
            return "INTEGER"
        if annotation is str:
            return "VARCHAR(255)"
        if annotation is bool:
            return "BOOLEAN"
        if annotation is float:
            return "REAL"
        if annotation is datetime:
            return "TIMESTAMP"
        return "TEXT"

    def _format_default(self, value: Any) -> str:
        if isinstance(value, str):
            return f"'{value.replace("'", "''")}'"
        if isinstance(value, bool):
            return "TRUE" if value else "FALSE"
        if isinstance(value, (int, float)):
            return str(value)
        return "NULL"

    def _table_name_from_model(self, model: Type[Any]) -> str:
        name = model.__name__
        if name.endswith("User"):
            return "users"
        if name.endswith("Table"):
            return "tables"
        if name.endswith("Booking"):
            return "bookings"

        snake = []
        for idx, ch in enumerate(name):
            if ch.isupper() and idx and name[idx - 1].islower():
                snake.append("_")
            snake.append(ch.lower())
        return "".join(snake) + "s"

    def _column_definition(self, field: dataclasses.Field) -> str:
        column_name = field.name
        if column_name == "id":
            return "id SERIAL PRIMARY KEY"

        sql_type = self._resolve_type(field.type)
        is_required = (
            field.default is dataclasses.MISSING
            and field.default_factory is dataclasses.MISSING
            and not self._is_optional(field.type)
        )
        nullable = " NOT NULL" if is_required else ""
        default_clause = ""

        if field.default is not dataclasses.MISSING and field.default is not None:
            default_clause = f" DEFAULT {self._format_default(field.default)}"

        return f"{column_name} {sql_type}{nullable}{default_clause}"

    def execute(
        self,
        query: str,
        params: Optional[Tuple[Any, ...]] = None,
        commit: bool = False,
    ) -> List[Tuple[Any, ...]]:
        """Выполняет SQL-запрос и возвращает результат."""
        self._ensure_connection()
        assert self.cursor is not None

        self.cursor.execute(query, params or ())
        if commit:
            assert self.conn is not None
            self.conn.commit()

        try:
            return self.cursor.fetchall()
        except psycopg2.ProgrammingError:
            return []

    def create_table(self, model: Type[Any], schema: Optional[str] = None) -> None:
        """Создает таблицу для dataclass-модели, если она не существует.

        Если передан параметр schema или задан `DB_SCHEMA` в окружении, таблица
        создаётся в указанной схеме.
        """
        if not is_dataclass(model):
            raise TypeError("create_table expects a dataclass model")

        schema = schema or os.getenv("DB_SCHEMA")
        self._ensure_connection()
        assert self.cursor is not None

        table_name = self._table_name_from_model(model)
        column_definitions = [self._column_definition(field) for field in fields(model)]

        table_identifier = (
            sql.Identifier(schema, table_name)
            if schema
            else sql.Identifier(table_name)
        )

        query = sql.SQL(
            "CREATE TABLE IF NOT EXISTS {table} ({columns})"
        ).format(
            table=table_identifier,
            columns=sql.SQL(", ").join(sql.SQL(defn) for defn in column_definitions),
        )

        self.cursor.execute(query)
        assert self.conn is not None
        self.conn.commit()

    def insert(self, table_name: str, data: Dict[str, Any]) -> None:
        """Вставляет строку в указанную таблицу."""
        self._ensure_connection()
        assert self.cursor is not None

        columns = [sql.Identifier(col) for col in data.keys()]
        values = [sql.Placeholder() for _ in data.values()]
        query = sql.SQL("INSERT INTO {table} ({fields}) VALUES ({values})").format(
            table=sql.Identifier(table_name),
            fields=sql.SQL(", ").join(columns),
            values=sql.SQL(", ").join(values),
        )

        self.cursor.execute(query, tuple(data.values()))
        assert self.conn is not None
        self.conn.commit()

    def select(
        self,
        table_name: str,
        columns: Optional[Iterable[str]] = None,
        where: Optional[Dict[str, Any]] = None,
    ) -> List[Tuple[Any, ...]]:
        """Возвращает строки из таблицы по заданным условиям."""
        self._ensure_connection()
        assert self.cursor is not None

        selected_columns = (
            sql.SQL(", ").join(sql.Identifier(col) for col in columns)
            if columns
            else sql.SQL("*")
        )

        query = sql.SQL("SELECT {fields} FROM {table}").format(
            fields=selected_columns,
            table=sql.Identifier(table_name),
        )

        params: Tuple[Any, ...] = ()
        if where:
            condition = sql.SQL(" AND ").join(
                sql.SQL("{} = {} ").format(sql.Identifier(k), sql.Placeholder()) for k in where.keys()
            )
            query = sql.SQL("{base} WHERE {condition}").format(
                base=query,
                condition=condition,
            )
            params = tuple(where.values())

        self.cursor.execute(query, params)
        return self.cursor.fetchall()

    def update(
        self,
        table_name: str,
        updates: Dict[str, Any],
        where: Dict[str, Any],
    ) -> None:
        """Обновляет строки в таблице."""
        self._ensure_connection()
        assert self.cursor is not None

        set_clause = sql.SQL(", ").join(
            sql.SQL("{} = {}").format(sql.Identifier(k), sql.Placeholder()) for k in updates.keys()
        )
        where_clause = sql.SQL(" AND ").join(
            sql.SQL("{} = {}").format(sql.Identifier(k), sql.Placeholder()) for k in where.keys()
        )

        query = sql.SQL(
            "UPDATE {table} SET {set_clause} WHERE {where_clause}"
        ).format(
            table=sql.Identifier(table_name),
            set_clause=set_clause,
            where_clause=where_clause,
        )

        self.cursor.execute(query, tuple(updates.values()) + tuple(where.values()))
        assert self.conn is not None
        self.conn.commit()

    def delete(self, table_name: str, where: Dict[str, Any]) -> None:
        """Удаляет строки из таблицы."""
        self._ensure_connection()
        assert self.cursor is not None

        where_clause = sql.SQL(" AND ").join(
            sql.SQL("{} = {}").format(sql.Identifier(k), sql.Placeholder()) for k in where.keys()
        )
        query = sql.SQL("DELETE FROM {table} WHERE {where_clause}").format(
            table=sql.Identifier(table_name),
            where_clause=where_clause,
        )
        self.cursor.execute(query, tuple(where.values()))
        assert self.conn is not None
        self.conn.commit()

    def __enter__(self) -> "PostgresDBDriver":
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.close()


__all__ = ["PostgresDBDriver"]
