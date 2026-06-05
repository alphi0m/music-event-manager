import os
from typing import Any

import requests


DEFAULT_API_BASE_URL = "http://127.0.0.1:5000"


class ApiClientError(RuntimeError):
    def __init__(self, message: str, status_code: int | None = None):
        super().__init__(message)
        self.status_code = status_code


def get_api_base_url() -> str:
    return os.getenv("MUSIC_EVENT_API_URL", DEFAULT_API_BASE_URL).rstrip("/")


def request_json(method: str, path: str, **kwargs) -> Any:
    url = f"{get_api_base_url()}{path}"

    try:
        response = requests.request(method, url, timeout=5, **kwargs)
    except requests.RequestException as error:
        raise ApiClientError(f"Backend non raggiungibile: {error}") from error

    try:
        payload = response.json()
    except ValueError as error:
        raise ApiClientError("Il backend ha restituito una risposta non JSON.", response.status_code) from error

    if response.status_code >= 400:
        message = payload.get("error", "Richiesta API non riuscita.") if isinstance(payload, dict) else str(payload)
        raise ApiClientError(message, response.status_code)

    return payload


def get_health() -> dict[str, Any]:
    payload = request_json("GET", "/api/health")
    return payload if isinstance(payload, dict) else {}


def list_events(
    limit: int = 10,
    city: str | None = None,
    artist: str | None = None,
    genre: str | None = None,
    date_from: str | None = None,
    date_to: str | None = None,
) -> list[dict[str, Any]]:
    params: dict[str, Any] = {"limit": limit}
    if city:
        params["city"] = city
    if artist:
        params["artist"] = artist
    if genre:
        params["genre"] = genre
    if date_from:
        params["date_from"] = date_from
    if date_to:
        params["date_to"] = date_to

    payload = request_json("GET", "/api/events", params=params)
    return payload if isinstance(payload, list) else []


def list_event_genres() -> list[dict[str, Any]]:
    payload = request_json("GET", "/api/events/genres")
    return payload if isinstance(payload, list) else []


def get_event_details(event_id: str) -> dict[str, Any]:
    payload = request_json("GET", f"/api/events/{event_id}")
    return payload if isinstance(payload, dict) else {}


def list_nearby_venues(
    longitude: float,
    latitude: float,
    max_distance: int = 5000,
    limit: int = 10,
) -> list[dict[str, Any]]:
    params = {
        "lng": longitude,
        "lat": latitude,
        "max_distance": max_distance,
        "limit": limit,
    }
    payload = request_json("GET", "/api/venues/nearby", params=params)
    return payload if isinstance(payload, list) else []


def purchase_ticket(event_id: str, user_id: str, ticket_id: str, seat_info: dict[str, Any]) -> dict[str, Any]:
    payload = request_json(
        "POST",
        "/api/tickets/purchase",
        json={
            "event_id": event_id,
            "user_id": user_id,
            "ticket_id": ticket_id,
            "seat_info": seat_info,
        },
    )
    return payload if isinstance(payload, dict) else {}


def get_ticket_details(ticket_id: str) -> dict[str, Any]:
    payload = request_json("GET", f"/api/tickets/{ticket_id}")
    return payload if isinstance(payload, dict) else {}


def list_user_tickets(user_id: str, limit: int = 10) -> list[dict[str, Any]]:
    payload = request_json("GET", f"/api/users/{user_id}/tickets", params={"limit": limit})
    return payload if isinstance(payload, list) else []


def update_event_status(event_id: str, admin_user_id: str, status: str) -> dict[str, Any]:
    payload = request_json(
        "PATCH",
        f"/api/admin/events/{event_id}/status",
        json={
            "admin_user_id": admin_user_id,
            "status": status,
        },
    )
    return payload if isinstance(payload, dict) else {}


def update_event_poster(event_id: str, poster_url: str | None) -> dict[str, Any]:
    payload = request_json(
        "PATCH",
        f"/api/events/{event_id}/poster",
        json={"poster_url": poster_url},
    )
    return payload if isinstance(payload, dict) else {}


def get_user_stats(user_id: str) -> dict[str, Any]:
    payload = request_json("GET", f"/api/users/{user_id}/stats")
    return payload if isinstance(payload, dict) else {}


def get_admin_sales_stats(admin_user_id: str) -> dict[str, Any]:
    payload = request_json("GET", "/api/admin/stats/sales", params={"admin_user_id": admin_user_id})
    return payload if isinstance(payload, dict) else {}


def list_user_notifications(user_id: str) -> dict[str, Any]:
    payload = request_json("GET", f"/api/users/{user_id}/notifications")
    return payload if isinstance(payload, dict) else {"notifications": [], "unread_count": 0}


def mark_notification_read(user_id: str, notification_id: str) -> dict[str, Any]:
    payload = request_json("PATCH", f"/api/users/{user_id}/notifications/{notification_id}/read")
    return payload if isinstance(payload, dict) else {}


def delete_admin_event(event_id: str, admin_user_id: str) -> dict[str, Any]:
    payload = request_json("DELETE", f"/api/admin/events/{event_id}", params={"admin_user_id": admin_user_id})
    return payload if isinstance(payload, dict) else {}


def list_users(limit: int = 10) -> list[dict[str, Any]]:
    payload = request_json("GET", "/api/users", params={"limit": limit})
    return payload if isinstance(payload, list) else []


def add_favorite(user_id: str, event_id: str) -> dict[str, Any]:
    payload = request_json("POST", f"/api/users/{user_id}/favorites/{event_id}")
    return payload if isinstance(payload, dict) else {}


def remove_favorite(user_id: str, event_id: str) -> dict[str, Any]:
    payload = request_json("DELETE", f"/api/users/{user_id}/favorites/{event_id}")
    return payload if isinstance(payload, dict) else {}


def list_user_favorites(user_id: str, limit: int = 50) -> list[dict[str, Any]]:
    payload = request_json("GET", f"/api/users/{user_id}/favorites", params={"limit": limit})
    return payload if isinstance(payload, list) else []


def login_user(username: str, password_hash: str) -> dict[str, Any]:
    payload = request_json(
        "POST",
        "/api/users/login",
        json={
            "username": username,
            "password_hash": password_hash,
        },
    )
    return payload if isinstance(payload, dict) else {}


def register_user(user_id: str, username: str, email: str, password_hash: str, role: str = "user") -> dict[str, Any]:
    payload = request_json(
        "POST",
        "/api/users",
        json={
            "_id": user_id,
            "username": username,
            "email": email,
            "password_hash": password_hash,
            "role": role,
        },
    )
    return payload if isinstance(payload, dict) else {}

