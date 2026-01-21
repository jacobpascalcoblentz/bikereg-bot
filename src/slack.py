"""Slack webhook integration for posting notifications."""

import os

import httpx

from .bikereg import Registration


def get_webhook_url() -> str:
    """Get Slack webhook URL from environment."""
    url = os.environ.get("SLACK_WEBHOOK_URL")
    if not url:
        raise ValueError("SLACK_WEBHOOK_URL environment variable not set")
    return url


def format_registration_message(registration: Registration) -> dict:
    """Format a registration as a Slack message payload."""
    name = f"{registration.first_name} {registration.last_name}"
    date_str = registration.event_date.strftime("%B %d, %Y")

    text = f":bicyclist: *{name}* registered for *{registration.event_name}* ({date_str})"

    return {
        "text": text,
        "blocks": [
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": text,
                },
            },
            {
                "type": "context",
                "elements": [
                    {
                        "type": "mrkdwn",
                        "text": f"Team: {registration.team}",
                    },
                ],
            },
        ],
    }


def post_registration(registration: Registration, webhook_url: str | None = None) -> bool:
    """Post a single registration to Slack."""
    if webhook_url is None:
        webhook_url = get_webhook_url()

    payload = format_registration_message(registration)

    with httpx.Client(timeout=10.0) as client:
        response = client.post(webhook_url, json=payload)
        return response.status_code == 200


def post_registrations(
    registrations: list[Registration],
    webhook_url: str | None = None,
) -> list[Registration]:
    """Post multiple registrations to Slack. Returns list of successfully posted."""
    if webhook_url is None:
        webhook_url = get_webhook_url()

    posted = []
    for reg in registrations:
        try:
            if post_registration(reg, webhook_url):
                posted.append(reg)
        except Exception as e:
            print(f"Failed to post registration for {reg.first_name} {reg.last_name}: {e}")

    return posted
