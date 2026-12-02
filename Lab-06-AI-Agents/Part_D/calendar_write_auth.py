
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow


PART_D_DIR = Path(__file__).resolve().parent

CREDENTIALS_FILE = PART_D_DIR / "credentials.json"
WRITE_TOKEN_FILE = PART_D_DIR / "token_write.json"

# Permissions for reading and creating calendar events
SCOPES = [
    "https://www.googleapis.com/auth/calendar.readonly",
    "https://www.googleapis.com/auth/calendar.events",
]


def authorize_calendar_write():
    """Authorize event creation without modifying the read-only token."""

    if not CREDENTIALS_FILE.exists():
        raise FileNotFoundError(
            "Part_D/credentials.json not found."
        )

    creds = None

    if WRITE_TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(
            str(WRITE_TOKEN_FILE),
            SCOPES
        )

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print("Refreshing calendar write token...")
            creds.refresh(Request())
        else:
            print("Starting Google Calendar authorization...")

            flow = InstalledAppFlow.from_client_secrets_file(
                str(CREDENTIALS_FILE),
                SCOPES
            )

            creds = flow.run_local_server(
                host="127.0.0.1",
                port=0,
                open_browser=True,
            )

        WRITE_TOKEN_FILE.write_text(
            creds.to_json(),
            encoding="utf-8"
        )

        print("Calendar write token saved.")

    print("Token valid:", creds.valid)
    print("Calendar event permissions configured.")
    print("No calendar event was created.")


if __name__ == "__main__":
    try:
        authorize_calendar_write()
    except Exception as error:
        print("Authorization error:", type(error).__name__)
        print("Check Google login and OAuth permissions.")
