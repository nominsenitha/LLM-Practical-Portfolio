
from pathlib import Path

from google.oauth2.credentials import Credentials
from google.auth.transport.requests import AuthorizedSession


PART_D_DIR = Path(__file__).resolve().parent
TOKEN_FILE = PART_D_DIR / "token.json"

SCOPES = [
    "https://www.googleapis.com/auth/calendar.readonly"
]

CALENDAR_API_URL = (
    "https://www.googleapis.com/calendar/v3/"
    "users/me/calendarList"
)


def test_calendar_connection():
    """Test Google Calendar using Requests instead of httplib2."""

    if not TOKEN_FILE.exists():
        print("ERROR: token.json not found.")
        return

    print("Loading existing OAuth token...")

    credentials = Credentials.from_authorized_user_file(
        str(TOKEN_FILE),
        SCOPES
    )

    print("Token valid:", credentials.valid)

    if not credentials.valid:
        print("Token is not valid. Authentication required.")
        return

    print("Connecting with AuthorizedSession...")

    session = AuthorizedSession(credentials)

    try:
        response = session.get(
            CALENDAR_API_URL,
            params={"maxResults": 10},
            timeout=20
        )

        print("HTTP status:", response.status_code)

        if response.status_code == 200:
            data = response.json()
            calendars = data.get("items", [])

            print("\nGoogle Calendar connection successful!")
            print("Accessible calendars:", len(calendars))

            for calendar in calendars:
                print(
                    "-",
                    calendar.get("summary", "Unnamed")
                )

        else:
            print(
                "Calendar API returned an error status."
            )
            print(
                "Check permissions and OAuth scopes."
            )

    except Exception as error:
        print("Connection error type:", type(error).__name__)


if __name__ == "__main__":
    test_calendar_connection()
