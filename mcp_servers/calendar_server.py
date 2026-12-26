import json

from datetime import datetime, timedelta
from pathlib import Path
from typing import Annotated

from pydantic import Field

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError


mcp = MCPServer("Enterprise Calendar")

DATA_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "calendar.json"
)


# ======================================
# HELPER FUNCTIONS
# ======================================

def load_events() -> list[dict]:
    """Load the simulated calendar dataset."""

    try:
        with open(DATA_PATH, "r") as file:
            return json.load(file)

    except (FileNotFoundError, json.JSONDecodeError):
        raise ToolError(
            "Calendar data is unavailable or invalid."
        ) from None


def parse_date(value: str) -> datetime:
    """Convert a date string into a datetime object."""

    try:
        return datetime.strptime(value, "%Y-%m-%d")

    except ValueError:
        raise ToolError(
            "Date must use YYYY-MM-DD format."
        ) from None


def parse_datetime(value: str) -> datetime:
    """Parse a local datetime without a timezone offset."""

    try:
        result = datetime.fromisoformat(value)

        if result.tzinfo is not None:
            raise ValueError("Timezone offsets unsupported")

        return result

    except ValueError:
        raise ToolError(
            "Use a local datetime such as "
            "2026-01-12T10:00:00."
        ) from None


# ======================================
# MCP TOOLS
# ======================================

@mcp.tool()
def list_events(
    start_date: str,
    end_date: str
) -> list[dict]:
    """Retrieve calendar events within an inclusive date range.
    Dates must use YYYY-MM-DD format.
    """

    start = parse_date(start_date)

    end = parse_date(end_date) + timedelta(days=1)

    if start >= end:
        raise ToolError("Invalid date range.")

    matching_events = []

    for event in load_events():

        event_start = parse_datetime(event["start"])
        event_end = parse_datetime(event["end"])

        if event_start < end and event_end > start:
            matching_events.append(event)

    return sorted(
        matching_events,
        key=lambda event: event["start"]
    )


@mcp.tool()
def search_events(query: str) -> list[dict]:
    """Search calendar events by title or department."""

    keyword = query.strip().lower()

    if not keyword:
        raise ToolError("Search query cannot be empty.")

    return [
        event
        for event in load_events()
        if keyword in event["title"].lower()
        or keyword in event["department"].lower()
    ]


@mcp.tool()
def check_availability(
    start: str,
    end: str
) -> dict:
    """Check whether a specified time interval is available.
    Use local ISO datetimes such as 2026-01-12T10:00:00.
    """

    requested_start = parse_datetime(start)
    requested_end = parse_datetime(end)

    if requested_start >= requested_end:
        raise ToolError(
            "End time must be after start time."
        )

    conflicts = []

    for event in load_events():

        event_start = parse_datetime(event["start"])
        event_end = parse_datetime(event["end"])

        if (
            requested_start < event_end
            and requested_end > event_start
        ):
            conflicts.append(event)

    return {
        "available": len(conflicts) == 0,
        "conflicts": conflicts
    }


@mcp.tool()
def find_free_slots(
    date: str,
    duration_minutes: Annotated[
        int, Field(ge=1, le=480)
    ] = 30
) -> list[dict]:
    """Find available windows during 9 AM to 5 PM that
    can accommodate a meeting of the specified duration.
    Date must use YYYY-MM-DD format.
    """

    day = parse_date(date)

    work_start = day.replace(hour=9)
    work_end = day.replace(hour=17)

    if not 1 <= duration_minutes <= 480:
        raise ToolError("Invalid meeting duration.")

    minimum_duration = timedelta(
        minutes=duration_minutes
    )

    busy_intervals = []

    for event in load_events():

        event_start = parse_datetime(event["start"])
        event_end = parse_datetime(event["end"])

        # Only consider events overlapping working hours.
        if event_start < work_end and event_end > work_start:

            busy_intervals.append((
                max(event_start, work_start),
                min(event_end, work_end)
            ))

    busy_intervals.sort()

    available_slots = []

    cursor = work_start

    for event_start, event_end in busy_intervals:

        if event_start > cursor:

            gap = event_start - cursor

            if gap >= minimum_duration:

                available_slots.append({
                    "start": cursor.isoformat(),
                    "end": event_start.isoformat()
                })

        # Handles overlapping events without moving backward.
        cursor = max(cursor, event_end)

    # Check the time remaining after the final event.
    if work_end - cursor >= minimum_duration:

        available_slots.append({
            "start": cursor.isoformat(),
            "end": work_end.isoformat()
        })

    return available_slots


if __name__ == "__main__":
    mcp.run()
