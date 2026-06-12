from pymongo import ASCENDING, GEOSPHERE
from pymongo.errors import OperationFailure

from database.config import DB_NAME, get_client


def main() -> None:
    client = get_client()
    db = client[DB_NAME]
    create_indexes(db)
    print(f"Indexes configured on database '{DB_NAME}'.")


def create_indexes(db) -> None:
    db.Artists.create_index([("name", ASCENDING)], name="idx_artists_name")

    db.Venues.create_index([("location", GEOSPHERE)], name="idx_venues_location_2dsphere")
    db.Venues.create_index([("address.city", ASCENDING)], name="idx_venues_city")

    db.Events.create_index([("date", ASCENDING), ("status", ASCENDING)], name="idx_events_date_status")
    db.Events.create_index([("artist_ids", ASCENDING)], name="idx_events_artist_ids")
    db.Events.create_index([("venue_id", ASCENDING)], name="idx_events_venue_id")

    db.Users.create_index([("username", ASCENDING)], unique=True, name="ux_users_username")
    db.Users.create_index([("email", ASCENDING)], unique=True, name="ux_users_email")

    db.Tickets.create_index([("event_id", ASCENDING), ("status", ASCENDING)], name="idx_tickets_event_status")
    db.Tickets.create_index([("user_id", ASCENDING), ("purchased_at", ASCENDING)], name="idx_tickets_user_date")
    db.Tickets.create_index(
        [
            ("event_id", ASCENDING),
            ("seat_info.section", ASCENDING),
            ("seat_info.row", ASCENDING),
            ("seat_info.seat", ASCENDING),
        ],
        unique=True,
        partialFilterExpression={
            "status": "paid",
            "seat_info.seat": {"$exists": True}
        },
        name="ux_tickets_event_seat_non_cancelled"
    )

    try:
        db.command("ping")
    except OperationFailure as error:
        raise RuntimeError("MongoDB connection failed") from error


if __name__ == "__main__":
    main()
