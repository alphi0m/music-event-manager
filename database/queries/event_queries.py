def find_events_with_details(db, limit: int = 10):
    return db.Events.aggregate(
        [
            {"$sort": {"date": 1}},
            {"$limit": limit},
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
            {
                "$lookup": {
                    "from": "Venues",
                    "localField": "venue_id",
                    "foreignField": "_id",
                    "as": "venue",
                }
            },
            {"$unwind": "$venue"},
            {"$match": {"venue.address.city": {"$regex": f"^{city}$", "$options": "i"}}},
            {"$sort": {"date": 1}},
            {"$limit": limit},
            {"$project": {"title": 1, "date": 1, "status": 1, "available_tickets": 1, "images": 1, "poster_url": 1, "venue.name": 1, "venue.address.city": 1}},
        ]
    )


def count_events_by_genre(db):
    return db.Events.aggregate(
        [
            {"$group": {"_id": "$genre", "events": {"$sum": 1}}},
            {"$sort": {"events": -1}},
        ]
    )
