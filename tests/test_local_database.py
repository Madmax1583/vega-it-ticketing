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

@pytest.mark.parametrize("explicit_none", [False, True])
def test_ticket_defaults(
    database: LocalDatabase,
    explicit_none: bool,
) -> None:
    payload = {
        "date": "2026-11-24",
        "username": "Default Test",
        "department": "IT",
        "complaint": "Check ticket defaults",
        "location": "Local Test",
        "attendedby": "Test Technician",
    }
    if explicit_none:
        payload.update(
            status=None,
            category=None,
            resolutiontime=None,
        )

    ticket_id = database.create_ticket(payload)
    ticket = database.get_ticket(ticket_id)

    assert ticket is not None
    assert ticket["status"] == "Open"
    assert ticket["category"] == "Other"
    assert ticket["resolutiontime"] == 0


@pytest.mark.parametrize("explicit_none", [False, True])
def test_nas_defaults(
    database: LocalDatabase,
    explicit_none: bool,
) -> None:
    payload = {
        "date": "2026-11-24",
        "servername": "LOCAL-TEST",
        "remarks": "Check NAS defaults",
    }
    if explicit_none:
        payload.update(status=None, storageused=None)

    log_id = database.save_nas_log(payload)
    log = database.get_nas_log(log_id)

    assert log is not None
    assert log["status"] == "Success"
    assert log["storageused"] == 0


def test_explicit_values_are_preserved(database: LocalDatabase) -> None:
    ticket_id = database.create_ticket(
        {
            "date": "2026-11-24",
            "username": "Explicit Values",
            "department": "IT",
            "complaint": "Preserve supplied values",
            "location": "Local Test",
            "attendedby": "Test Technician",
            "status": "Resolved",
            "category": "Printer",
            "resolutiontime": 0,
        }
    )
    ticket = database.get_ticket(ticket_id)

    assert ticket is not None
    assert ticket["status"] == "Resolved"
    assert ticket["category"] == "Printer"
    assert ticket["resolutiontime"] == 0

    log_id = database.save_nas_log(
        {
            "date": "2026-11-24",
            "servername": "LOCAL-TEST",
            "status": "Failed",
            "storageused": 12.5,
        }
    )
    log = database.get_nas_log(log_id)

    assert log is not None
    assert log["status"] == "Failed"
    assert log["storageused"] == 12.5


def test_ticket_list_filters(database: LocalDatabase) -> None:
    base = {
        "date": "2026-11-24",
        "username": "Filter Test",
        "department": "IT",
        "complaint": "Check ticket filters",
        "category": "Other",
    }

    first_id = database.create_ticket(
        {
            **base,
            "location": "Site A",
            "attendedby": "Technician A",
            "status": "Open",
        }
    )
    second_id = database.create_ticket(
        {
            **base,
            "location": "Site B",
            "attendedby": "Technician B",
            "status": "Resolved",
        }
    )
    third_id = database.create_ticket(
        {
            **base,
            "location": "Site A",
            "attendedby": "Technician B",
            "status": "Open",
        }
    )

    assert {row["id"] for row in database.list_tickets()} == {
        first_id, second_id, third_id
    }
    assert {
        row["id"] for row in database.list_tickets(status="Open")
    } == {first_id, third_id}
    assert {
        row["id"] for row in database.list_tickets(location="Site A")
    } == {first_id, third_id}
    assert {
        row["id"] for row in database.list_tickets(
            attendedby="Technician B"
        )
    } == {second_id, third_id}
    assert {
        row["id"] for row in database.list_tickets(
            status="Open",
            location="Site A",
            attendedby="Technician B",
        )
    } == {third_id}
    assert database.list_tickets(status="Missing Status") == []


def test_nas_list_filters(database: LocalDatabase) -> None:
    base = {
        "date": "2026-11-24",
        "storageused": 0,
        "remarks": "Check NAS filters",
    }

    first_id = database.save_nas_log(
        {**base, "servername": "SERVER-A", "status": "Success"}
    )
    second_id = database.save_nas_log(
        {**base, "servername": "SERVER-B", "status": "Failed"}
    )
    third_id = database.save_nas_log(
        {**base, "servername": "SERVER-A", "status": "Failed"}
    )

    assert {row["id"] for row in database.list_nas_logs()} == {
        first_id, second_id, third_id
    }
    assert {
        row["id"] for row in database.list_nas_logs(servername="SERVER-A")
    } == {first_id, third_id}
    assert {
        row["id"] for row in database.list_nas_logs(status="Failed")
    } == {second_id, third_id}
    assert {
        row["id"] for row in database.list_nas_logs(
            servername="SERVER-A",
            status="Failed",
        )
    } == {third_id}
    assert database.list_nas_logs(servername="MISSING-SERVER") == []