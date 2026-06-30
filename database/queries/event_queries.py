def find_events_with_details(db, limit: int = 10):
    return db.Events.aggregate(
        [
            {"$sort": {"date": 1}},
            {"$limit": limit},
            {
                "$project": {
                    "title": 1,
                    "date": 1,
                    "status": 1,
                    "available_tickets": 1,
                    "images": 1,
                    "poster_url": 1,
                    "artists.name": 1,
                    "venue.name": 1,
                    "venue.address.city": 1,
                }
            },
        ]
    )


def find_event_details_by_id(db, event_id: str):
    results = db.Events.aggregate(
        [
            {"$match": {"_id": event_id}},
            {
                "$lookup": {
                    "from": "Artists",
                    "localField": "artist_ids",
                    "foreignField": "_id",
                    "as": "artists",
                }
            },
            {
                "$lookup": {
                    "from": "Venues",
                    "localField": "venue_id",
                    "foreignField": "_id",
                    "as": "venue",
                }
            },
            {"$unwind": {"path": "$venue", "preserveNullAndEmptyArrays": True}},
            {
                "$project": {
                    "title": 1,
                    "date": 1,
                    "status": 1,
                    "available_tickets": 1,
                    "total_tickets": 1,
                    "price_tiers": 1,
                    "genre": 1,
                    "sub_genre": 1,
                    "images": 1,
                    "poster_url": 1,
                    "external_links": 1,
                    "artists.name": 1,
                    "artists.genres": 1,
                    "artists.images": 1,
                    "venue.name": 1,
                    "venue.address": 1,
                    "venue.location": 1,
                }
            },
        ]
    )
    return next(results, None)


def find_events_by_city(db, city: str, limit: int = 10):
    return db.Events.aggregate(
        [
            {"$match": {"venue.address.city": {"$regex": f"^{city}$", "$options": "i"}}},
            {"$sort": {"date": 1}},
            {"$limit": limit},
            {"$project": {"title": 1, "date": 1, "status": 1, "available_tickets": 1, "images": 1, "poster_url": 1, "venue.name": 1, "venue.address.city": 1}},
        ]
    )


def search_events(
    db,
    artist: str | None = None,
    genre: str | None = None,
    date_from: str | None = None,
    date_to: str | None = None,
    city: str | None = None,
    limit: int = 10,
):
    """Search events with optional filters combined dynamically.

    Filters:
        artist: partial match (case-insensitive regex) on denormalized artist name
        genre: exact match (case-insensitive) on event genre field
        date_from / date_to: ISO date strings for date range filtering
        city: partial match (case-insensitive regex) on denormalized venue city
    """
    from datetime import datetime, time, timezone

    pipeline: list[dict] = []

    # Match all fields directly on the Events collection
    match_criteria: dict = {}
    if genre:
        match_criteria["genre"] = {"$regex": f"^{genre}$", "$options": "i"}
    if date_from or date_to:
        date_filter: dict = {}
        if date_from:
            date_filter["$gte"] = datetime.fromisoformat(date_from).replace(tzinfo=timezone.utc)
        if date_to:
            parsed_to = datetime.fromisoformat(date_to)
            if parsed_to.time() == time.min:
                parsed_to = datetime.combine(parsed_to.date(), time.max)
            date_filter["$lte"] = parsed_to.replace(tzinfo=timezone.utc)
        match_criteria["date"] = date_filter
    else:
        # Default: only show upcoming events
        match_criteria["date"] = {"$gte": datetime.now(timezone.utc)}
    if artist:
        match_criteria["artists.name"] = {"$regex": artist, "$options": "i"}
    if city:
        match_criteria["venue.address.city"] = {"$regex": f"^{city}$", "$options": "i"}

    if match_criteria:
        pipeline.append({"$match": match_criteria})

    # Sort, limit, project directly from Events
    pipeline.extend(
        [
            {"$sort": {"date": 1}},
            {"$limit": limit},
            {
                "$project": {
                    "title": 1,
                    "date": 1,
                    "status": 1,
                    "genre": 1,
                    "available_tickets": 1,
                    "images": 1,
                    "poster_url": 1,
                    "artists.name": 1,
                    "venue.name": 1,
                    "venue.address.city": 1,
                }
            },
        ]
    )

    return db.Events.aggregate(pipeline)


def count_events_by_genre(db):
    return db.Events.aggregate(
        [
            {"$group": {"_id": "$genre", "events": {"$sum": 1}}},
            {"$sort": {"events": -1}},
        ]
    )
