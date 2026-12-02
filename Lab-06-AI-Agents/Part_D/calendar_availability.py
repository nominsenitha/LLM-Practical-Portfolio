
from datetime import datetime, timedelta

from langchain_core.tools import tool

from calendar_tools import (
    get_authorized_session,
    calendar_get_with_retry,
    CALENDAR_API_URL,
    TIMEZONE,
)


@tool
def check_calendar_availability(
    start_time: str,
    end_time: str
) -> str:
    """Check primary Google Calendar availability.

    Args:
        start_time: Start in YYYY-MM-DD HH:MM format.
        end_time: End in YYYY-MM-DD HH:MM format.
    """

    try:
        start = datetime.strptime(
            start_time,
            "%Y-%m-%d %H:%M"
        ).replace(tzinfo=TIMEZONE)

        end = datetime.strptime(
            end_time,
            "%Y-%m-%d %H:%M"
        ).replace(tzinfo=TIMEZONE)

        if end <= start:
            return (
                "ERROR: End time must be "
                "after start time."
            )

        session = get_authorized_session()

        busy_events = []
        page_token = None

        while True:

            params = {
                "timeMin": start.isoformat(),
                "timeMax": end.isoformat(),
                "singleEvents": "true",
                "maxResults": 250,
            }

            if page_token:
                params["pageToken"] = page_token

            response = calendar_get_with_retry(
                session,
                CALENDAR_API_URL,
                params=params
            )

            response.raise_for_status()

            data = response.json()

            for event in data.get("items", []):

                if event.get("status") == "cancelled":
                    continue

                if event.get("transparency") == "transparent":
                    continue

                busy_events.append(event)

            page_token = data.get("nextPageToken")

            if not page_token:
                break

        if not busy_events:
            return (
                "AVAILABLE: No blocking calendar events "
                f"found between {start_time} "
                f"and {end_time} "
                "in the primary calendar."
            )

        return (
            f"BUSY: Found {len(busy_events)} "
            "blocking event(s) "
            "in the requested period."
        )

    except ValueError:
        return (
            "ERROR: Use YYYY-MM-DD HH:MM "
            "format for both times."
        )

    except Exception as error:
        return (
            "Calendar availability error: "
            f"{type(error).__name__}"
        )


if __name__ == "__main__":

    tomorrow = (
        datetime.now(TIMEZONE) + timedelta(days=1)
    ).date()

    start = f"{tomorrow} 10:00"
    end = f"{tomorrow} 11:00"

    print("Checking calendar availability...")
    print("Start:", start)
    print("End:", end)

    result = check_calendar_availability.invoke({
        "start_time": start,
        "end_time": end
    })

    print("\n" + result)
