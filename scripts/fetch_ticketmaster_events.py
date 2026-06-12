import argparse
import json
import os
from pathlib import Path

import requests
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[1]
API_BASE_URL = "https://app.ticketmaster.com/discovery/v2/events.json"


def main() -> None:
    load_dotenv(PROJECT_ROOT / ".env")
    args = parse_args()
    api_key = os.getenv("TICKETMASTER_API_KEY")

    if not api_key:
        raise RuntimeError("Missing TICKETMASTER_API_KEY in .env")

    raw_events = fetch_events(
        api_key=api_key,
        country=args.country,
        keyword=args.keyword,
        pages=args.pages,
        size=args.size,
    )
    normalized = normalize_events(raw_events)

    output_dir = PROJECT_ROOT / args.output
    output_dir.mkdir(parents=True, exist_ok=True)

    write_json(output_dir / "ticketmaster_raw_events.json", raw_events)
    write_json(output_dir / "artists.json", normalized["artists"])
    write_json(output_dir / "venues.json", normalized["venues"])
    write_json(output_dir / "events.json", normalized["events"])

    print("Done.")
    print(f"Raw events: {len(raw_events)}")
    print(f"Artists: {len(normalized['artists'])}")
    print(f"Venues: {len(normalized['venues'])}")
    print(f"Events: {len(normalized['events'])}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Fetch music events from Ticketmaster.")
    parser.add_argument("--country", default="IT", help="Country code, e.g. IT, US, GB")
    parser.add_argument("--keyword", default=None, help="Optional search keyword")
    parser.add_argument("--pages", type=int, default=2, help="Number of API pages to download")
    parser.add_argument("--size", type=int, default=50, help="Events per page, max 200")
    parser.add_argument("--output", default="dataset", help="Output directory")
    return parser.parse_args()


def fetch_events(api_key: str, country: str, keyword: str | None, pages: int, size: int) -> list[dict]:
    events = []

    for page in range(pages):
        print(f"Fetching page {page + 1}/{pages}...")
        response = requests.get(
            API_BASE_URL,
            params={
                "apikey": api_key,
                "classificationName": "music",
                "countryCode": country,
                "keyword": keyword,
                "page": page,
                "size": size,
                "sort": "date,asc",
            },
            timeout=20,
        )
        response.raise_for_status()

        page_events = response.json().get("_embedded", {}).get("events", [])
        events.extend(page_events)

        if len(page_events) < size:
            break

    return events


def normalize_events(ticketmaster_events: list[dict]) -> dict[str, list[dict]]:
    artists_by_id = {}
    venues_by_id = {}
    events_by_id = {}

    for event in ticketmaster_events:
        artist_ids = []

        for attraction in event.get("_embedded", {}).get("attractions", []):
            artist = map_artist(attraction)

            if artist:
                artists_by_id[artist["_id"]] = artist
                artist_ids.append(artist["_id"])

        venue = map_venue(first(event.get("_embedded", {}).get("venues", [])))

        if venue:
            venues_by_id[venue["_id"]] = venue

        mapped_event = map_event(event, artist_ids, venue["_id"] if venue else None)

        if mapped_event:
            events_by_id[mapped_event["_id"]] = mapped_event

    return {
        "artists": list(artists_by_id.values()),
        "venues": list(venues_by_id.values()),
        "events": list(events_by_id.values()),
    }


def map_artist(attraction: dict | None) -> dict | None:
    if not attraction or not attraction.get("id"):
        return None

    classification = primary_classification(attraction)

    return {
        "_id": attraction["id"],
        "name": attraction.get("name"),
        "ticketmaster_url": attraction.get("url"),
        "genre": classification.get("genre", {}).get("name"),
        "sub_genre": classification.get("subGenre", {}).get("name"),
        "images": map_images(attraction.get("images", [])),
        "source": "ticketmaster",
    }


def map_venue(venue: dict | None) -> dict | None:
    if not venue or not venue.get("id"):
        return None

    longitude = parse_coordinate(venue.get("location", {}).get("longitude"))
    latitude = parse_coordinate(venue.get("location", {}).get("latitude"))
    location = None

    if longitude is not None and latitude is not None:
        location = {
            "type": "Point",
            "coordinates": [longitude, latitude],
        }

    return {
        "_id": venue["id"],
        "name": venue.get("name"),
        "city": venue.get("city", {}).get("name"),
        "country": venue.get("country", {}).get("name"),
        "country_code": venue.get("country", {}).get("countryCode"),
        "address": venue.get("address", {}).get("line1"),
        "postal_code": venue.get("postalCode"),
        "location": location,
        "ticketmaster_url": venue.get("url"),
        "source": "ticketmaster",
    }


def map_event(event: dict, artist_ids: list[str], venue_id: str | None) -> dict | None:
    if not event.get("id"):
        return None

    classification = primary_classification(event)
    price_range = first(event.get("priceRanges", []))

    return {
        "_id": event["id"],
        "name": event.get("name"),
        "date": event.get("dates", {}).get("start", {}).get("localDate"),
        "time": event.get("dates", {}).get("start", {}).get("localTime"),
        "timezone": event.get("dates", {}).get("timezone"),
        "status": event.get("dates", {}).get("status", {}).get("code"),
        "artist_ids": list(dict.fromkeys(artist_ids)),
        "venue_id": venue_id,
        "genre": classification.get("genre", {}).get("name"),
        "sub_genre": classification.get("subGenre", {}).get("name"),
        "price": map_price(price_range),
        "ticketmaster_url": event.get("url"),
        "images": map_images(event.get("images", [])),
        "source": "ticketmaster",
    }


def primary_classification(item: dict) -> dict:
    classifications = item.get("classifications", [])
    return next((classification for classification in classifications if classification.get("primary")), first(classifications) or {})


def map_price(price_range: dict | None) -> dict | None:
    if not price_range:
        return None

    return {
        "min": price_range.get("min"),
        "max": price_range.get("max"),
        "currency": price_range.get("currency"),
    }


def map_images(images: list[dict]) -> list[dict]:
    return [
        {
            "url": image.get("url"),
            "width": image.get("width"),
            "height": image.get("height"),
            "ratio": image.get("ratio"),
        }
        for image in images[:3]
    ]


def parse_coordinate(value: str | None) -> float | None:
    if value is None:
        return None
    try:
        return float(value)
    except ValueError:
        return None


def first(items: list):
    return items[0] if items else None


def write_json(path: Path, data: list[dict]) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
