import json
from datetime import datetime, time, timezone
from pathlib import Path

from pymongo import ReplaceOne

from database.config import DATASET_DIR, DB_NAME, get_client
from database.utils.password import hash_password


def main() -> None:
    client = get_client()
    db = client[DB_NAME]

    artists = [map_artist(item) for item in read_json(DATASET_DIR / "artists.json")]
    venues = [map_venue(item) for item in read_json(DATASET_DIR / "venues.json")]

    artist_dict = {a["_id"]: a for a in artists}
    venue_dict = {v["_id"]: v for v in venues}

    events = [map_event(item, artist_dict, venue_dict) for item in read_json(DATASET_DIR / "events.json")]
    users = build_demo_users(events)
    tickets = build_demo_tickets(events, users)

    # Clear existing documents to ensure no old data remains
    db.Artists.delete_many({})
    db.Venues.delete_many({})
    db.Events.delete_many({})
    db.Users.delete_many({})
    db.Tickets.delete_many({})

    upsert_many(db.Artists, artists)
    upsert_many(db.Venues, venues)
    upsert_many(db.Events, events)
    upsert_many(db.Users, users)
    upsert_many(db.Tickets, tickets)

    print(f"Seed completed on database '{DB_NAME}'.")
    print(f"Artists: {len(artists)}")
    print(f"Venues: {len(venues)}")
    print(f"Events: {len(events)}")
    print(f"Users: {len(users)}")
    print(f"Tickets: {len(tickets)}")


