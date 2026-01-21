"""Main entry point for the BikeReg B2C2 registration checker."""

import sys

from .bikereg import get_b2c2_registrations, NEW_ENGLAND_STATES
from .slack import post_registrations
from .storage import filter_new_registrations, mark_as_seen, load_seen_registrations


def main() -> int:
    """Check for new B2C2 registrations and post to Slack."""
    print("Fetching B2C2 registrations from BikeReg...")

    # Get all B2C2 registrations from upcoming events
    registrations = get_b2c2_registrations(
        states=NEW_ENGLAND_STATES,
        days_ahead=30,
    )
    print(f"Found {len(registrations)} total B2C2 registrations")

    # Filter to only new registrations
    seen = load_seen_registrations()
    new_registrations = filter_new_registrations(registrations, seen)
    print(f"Found {len(new_registrations)} new registrations to post")

    if not new_registrations:
        print("No new registrations to post")
        return 0

    # Post to Slack
    posted = post_registrations(new_registrations)
    print(f"Posted {len(posted)} registrations to Slack")

    # Mark posted registrations as seen
    if posted:
        mark_as_seen(posted, seen)
        print("Updated seen registrations file")

    return 0


if __name__ == "__main__":
    sys.exit(main())
