"""Local SQLite database adapter for Vega Ticketing development.

Uses the isolated local development database by default.
This module does not connect to Supabase or Cloudflare.
"""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator


DEFAULT_DB_PATH = Path("data") / "vega_ticketing_dev.db"

TICKET_FIELDS = (
    "id",
    "date",
    "username",
    "department",
    "complaint",
    "location",
    "attendedby",
    "status",
    "category",
    "starttime",
    "closetime",
    "resolutiontime",
    "remarks",
    "createdat",
    "updatedat",
)

NAS_FIELDS = (
    "id",
    "date",
    "servername",
    "status",
    "storageused",
    "remarks",
    "method",
    "duration",
    "createdat",
)


class LocalDatabase:
    """SQLite adapter for local Vega Ticketing development."""

    def __init__(self, db_path: str | Path = DEFAULT_DB_PATH) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")

        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def execute(
        self,
        sql: str,
        parameters: tuple[Any, ...] = (),
    ) -> None:
        with self.connect() as connection:
            connection.execute(sql, parameters)

    def executescript(self, sql_script: str) -> None:
        with self.connect() as connection:
            connection.executescript(sql_script)

    def fetch_all(
        self,
        sql: str,
        parameters: tuple[Any, ...] = (),
    ) -> list[dict[str, Any]]:
        with self.connect() as connection:
            rows = connection.execute(sql, parameters).fetchall()
            return [dict(row) for row in rows]

    def fetch_one(
        self,
        sql: str,
        parameters: tuple[Any, ...] = (),
    ) -> dict[str, Any] | None:
        with self.connect() as connection:
            row = connection.execute(sql, parameters).fetchone()
            return dict(row) if row is not None else None

    def initialize(
        self,
        schema_path: str | Path = "migrations/d1_schema.sql",
    ) -> None:
        schema = Path(schema_path).read_text(encoding="utf-8")
        self.executescript(schema)

    def create_ticket(self, payload: dict[str, Any]) -> int:
        allowed = [
            "date",
            "username",
            "department",
            "complaint",
            "location",
            "attendedby",
            "status",
            "category",
            "starttime",
            "closetime",
            "resolutiontime",
            "remarks",
        ]

        values = {field: payload.get(field) for field in allowed}

        defaults = {
            "status": "Open",
            "category": "Other",
            "resolutiontime": 0,
        }
        for field, default in defaults.items():
            if values[field] is None:
                values[field] = default

        columns = ", ".join(allowed)
        placeholders = ", ".join("?" for _ in allowed)
        parameters = tuple(values[field] for field in allowed)

        sql = f"""
            INSERT INTO tickets ({columns})
            VALUES ({placeholders})
        """

        with self.connect() as connection:
            cursor = connection.execute(sql, parameters)
            return int(cursor.lastrowid)

    def list_tickets(
        self,
        status: str | None = None,
        location: str | None = None,
        attendedby: str | None = None,
    ) -> list[dict[str, Any]]:
        sql = "SELECT * FROM tickets WHERE 1 = 1"
        parameters: list[Any] = []

        if status:
            sql += " AND status = ?"
            parameters.append(status)

        if location:
            sql += " AND location = ?"
            parameters.append(location)

        if attendedby:
            sql += " AND attendedby = ?"
            parameters.append(attendedby)

        sql += " ORDER BY date DESC, id DESC"
        return self.fetch_all(sql, tuple(parameters))

    def get_ticket(self, ticket_id: int) -> dict[str, Any] | None:
        return self.fetch_one(
            "SELECT * FROM tickets WHERE id = ?",
            (ticket_id,),
        )

    def update_ticket(
        self,
        ticket_id: int,
        payload: dict[str, Any],
    ) -> bool:
        allowed = [
            "date",
            "username",
            "department",
            "complaint",
            "location",
            "attendedby",
            "status",
            "category",
            "starttime",
            "closetime",
            "resolutiontime",
            "remarks",
        ]

        updates = {
            field: value
            for field, value in payload.items()
            if field in allowed
        }

        if not updates:
            return False

        assignments = [f"{field} = ?" for field in updates]
        assignments.append("updatedat = CURRENT_TIMESTAMP")

        parameters = tuple(updates.values()) + (ticket_id,)
        set_sql = ", ".join(assignments)
        sql = f"UPDATE tickets SET {set_sql} WHERE id = ?"

        with self.connect() as connection:
            cursor = connection.execute(sql, parameters)
            return cursor.rowcount > 0

    def delete_ticket(self, ticket_id: int) -> bool:
        with self.connect() as connection:
            cursor = connection.execute(
                "DELETE FROM tickets WHERE id = ?",
                (ticket_id,),
            )
            return cursor.rowcount > 0

    def save_nas_log(self, payload: dict[str, Any]) -> int:
        allowed = [
            "date",
            "servername",
            "status",
            "storageused",
            "remarks",
            "method",
            "duration",
        ]

        values = {field: payload.get(field) for field in allowed}

        defaults = {
            "status": "Success",
            "storageused": 0,
        }
        for field, default in defaults.items():
            if values[field] is None:
                values[field] = default

        columns = ", ".join(allowed)
        placeholders = ", ".join("?" for _ in allowed)
        parameters = tuple(values[field] for field in allowed)

        sql = f"""
            INSERT INTO nas_backups ({columns})
            VALUES ({placeholders})
        """

        with self.connect() as connection:
            cursor = connection.execute(sql, parameters)
            return int(cursor.lastrowid)

    def list_nas_logs(
        self,
        servername: str | None = None,
        status: str | None = None,
    ) -> list[dict[str, Any]]:
        sql = "SELECT * FROM nas_backups WHERE 1 = 1"
        parameters: list[Any] = []

        if servername:
            sql += " AND servername = ?"
            parameters.append(servername)

        if status:
            sql += " AND status = ?"
            parameters.append(status)

        sql += " ORDER BY date DESC, id DESC"
        return self.fetch_all(sql, tuple(parameters))

    def get_nas_log(self, log_id: int) -> dict[str, Any] | None:
        return self.fetch_one(
            "SELECT * FROM nas_backups WHERE id = ?",
            (log_id,),
        )

    def delete_nas_log(self, log_id: int) -> bool:
        with self.connect() as connection:
            cursor = connection.execute(
                "DELETE FROM nas_backups WHERE id = ?",
                (log_id,),
            )
            return cursor.rowcount > 0