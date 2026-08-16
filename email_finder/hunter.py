"""Optional integration with the Hunter.io API for higher-confidence,
person-level email matches (e.g. named executives/owners).

Requires a HUNTER_API_KEY. Entirely optional — the crawler module works
without it, just with a lower hit rate on named contacts.
"""

import os

import requests

API_BASE = "https://api.hunter.io/v2"
REQUEST_TIMEOUT = 10


class HunterNotConfigured(RuntimeError):
    pass


def _api_key() -> str:
    key = os.environ.get("HUNTER_API_KEY")
    if not key:
        raise HunterNotConfigured(
            "Set the HUNTER_API_KEY environment variable to use Hunter.io lookups."
        )
    return key


def domain_search(domain: str, limit: int = 10) -> list:
    """Return a list of {email, first_name, last_name, position, confidence}
    dicts for people associated with the given domain."""
    params = {"domain": domain, "limit": limit, "api_key": _api_key()}
    response = requests.get(f"{API_BASE}/domain-search", params=params, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()
    data = response.json().get("data", {})
    emails = []
    for entry in data.get("emails", []):
        emails.append(
            {
                "email": entry.get("value"),
                "first_name": entry.get("first_name"),
                "last_name": entry.get("last_name"),
                "position": entry.get("position"),
                "confidence": entry.get("confidence"),
            }
        )
    return emails
