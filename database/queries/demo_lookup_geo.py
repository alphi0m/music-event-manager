from pprint import pprint

from database.config import DB_NAME, get_client
from database.queries.event_queries import (
    count_events_by_genre,
    find_events_by_city,
    find_events_with_details,
)
from database.queries.geo_queries import find_nearby_venues


def main() -> None:
    client = get_client()
    db = client[DB_NAME]

    print("\nEvents with artists and venue:")
    pprint(list(find_events_with_details(db, limit=3)))

    print("\nEvents by city:")
    pprint(list(find_events_by_city(db, "Milano", limit=5)))

    print("\nNearby venues:")
    pprint(list(find_nearby_venues(db, longitude=9.19, latitude=45.46, max_distance_meters=50000)))

    print("\nGenre distribution:")
    pprint(list(count_events_by_genre(db)))


if __name__ == "__main__":
    main()
