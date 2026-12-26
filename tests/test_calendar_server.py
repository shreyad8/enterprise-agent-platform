import json
import pytest

from mcp_servers import calendar_server
from mcp.server.mcpserver.exceptions import ToolError


@pytest.fixture
def sample_calendar(tmp_path, monkeypatch):

    events = [
        {
            "id": 1,
            "title": "Engineering Standup",
            "start": "2026-01-12T10:00:00",
            "end": "2026-01-12T11:00:00",
            "department": "Engineering"
        },
        {
            "id": 2,
            "title": "Revenue Review",
            "start": "2026-01-12T13:00:00",
            "end": "2026-01-12T14:00:00",
            "department": "Sales"
        }
    ]

    path = tmp_path / "calendar.json"

    path.write_text(json.dumps(events))

    monkeypatch.setattr(
        calendar_server,
        "DATA_PATH",
        path
    )

    return path


def test_list_events(sample_calendar):

    result = calendar_server.list_events(
        "2026-01-12",
        "2026-01-12"
    )

    assert len(result) == 2


def test_search_events(sample_calendar):

    result = calendar_server.search_events("revenue")

    assert len(result) == 1
    assert result[0]["title"] == "Revenue Review"


def test_available_interval(sample_calendar):

    result = calendar_server.check_availability(
        "2026-01-12T11:00:00",
        "2026-01-12T12:00:00"
    )

    assert result["available"] is True


def test_conflicting_interval(sample_calendar):

    result = calendar_server.check_availability(
        "2026-01-12T10:30:00",
        "2026-01-12T11:30:00"
    )

    assert result["available"] is False
    assert len(result["conflicts"]) == 1


def test_find_free_slots(sample_calendar):

    result = calendar_server.find_free_slots(
        "2026-01-12",
        30
    )

    expected = [
        {
            "start": "2026-01-12T09:00:00",
            "end": "2026-01-12T10:00:00"
        },
        {
            "start": "2026-01-12T11:00:00",
            "end": "2026-01-12T13:00:00"
        },
        {
            "start": "2026-01-12T14:00:00",
            "end": "2026-01-12T17:00:00"
        }
    ]

    assert result == expected


def test_invalid_time_range(sample_calendar):

    with pytest.raises(ToolError):

        calendar_server.check_availability(
            "2026-01-12T12:00:00",
            "2026-01-12T10:00:00"
        )