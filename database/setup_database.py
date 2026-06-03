from pymongo import ASCENDING, GEOSPHERE
from pymongo.errors import CollectionInvalid, OperationFailure

from database.config import DB_NAME, get_client


COLLECTIONS = {
    "Artists": {
        "$jsonSchema": {
            "bsonType": "object",
            "required": ["_id", "name"],
            "properties": {
                "_id": {"bsonType": "string"},
                "name": {"bsonType": "string"},
                "genres": {"bsonType": "array", "items": {"bsonType": "string"}},
                "bio": {"bsonType": ["string", "null"]},
                "country": {"bsonType": ["string", "null"]},
                "social_links": {"bsonType": "object"},
            },
        }
    },
    "Venues": {
        "$jsonSchema": {
            "bsonType": "object",
            "required": ["_id", "name"],
            "properties": {
                "_id": {"bsonType": "string"},
                "name": {"bsonType": "string"},
                "address": {"bsonType": "object"},
                "capacity": {"bsonType": ["int", "long", "null"]},
                "location": {
                    "bsonType": ["object", "null"],
                    "properties": {
                        "type": {"enum": ["Point"]},
                        "coordinates": {
                            "bsonType": "array",
                            "minItems": 2,
                            "maxItems": 2,
                        },
                    },
                },
                "facilities": {"bsonType": "array", "items": {"bsonType": "string"}},
            },
        }
    },
    "Events": {
        "$jsonSchema": {
            "bsonType": "object",
            "required": ["_id", "title", "artist_ids", "venue_id", "date", "status"],
            "properties": {
                "_id": {"bsonType": "string"},
                "title": {"bsonType": "string"},
                "artist_ids": {"bsonType": "array", "items": {"bsonType": "string"}},
                "venue_id": {"bsonType": ["string", "null"]},
                "date": {"bsonType": "date"},
                "status": {"bsonType": "string"},
                "poster_url": {"bsonType": ["string", "null"]},
                "price_tiers": {"bsonType": "object"},
                "setlist": {"bsonType": "array", "items": {"bsonType": "string"}},
                "total_tickets": {"bsonType": ["int", "long"]},
                "available_tickets": {"bsonType": ["int", "long"]},
                "artists": {
                    "bsonType": "array",
                    "items": {
                        "bsonType": "object",
                        "required": ["name"],
                        "properties": {
                            "name": {"bsonType": "string"}
                        }
                    }
                },
                "venue": {
                    "bsonType": ["object", "null"],
                    "properties": {
                        "name": {"bsonType": "string"},
                        "address": {
                            "bsonType": "object",
                            "properties": {
                                "city": {"bsonType": "string"}
                            }
                        }
                    }
                }
            },
        }
    },
    "Users": {
        "$jsonSchema": {
            "bsonType": "object",
            "required": ["_id", "username", "email", "password_hash", "role"],
            "properties": {
                "_id": {"bsonType": "string"},
                "username": {"bsonType": "string"},
                "email": {"bsonType": "string"},
                "password_hash": {"bsonType": "string"},
                "role": {"enum": ["user", "admin"]},
                "favorites": {"bsonType": "array", "items": {"bsonType": "string"}},
            },
        }
    },
    "Tickets": {
        "$jsonSchema": {
            "bsonType": "object",
            "required": ["_id", "event_id", "user_id", "seat_info", "price", "status", "purchased_at"],
            "properties": {
                "_id": {"bsonType": "string"},
                "event_id": {"bsonType": "string"},
                "user_id": {"bsonType": "string"},
                "seat_info": {"bsonType": "object"},
                "price": {"bsonType": "object"},
                "status": {"enum": ["reserved", "paid", "cancelled"]},
                "purchased_at": {"bsonType": "date"},
            },
        }
    },
    "Notifications": {
        "$jsonSchema": {
            "bsonType": "object",
            "required": ["_id", "user_id", "event_id", "message", "type", "read", "created_at"],
            "properties": {
                "_id": {"bsonType": "string"},
                "user_id": {"bsonType": "string"},
                "event_id": {"bsonType": "string"},
                "message": {"bsonType": "string"},
                "type": {"bsonType": "string"},
                "read": {"bsonType": "bool"},
                "created_at": {"bsonType": "date"},
            },
        }
    },
}


def main() -> None:
    client = get_client()
    db = client[DB_NAME]

    for collection_name, validator in COLLECTIONS.items():
        ensure_collection(db, collection_name, validator)

    create_indexes(db)
    print(f"Database '{DB_NAME}' configured.")


def ensure_collection(db, collection_name: str, validator: dict) -> None:
    try:
        db.create_collection(collection_name, validator=validator, validationLevel="moderate")
        print(f"Created collection {collection_name}")
    except CollectionInvalid:
        db.command(
            "collMod",
            collection_name,
            validator=validator,
            validationLevel="moderate",
        )
        print(f"Updated validator for {collection_name}")


def create_indexes(db) -> None:
    db.Artists.create_index([("name", ASCENDING)], name="idx_artists_name")

    db.Venues.create_index([("location", GEOSPHERE)], name="idx_venues_location_2dsphere")
    db.Venues.create_index([("address.city", ASCENDING)], name="idx_venues_city")

    db.Events.create_index([("date", ASCENDING), ("status", ASCENDING)], name="idx_events_date_status")
    db.Events.create_index([("artist_ids", ASCENDING)], name="idx_events_artist_ids")
    db.Events.create_index([("venue_id", ASCENDING)], name="idx_events_venue_id")
    db.Events.create_index([("artists.name", ASCENDING)], name="idx_events_artists_name")
    db.Events.create_index([("venue.address.city", ASCENDING)], name="idx_events_venue_city")

    db.Users.create_index([("username", ASCENDING)], unique=True, name="ux_users_username")
    db.Users.create_index([("email", ASCENDING)], unique=True, name="ux_users_email")

    db.Tickets.create_index([("event_id", ASCENDING), ("status", ASCENDING)], name="idx_tickets_event_status")
    db.Tickets.create_index([("user_id", ASCENDING), ("purchased_at", ASCENDING)], name="idx_tickets_user_date")

    db.Notifications.create_index([("user_id", ASCENDING), ("read", ASCENDING)], name="idx_notifications_user_read")

    try:
        db.command("ping")
    except OperationFailure as error:
        raise RuntimeError("MongoDB connection failed") from error

    print("Indexes configured.")


if __name__ == "__main__":
    main()
