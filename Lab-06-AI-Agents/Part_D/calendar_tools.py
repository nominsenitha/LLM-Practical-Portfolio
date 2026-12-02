
from datetime import datetime, time as dt_time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
import time

import requests

from google.auth.exceptions import TransportError
from google.auth.transport.requests import Request, AuthorizedSession
from google.oauth2.credentials import Credentials

from langchain_core.tools import tool


# ==========================================
# Google Calendar Configuration
# ==========================================

PART_D_DIR = Path(__file__).resolve().parent

TOKEN_FILE = PART_D_DIR / "token.json"

SCOPES = [
    "https://www.googleapis.com/auth/calendar.readonly"
]

CALENDAR_API_URL = (
    "https://www.googleapis.com/calendar/v3/"
    "calendars/primary/events"
)

TIMEZONE = ZoneInfo("Asia/Colombo")

MAX_RETRIES = 3


# ==========================================
# Google Calendar Authentication
# ==========================================

def get_authorized_session():
    """
    Create an authenticated Google Calendar session.

    Automatically refresh expired OAuth tokens.
    Retry refresh requests on temporary network failures.
    """

    if not TOKEN_FILE.exists():
        raise FileNotFoundError(
            "token.json not found. "
            "Complete Google OAuth login first."
        )

    credentials = Credentials.from_authorized_user_file(
        str(TOKEN_FILE),
        SCOPES
    )

    # Check whether access token needs refreshing
    if not credentials.valid:

        if credentials.expired and credentials.refresh_token:

            print("Refreshing expired Calendar token...")

            for attempt in range(1, MAX_RETRIES + 1):

                try:
                    credentials.refresh(Request())

                    TOKEN_FILE.write_text(
                        credentials.to_json(),
                        encoding="utf-8"
                    )

                    print(
                        "Calendar token refreshed successfully."
                    )

                    break

                except (
                    TransportError,
                    requests.exceptions.ConnectionError,
                    requests.exceptions.Timeout,
                ):

                    print(
                        "Token refresh connection failed "
                        f"(attempt {attempt}/{MAX_RETRIES})."
                    )

                    if attempt == MAX_RETRIES:
                        raise

                    time.sleep(attempt * 2)

        else:
            raise RuntimeError(
                "Calendar token is invalid. "
                "Reauthentication required."
            )

    return AuthorizedSession(credentials)


# ==========================================
# Google Calendar GET Request with Retry
# ==========================================

def calendar_get_with_retry(
    session,
    url,
    params=None
):
    """
    Send a Google Calendar GET request.

    Retry temporary connection errors,
    timeouts and selected API server errors.
    """

    for attempt in range(1, MAX_RETRIES + 1):

        try:
            response = session.get(
                url,
                params=params,
                timeout=(5, 12)
            )

            # Retry temporary API/server errors
            if response.status_code in (
                429,
                500,
                502,
                503,
                504,
            ):

                if attempt < MAX_RETRIES:

                    print(
                        "Temporary Calendar API error "
                        f"{response.status_code}. "
                        f"Retrying ({attempt}/{MAX_RETRIES})..."
                    )

                    time.sleep(attempt)

                    continue

            return response

        except (
            requests.exceptions.ConnectionError,
            requests.exceptions.Timeout,
            TransportError,
        ):

            print(
                "Calendar connection failed "
                f"(attempt {attempt}/{MAX_RETRIES})."
            )

            if attempt == MAX_RETRIES:
                raise

            time.sleep(attempt)

    raise RuntimeError(
        "Calendar request failed after retries."
    )


# ==========================================
# Tool: Read Today's Google Calendar Events
# ==========================================

@tool
def get_todays_events() -> str:
    """
    Retrieve today's events from the user's
    primary Google Calendar.

    Timezone: Asia/Colombo.
    """

    try:
        now = datetime.now(TIMEZONE)
        today = now.date()

        # Start of today
        start = datetime.combine(
            today,
            dt_time.min,
            tzinfo=TIMEZONE
        )

        # Start of tomorrow
        end = start + timedelta(days=1)

        # Create authenticated session
        session = get_authorized_session()

        # Request today's events
        response = calendar_get_with_retry(
            session,
            CALENDAR_API_URL,
            params={
                "timeMin": start.isoformat(),
                "timeMax": end.isoformat(),
                "singleEvents": "true",
                "orderBy": "startTime",
                "maxResults": 250,
            }
        )

        response.raise_for_status()

        events = response.json().get(
            "items",
            []
        )

        if not events:
            return (
                f"No events found for {today} "
                "in the primary calendar."
            )

        lines = [
            f"Google Calendar events for {today}:"
        ]

        for event in events:

            # Skip cancelled events
            if event.get("status") == "cancelled":
                continue

            title = event.get(
                "summary",
                "Untitled event"
            )

            start_info = event.get(
                "start",
                {}
            )

            # Timed events
            if "dateTime" in start_info:

                event_start = datetime.fromisoformat(
                    start_info["dateTime"].replace(
                        "Z",
                        "+00:00"
                    )
                ).astimezone(TIMEZONE)

                start_text = event_start.strftime(
                    "%I:%M %p"
                )

            # All-day events
            else:
                start_text = "All-day"

            lines.append(
                f"- {start_text}: {title}"
            )

        if len(lines) == 1:
            return (
                f"No events found for {today} "
                "in the primary calendar."
            )

        return "\n".join(lines)

    except Exception as error:

        return (
            "Google Calendar read error: "
            f"{type(error).__name__}"
        )


# ==========================================
# Standalone Test
# ==========================================

if __name__ == "__main__":

    print(
        "Checking today's Google Calendar events...\n"
    )

    result = get_todays_events.invoke({})

    print(result)
