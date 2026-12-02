
from datetime import datetime
from pathlib import Path

from google.auth.transport.requests import Request, AuthorizedSession
from google.oauth2.credentials import Credentials
from langchain_core.tools import tool

from calendar_availability import check_calendar_availability
from calendar_tools import TIMEZONE


# Google Calendar configuration
PART_D_DIR = Path(__file__).resolve().parent

WRITE_TOKEN_FILE = PART_D_DIR / "token_write.json"

SCOPES = [
    "https://www.googleapis.com/auth/calendar.readonly",
    "https://www.googleapis.com/auth/calendar.events",
]

EVENTS_URL = (
    "https://www.googleapis.com/calendar/v3/"
    "calendars/primary/events"
)


def get_write_session():
    """Create an authenticated session and refresh expired write tokens."""

    if not WRITE_TOKEN_FILE.exists():
        raise FileNotFoundError(
            "token_write.json not found. "
            "Run calendar_write_auth.py first."
        )

    credentials = Credentials.from_authorized_user_file(
        str(WRITE_TOKEN_FILE),
        SCOPES
    )

    # Automatically refresh expired access tokens
    if not credentials.valid:

        if credentials.expired and credentials.refresh_token:
            print("Refreshing expired Calendar write token...")

            credentials.refresh(Request())

            # Save the refreshed token
            WRITE_TOKEN_FILE.write_text(
                credentials.to_json(),
                encoding="utf-8"
            )

            print("Calendar write token refreshed successfully.")

        else:
            raise RuntimeError(
                "Calendar write token is invalid. "
                "Reauthentication required."
            )

    # Use requests transport instead of httplib2
    return AuthorizedSession(credentials)


@tool
def create_calendar_event(
    title: str,
    start_time: str,
    end_time: str,
    description: str = "",
    approved: bool = False,
) -> str:
    """Create a Google Calendar event ONLY after explicit user approval.

    Args:
        title: Event title.
        start_time: Start time in YYYY-MM-DD HH:MM format.
        end_time: End time in YYYY-MM-DD HH:MM format.
        description: Optional event description.
        approved: Must be True only after the user confirms the event.
    """

    # Safety: Never create an event without approval
    if not approved:
        return (
            "APPROVAL REQUIRED: Event was not created. "
            "Show the event details to the user "
            "and request confirmation."
        )

    try:
        # Parse start and end times
        start = datetime.strptime(
            start_time,
            "%Y-%m-%d %H:%M"
        ).replace(tzinfo=TIMEZONE)

        end = datetime.strptime(
            end_time,
            "%Y-%m-%d %H:%M"
        ).replace(tzinfo=TIMEZONE)

        # Validate event details
        if not title.strip():
            return "ERROR: Event title cannot be empty."

        if end <= start:
            return "ERROR: End time must be after start time."

        # Check whether another event already exists
        availability = check_calendar_availability.invoke({
            "start_time": start_time,
            "end_time": end_time,
        })

        if not availability.startswith("AVAILABLE:"):
            return (
                "EVENT NOT CREATED: "
                + availability
            )

        # Google Calendar event payload
        event_data = {
            "summary": title.strip(),
            "description": description,
            "start": {
                "dateTime": start.isoformat(),
                "timeZone": "Asia/Colombo",
            },
            "end": {
                "dateTime": end.isoformat(),
                "timeZone": "Asia/Colombo",
            },
        }

        # Get authenticated write session
        session = get_write_session()

        # Create the event
        response = session.post(
            EVENTS_URL,
            json=event_data,
            timeout=20,
        )

        response.raise_for_status()

        created = response.json()

        return (
            "EVENT CREATED SUCCESSFULLY!\n"
            f"Title: {created.get('summary', title)}\n"
            f"Start: {start_time}\n"
            f"End: {end_time}\n"
            f"Event ID: {created.get('id', 'N/A')}\n"
            f"Calendar Link: {created.get('htmlLink', 'N/A')}"
        )

    except ValueError:
        return (
            "ERROR: Date and time must use "
            "YYYY-MM-DD HH:MM format."
        )

    except Exception as error:
        return (
            "Calendar event creation error: "
            f"{type(error).__name__}"
        )


if __name__ == "__main__":
    print("Testing Calendar Event Creation Approval...\n")

    # Safety test: No event will be created
    result = create_calendar_event.invoke({
        "title": "Lab 06 Test Event",
        "start_time": "2026-12-02 10:00",
        "end_time": "2026-12-02 11:00",
        "description": "Testing Google Calendar Agent",
        "approved": False,
    })

    print(result)
