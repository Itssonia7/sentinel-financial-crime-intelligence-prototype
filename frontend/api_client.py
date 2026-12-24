"""
SENTINEL - Backend API Client

Centralised communication between Streamlit
and the FastAPI backend.
"""

import requests
import os


API_BASE = os.getenv(
    "SENTINEL_API_URL",
    "http://127.0.0.1:8080"
)

TIMEOUT = 30


class APIError(Exception):
    """Raised when a backend API request fails."""


def get(endpoint, params=None):

    try:

        response = requests.get(
            f"{API_BASE}{endpoint}",
            params=params,
            timeout=TIMEOUT
        )

        response.raise_for_status()

        return response.json()

    except requests.RequestException as error:

        raise APIError(
            f"Backend request failed: {error}"
        ) from error


def post(endpoint, payload):

    try:

        response = requests.post(
            f"{API_BASE}{endpoint}",
            json=payload,
            timeout=TIMEOUT
        )

        response.raise_for_status()

        return response.json()

    except requests.RequestException as error:

        raise APIError(
            f"Backend request failed: {error}"
        ) from error


def get_health():
    return get("/health")


def get_overview():
    return get("/api/overview")


def get_alerts(limit=50, offset=0):

    return get(
        "/api/alerts",
        params={
            "limit": limit,
            "offset": offset
        }
    )


def get_investigation(transaction_id):

    return get(
        f"/api/investigations/{transaction_id}"
    )


def get_monitoring():
    return get("/api/monitoring/summary")


def submit_feedback(transaction_id, payload):

    return post(
        f"/api/cases/transactions/{transaction_id}/feedback",
        payload
    )


def get_cases(limit=100, offset=0):

    return get(
        "/api/cases",
        params={
            "limit": limit,
            "offset": offset
        }
    )


def get_case(case_id):

    return get(f"/api/cases/{case_id}")