"""BikeReg API client and registration scraping."""

import re
from dataclasses import dataclass
from datetime import datetime, timedelta

import httpx
from bs4 import BeautifulSoup


@dataclass
class Event:
    event_id: int
    name: str
    date: datetime
    url: str


@dataclass
class Registration:
    first_name: str
    last_name: str
    team: str
    event_id: int
    event_name: str
    event_date: datetime


BIKEREG_BASE = "https://www.bikereg.com"
NEW_ENGLAND_STATES = ["MA", "CT", "NH", "VT", "RI", "ME"]


def get_upcoming_events(
    states: list[str] | None = None,
    days_ahead: int = 30,
) -> list[Event]:
    """Fetch upcoming events from BikeReg search API."""
    if states is None:
        states = NEW_ENGLAND_STATES

    start_date = datetime.now()
    end_date = start_date + timedelta(days=days_ahead)

    events = []

    with httpx.Client(timeout=30.0) as client:
        # BikeReg search page with state filters
        params = {
            "states": ",".join(states),
            "startdate": start_date.strftime("%Y-%m-%d"),
            "enddate": end_date.strftime("%Y-%m-%d"),
        }

        response = client.get(
            f"{BIKEREG_BASE}/events/search",
            params=params,
            follow_redirects=True,
        )
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        # Find event links - BikeReg uses various formats
        for link in soup.select("a[href*='/events/']"):
            href = link.get("href", "")
            match = re.search(r"/events/[^/]*?(\d+)", href)
            if not match:
                match = re.search(r"EventId=(\d+)", href)
            if match:
                event_id = int(match.group(1))
                name = link.get_text(strip=True)
                if name and event_id:
                    events.append(
                        Event(
                            event_id=event_id,
                            name=name,
                            date=start_date,
                            url=f"{BIKEREG_BASE}{href}" if href.startswith("/") else href,
                        )
                    )

    # Deduplicate by event_id
    seen_ids = set()
    unique_events = []
    for event in events:
        if event.event_id not in seen_ids:
            seen_ids.add(event.event_id)
            unique_events.append(event)

    return unique_events


def get_event_registrations(event_id: int) -> list[dict]:
    """Fetch registrations for a specific event by scraping the confirmed list."""
    registrations = []

    with httpx.Client(timeout=30.0) as client:
        url = f"{BIKEREG_BASE}/Registration/ConfirmedSingleRace.aspx"
        params = {"EventID": event_id}

        response = client.get(url, params=params, follow_redirects=True)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        # Find the registration table
        table = soup.find("table", {"id": "MainContent_gvConfirmed"})
        if not table:
            table = soup.find("table", class_="confirmed-list")
            if not table:
                table = soup.find("table")

        if table:
            rows = table.find_all("tr")[1:]  # Skip header row
            for row in rows:
                cells = row.find_all("td")
                if len(cells) >= 3:
                    first_name = cells[0].get_text(strip=True)
                    last_name = cells[1].get_text(strip=True)
                    team = cells[2].get_text(strip=True) if len(cells) > 2 else ""

                    registrations.append({
                        "first_name": first_name,
                        "last_name": last_name,
                        "team": team,
                    })

    return registrations


def get_b2c2_registrations(
    states: list[str] | None = None,
    days_ahead: int = 30,
) -> list[Registration]:
    """Get all B2C2 team registrations from upcoming events."""
    if states is None:
        states = NEW_ENGLAND_STATES

    b2c2_registrations = []
    events = get_upcoming_events(states, days_ahead)

    for event in events:
        try:
            registrations = get_event_registrations(event.event_id)
            for reg in registrations:
                team = reg.get("team", "").upper()
                if "B2C2" in team or "BOSTON 2C" in team:
                    b2c2_registrations.append(
                        Registration(
                            first_name=reg["first_name"],
                            last_name=reg["last_name"],
                            team=reg["team"],
                            event_id=event.event_id,
                            event_name=event.name,
                            event_date=event.date,
                        )
                    )
        except Exception as e:
            print(f"Error fetching registrations for event {event.event_id}: {e}")
            continue

    return b2c2_registrations
