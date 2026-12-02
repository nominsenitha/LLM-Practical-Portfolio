
from datetime import datetime, timedelta

from calendar_create_tool import create_calendar_event
from calendar_tools import TIMEZONE


def main():
    print("\n=== Lab 06: Google Calendar Event Demo ===\n")

    # Test event scheduled for tomorrow
    tomorrow = (
        datetime.now(TIMEZONE) + timedelta(days=1)
    ).date()

    title = "Lab 06 AI Agent Test Event"
    start_time = f"{tomorrow} 10:00"
    end_time = f"{tomorrow} 11:00"
    description = "Created during Lab 06 Part D testing"

    print("Proposed event:")
    print("Title:", title)
    print("Start:", start_time)
    print("End:", end_time)
    print("Description:", description)
    print("Timezone: Asia/Colombo")

    print("\nThis event will be added to your Google Calendar.")
    approval = input("Do you approve? Type YES to create: ").strip()

    if approval != "YES":
        print("\nCancelled. No event was created.")
        return

    print("\nChecking availability and creating event...")

    result = create_calendar_event.invoke({
        "title": title,
        "start_time": start_time,
        "end_time": end_time,
        "description": description,
        "approved": True,
    })

    print("\n" + result)


if __name__ == "__main__":
    main()
