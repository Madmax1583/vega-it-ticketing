"""Tests for the local SQLite/D1 development adapter."""

from pathlib import Path

import pytest

from db.local_database import LocalDatabase


@pytest.fixture()
def database(tmp_path: Path) -> LocalDatabase:
    database = LocalDatabase(tmp_path / "test_ticketing.db")
    database.initialize("migrations/d1_schema.sql")
    return database


def test_initialize_creates_tables(database: LocalDatabase) -> None:
    tables = database.fetch_all(
        "SELECT name FROM sqlite_schema WHERE type = 'table' ORDER BY name"
    )
    table_names = {row["name"] for row in tables}

    expected = {
        "tickets",
        "nas_backups",
        "users",
        "tasks",
        "taskcomments",
        "notifications",
        "vendorfollowups",
        "chatthreads",
        "chatmessages",
        "userstatus",
    }

    assert expected.issubset(table_names)


def test_create_ticket_with_real_fields(database: LocalDatabase) -> None:
    ticket_id = database.create_ticket(
        {
            "date": "2026-11-24",
            "username": "Amit Sharma",
            "department": "IT",
            "complaint": "CCTV camera is offline",
            "location": "Sector - 136 Vega",
            "attendedby": "Satish",
            "status": "Open",
            "category": "CCTVCamera",
            "starttime": "2026-11-24 10:15:00",
            "closetime": None,
            "resolutiontime": 0,
            "remarks": "Initial inspection pending",
        }
    )

    ticket = database.get_ticket(ticket_id)

    assert ticket is not None
    assert ticket["username"] == "Amit Sharma"
    assert ticket["complaint"] == "CCTV camera is offline"
    assert ticket["attendedby"] == "Satish"
    assert ticket["status"] == "Open"
    assert ticket["category"] == "CCTVCamera"


def test_update_ticket_status_and_technician(database: LocalDatabase) -> None:
    ticket_id = database.create_ticket(
        {
            "date": "2026-11-24",
            "username": "Test User",
            "department": "Finance",
            "complaint": "Printer not printing",
            "location": "Knitpro 28-29",
            "attendedby": "Priyanshu",
            "status": "Open",
            "category": "Printer",
        }
    )

    updated = database.update_ticket(
        ticket_id,
        {
            "status": "Resolved",
            "attendedby": "Amit",
            "resolutiontime": 35,
            "remarks": "Spooler restarted",
            "closetime": "2026-11-24 11:00:00",
        },
    )

    ticket = database.get_ticket(ticket_id)

    assert updated is True
    assert ticket is not None
    assert ticket["status"] == "Resolved"
    assert ticket["attendedby"] == "Amit"
    assert ticket["resolutiontime"] == 35
    assert ticket["closetime"] == "2026-11-24 11:00:00"


def test_delete_ticket(database: LocalDatabase) -> None:
    ticket_id = database.create_ticket(
        {
            "date": "2026-11-24",
            "username": "Delete Test",
            "department": "HR",
            "complaint": "Temporary test ticket",
            "location": "Sector - 155 Vega",
            "attendedby": "Ranjan",
            "status": "Open",
            "category": "Other",
        }
    )

    assert database.delete_ticket(ticket_id) is True
    assert database.get_ticket(ticket_id) is None


def test_save_and_delete_nas_log(database: LocalDatabase) -> None:
    log_id = database.save_nas_log(
        {
            "date": "2026-11-24",
            "servername": "HRI",
            "status": "Success",
            "storageused": 43.3975,
            "remarks": "Daily backup completed",
        }
    )

    log = database.get_nas_log(log_id)

    assert log is not None
    assert log["servername"] == "HRI"
    assert log["status"] == "Success"
    assert log["storageused"] == 43.3975

    assert database.delete_nas_log(log_id) is True
    assert database.get_nas_log(log_id) is None