def read_json(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as file:
        return json.load(file)


def upsert_many(collection, documents: list[dict]) -> None:
    if not documents:
        return

    operations = [
        ReplaceOne({"_id": document["_id"]}, document, upsert=True)
        for document in documents
    ]
    collection.bulk_write(operations, ordered=False)


def map_artist(item: dict) -> dict:
    genres = unique_non_empty([item.get("genre"), item.get("sub_genre")])

    return {
        "_id": item["_id"],
        "name": item["name"],
        "genres": genres,
        "bio": None,
        "country": None,
        "social_links": {
            "ticketmaster": item.get("ticketmaster_url"),
        },
        "images": item.get("images", []),
        "source": item.get("source", "ticketmaster"),
    }


def map_venue(item: dict) -> dict:
    return {
        "_id": item["_id"],
        "name": item["name"],
        "address": {
            "line1": item.get("address"),
            "city": item.get("city"),
            "country": item.get("country"),
            "country_code": item.get("country_code"),
            "postal_code": item.get("postal_code"),
        },
        "capacity": estimate_capacity(item["_id"]),
        "location": item.get("location"),
        "facilities": [],
        "social_links": {
            "ticketmaster": item.get("ticketmaster_url"),
        },
        "source": item.get("source", "ticketmaster"),
    }


def map_event(item: dict, artist_dict: dict, venue_dict: dict) -> dict:
    price = item.get("price") or {}
    min_price = price.get("min") or 25
    max_price = price.get("max") or max(min_price, 80)
    currency = price.get("currency") or "EUR"
    total_tickets = estimate_total_tickets(item["_id"])
    images = item.get("images", [])

    # Denormalized artists details
    event_artists = []
    for a_id in item.get("artist_ids", []):
        if a_id in artist_dict:
            event_artists.append({
                "name": artist_dict[a_id]["name"]
            })

    # Denormalized venue details
    event_venue = None
    v_id = item.get("venue_id")
    if v_id in venue_dict:
        v_doc = venue_dict[v_id]
        event_venue = {
            "name": v_doc["name"],
            "address": {
                "city": v_doc["address"]["city"]
            }
        }

    return {
        "_id": item["_id"],
        "title": item["name"],
        "artist_ids": item.get("artist_ids", []),
        "venue_id": item.get("venue_id"),
        "date": parse_event_datetime(item.get("date"), item.get("time")),
        "status": normalize_status(item.get("status")),
        "poster_url": pick_poster_url(images),
        "price_tiers": {
            "standard": {
                "min": float(min_price),
                "max": float(max_price),
                "currency": currency,
            }
        },
        "setlist": [],
        "genre": item.get("genre"),
        "sub_genre": item.get("sub_genre"),
        "images": images,
        "total_tickets": total_tickets,
        "available_tickets": total_tickets,
        "source": item.get("source", "ticketmaster"),
        "external_links": {
            "ticketmaster": item.get("ticketmaster_url"),
        },
        "artists": event_artists,
        "venue": event_venue,
    }


def pick_poster_url(images: list[dict]) -> str | None:
    """Select the best image URL to use as event poster.

    Prefers 16:9 ratio images with the largest width, then falls back
    to any image with the largest width.
    """
    if not images:
        return None

    best_16_9 = sorted(
        [img for img in images if isinstance(img, dict) and img.get("ratio") == "16_9"],
        key=lambda img: img.get("width", 0),
        reverse=True,
    )
    if best_16_9:
        return best_16_9[0].get("url")

    best_any = sorted(
        [img for img in images if isinstance(img, dict) and img.get("url")],
        key=lambda img: img.get("width", 0),
        reverse=True,
    )
    return best_any[0].get("url") if best_any else None


def parse_event_datetime(local_date: str | None, local_time: str | None) -> datetime:
    if not local_date:
        return datetime.now(timezone.utc)

    parsed_date = datetime.strptime(local_date, "%Y-%m-%d").date()
    parsed_time = time.min

    if local_time:
        parsed_time = datetime.strptime(local_time, "%H:%M:%S").time()

    return datetime.combine(parsed_date, parsed_time, tzinfo=timezone.utc)


def normalize_status(status: str | None) -> str:
    if status in {"onsale", "offsale", "cancelled", "postponed", "rescheduled"}:
        return status
    return "onsale"


def build_demo_users(events: list[dict]) -> list[dict]:
    favorite_ids = [event["_id"] for event in events[:3]]
    demo_password_hash = hash_password("password123")

    return [
        {
            "_id": "user_demo_001",
            "username": "alfio",
            "email": "alfio@example.com",
            "password_hash": demo_password_hash,
            "role": "admin",
            "favorites": favorite_ids[:2],
        },
        {
            "_id": "user_demo_002",
            "username": "andrea",
            "email": "andrea@example.com",
            "password_hash": demo_password_hash,
            "role": "user",
            "favorites": favorite_ids[1:],
        },
        {
            "_id": "user_demo_003",
            "username": "matteo_demo",
            "email": "matteo_demo@example.com",
            "password_hash": demo_password_hash,
            "role": "user",
            "favorites": favorite_ids[:1],
        },
    ]


def build_demo_tickets(events: list[dict], users: list[dict]) -> list[dict]:
    tickets = []

    for index, event in enumerate(events[:4]):
        user = users[index % len(users)]
        tier = event["price_tiers"]["standard"]
        tickets.append(
            {
                "_id": f"ticket_demo_{index + 1:03d}",
                "event_id": event["_id"],
                "user_id": user["_id"],
                "seat_info": {
                    "section": "A",
                    "row": str(index + 1),
                    "seat": str(10 + index),
                },
                "price": {
                    "amount": tier["min"],
                    "currency": tier["currency"],
                },
                "status": "paid",
                "purchased_at": datetime.now(timezone.utc),
            }
        )

    return tickets


def estimate_capacity(identifier: str) -> int:
    return 500 + stable_number(identifier, 45000)


def estimate_total_tickets(identifier: str) -> int:
    return 100 + stable_number(identifier, 5000)


def stable_number(value: str, modulo: int) -> int:
    return sum(ord(char) for char in value) % modulo


def unique_non_empty(values: list[str | None]) -> list[str]:
    return list(dict.fromkeys(value for value in values if value))


if __name__ == "__main__":
    main()
