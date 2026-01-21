"""Storage for tracking posted registrations to avoid duplicates."""

import json
from datetime import datetime
from pathlib import Path

from .bikereg import Registration


def get_data_path() -> Path:
    """Get path to the seen registrations JSON file."""
    # Look for data directory relative to this file's location
    src_dir = Path(__file__).parent
    data_path = src_dir.parent / "data" / "seen_registrations.json"
    return data_path


def load_seen_registrations(path: Path | None = None) -> dict[str, str]:
    """Load previously seen registrations from JSON file."""
    if path is None:
        path = get_data_path()

    if not path.exists():
        return {}

    with open(path) as f:
        return json.load(f)


def save_seen_registrations(seen: dict[str, str], path: Path | None = None) -> None:
    """Save seen registrations to JSON file."""
    if path is None:
        path = get_data_path()

    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, "w") as f:
        json.dump(seen, f, indent=2, sort_keys=True)


def make_registration_key(registration: Registration) -> str:
    """Create a unique key for a registration."""
    return f"event_{registration.event_id}_{registration.first_name}_{registration.last_name}"


def filter_new_registrations(
    registrations: list[Registration],
    seen: dict[str, str] | None = None,
) -> list[Registration]:
    """Filter out registrations that have already been posted."""
    if seen is None:
        seen = load_seen_registrations()

    new_registrations = []
    for reg in registrations:
        key = make_registration_key(reg)
        if key not in seen:
            new_registrations.append(reg)

    return new_registrations


def mark_as_seen(
    registrations: list[Registration],
    seen: dict[str, str] | None = None,
    save: bool = True,
) -> dict[str, str]:
    """Mark registrations as seen and optionally save to file."""
    if seen is None:
        seen = load_seen_registrations()

    today = datetime.now().strftime("%Y-%m-%d")

    for reg in registrations:
        key = make_registration_key(reg)
        seen[key] = today

    if save:
        save_seen_registrations(seen)

    return seen
