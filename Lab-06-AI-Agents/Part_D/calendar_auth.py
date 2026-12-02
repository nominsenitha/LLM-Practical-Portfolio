
from pathlib import Path
import traceback

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build


# Google Calendar read-only permission
SCOPES = [
    "https://www.googleapis.com/auth/calendar.readonly"
]

# File locations
PART_D_DIR = Path(__file__).resolve().parent

CREDENTIALS_FILE = PART_D_DIR / "credentials.json"
TOKEN_FILE = PART_D_DIR / "token.json"


def get_calendar_service():
    """Authenticate and connect to Google Calendar."""

    if not CREDENTIALS_FILE.is_file():
        raise FileNotFoundError(
            "credentials.json was not found in Part_D."
        )

    creds = None

    # Step 1: Load existing token if available
    if TOKEN_FILE.exists():
        print("Existing token.json found.")

        creds = Credentials.from_authorized_user_file(
            str(TOKEN_FILE),
            SCOPES
        )
    else:
        print("No existing token.json found.")

    # Step 2: Authenticate if necessary
    if not creds or not creds.valid:

        if creds and creds.expired and creds.refresh_token:
            print("Refreshing existing OAuth token...")

            creds.refresh(Request())

            print("Token refresh successful.")

        else:
            print("Starting fresh OAuth browser login...")

            flow = InstalledAppFlow.from_client_secrets_file(
                str(CREDENTIALS_FILE),
                SCOPES
            )

            creds = flow.run_local_server(
                host="127.0.0.1",
                port=0,
                open_browser=True
            )

            print("OAuth authorization completed.")

        # Step 3: Save token
        TOKEN_FILE.write_text(
            creds.to_json(),
            encoding="utf-8"
        )

        print("OAuth token saved successfully.")

    else:
        print("Existing OAuth token is valid.")

    # Step 4: Build Calendar service
    print("Building Google Calendar service...")

    service = build(
        "calendar",
        "v3",
        credentials=creds
    )

    print("Calendar service initialized.")

    return service


def print_safe_error(error):
    """Display error type and traceback locations.

    Avoid printing OAuth tokens, full URLs or credentials.
    """

    print("\nGoogle Calendar authentication error:")
    print("Error type:", type(error).__name__)

    # WinError and similar exception messages
    # generally do not contain OAuth credentials.
    # Avoid printing arbitrary exception text.
    winerror = getattr(error, "winerror", None)

    if winerror is not None:
        print("Windows error code:", winerror)

    print("\nError location:")

    frames = traceback.extract_tb(error.__traceback__)

    for frame in frames[-12:]:
        print(
            f"{Path(frame.filename).name}, "
            f"line {frame.lineno}, "
            f"in {frame.name}"
        )


if __name__ == "__main__":
    print("Connecting to Google Calendar...")

    try:
        service = get_calendar_service()

        print("Fetching accessible calendars...")

        result = service.calendarList().list(
            maxResults=10
        ).execute()

        calendars = result.get("items", [])

        print("\nGoogle Calendar connection successful!")
        print("Accessible calendars:", len(calendars))

        for calendar in calendars:
            print(
                "-",
                calendar.get("summary", "Unnamed")
            )

    except Exception as error:
        print_safe_error(error)
