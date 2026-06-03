from pymongo.database import Database


def get_user_stats(db: Database, user_id: str) -> dict:
    """Calculate music profile statistics for a specific user.

    Returns:
        A dict containing:
            - genres: list of {"genre": str, "count": int}
            - artists: list of {"name": str, "count": int}
    """
    # 1. Pipeline for Favorite Genres
    genres_pipeline = [
        {"$match": {"user_id": user_id, "status": {"$ne": "cancelled"}}},
        {
            "$lookup": {
                "from": "Events",
                "localField": "event_id",
                "foreignField": "_id",
                "as": "event",
            }
        },
        {"$unwind": "$event"},
        {"$group": {"_id": "$event.genre", "count": {"$sum": 1}}},
        {"$match": {"_id": {"$ne": None}}},
        {"$sort": {"count": -1}},
        {"$project": {"_id": 0, "genre": "$_id", "count": 1}},
    ]

    # 2. Pipeline for Favorite Artists
    artists_pipeline = [
        {"$match": {"user_id": user_id, "status": {"$ne": "cancelled"}}},
        {
            "$lookup": {
                "from": "Events",
                "localField": "event_id",
                "foreignField": "_id",
                "as": "event",
            }
        },
        {"$unwind": "$event"},
        {"$unwind": "$event.artists"},
        {"$group": {"_id": "$event.artists.name", "count": {"$sum": 1}}},
        {"$match": {"_id": {"$ne": None}}},
        {"$sort": {"count": -1}},
        {"$project": {"_id": 0, "name": "$_id", "count": 1}},
    ]

    try:
        genres = list(db.Tickets.aggregate(genres_pipeline))
        artists = list(db.Tickets.aggregate(artists_pipeline))
    except Exception:
        genres = []
        artists = []

    return {"genres": genres, "artists": artists}


def get_admin_sales_stats(db: Database) -> dict:
    """Calculate platform ticket sales statistics for Admin dashboard.

    Returns:
        A dict containing sales by:
            - events: list of {"event_id": str, "title": str, "tickets_sold": int, "revenue": float}
            - venues: list of {"venue_name": str, "city": str, "tickets_sold": int, "revenue": float}
            - artists: list of {"artist_name": str, "tickets_sold": int, "revenue": float}
    """
    # 1. Sales by Event
    events_pipeline = [
        {"$match": {"status": {"$ne": "cancelled"}}},
        {
            "$group": {
                "_id": "$event_id",
                "tickets_sold": {"$sum": 1},
                "revenue": {"$sum": "$price.amount"},
            }
        },
        {
            "$lookup": {
                "from": "Events",
                "localField": "_id",
                "foreignField": "_id",
                "as": "event",
            }
        },
        {"$unwind": "$event"},
        {
            "$project": {
                "_id": 0,
                "event_id": "$_id",
                "title": "$event.title",
                "tickets_sold": 1,
                "revenue": 1,
            }
        },
        {"$sort": {"revenue": -1}},
    ]

    # 2. Sales by Venue (exploits denormalization in Events)
    venues_pipeline = [
        {"$match": {"status": {"$ne": "cancelled"}}},
        {
            "$lookup": {
                "from": "Events",
                "localField": "event_id",
                "foreignField": "_id",
                "as": "event",
            }
        },
        {"$unwind": "$event"},
        {
            "$group": {
                "_id": "$event.venue_id",
                "venue_name": {"$first": "$event.venue.name"},
                "city": {"$first": "$event.venue.address.city"},
                "tickets_sold": {"$sum": 1},
                "revenue": {"$sum": "$price.amount"},
            }
        },
        {"$match": {"_id": {"$ne": None}}},
        {
            "$project": {
                "_id": 0,
                "venue_id": "$_id",
                "venue_name": 1,
                "city": 1,
                "tickets_sold": 1,
                "revenue": 1,
            }
        },
        {"$sort": {"revenue": -1}},
    ]

    # 3. Sales by Artist (exploits denormalization in Events)
    artists_pipeline = [
        {"$match": {"status": {"$ne": "cancelled"}}},
        {
            "$lookup": {
                "from": "Events",
                "localField": "event_id",
                "foreignField": "_id",
                "as": "event",
            }
        },
        {"$unwind": "$event"},
        {"$unwind": "$event.artists"},
        {
            "$group": {
                "_id": "$event.artists.name",
                "tickets_sold": {"$sum": 1},
                "revenue": {"$sum": "$price.amount"},
            }
        },
        {"$match": {"_id": {"$ne": None}}},
        {
            "$project": {
                "_id": 0,
                "artist_name": "$_id",
                "tickets_sold": 1,
                "revenue": 1,
            }
        },
        {"$sort": {"revenue": -1}},
    ]

    try:
        events = list(db.Tickets.aggregate(events_pipeline))
        venues = list(db.Tickets.aggregate(venues_pipeline))
        artists = list(db.Tickets.aggregate(artists_pipeline))
    except Exception:
        events = []
        venues = []
        artists = []

    return {
        "events": events,
        "venues": venues,
        "artists": artists,
    }
