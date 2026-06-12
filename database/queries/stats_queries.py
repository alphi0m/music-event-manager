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
            - status_distribution: list of {"status": str, "count": int}
            - monthly_sales: list of {"month": str, "tickets_sold": int, "revenue": float}
            - avg_ticket_price: float
            - top_genres: list of {"genre": str, "tickets_sold": int, "revenue": float}
    """
    # 1. Sales by Event (aggregates on Events to include 0-sales events)
    events_pipeline = [
        {
            "$lookup": {
                "from": "Tickets",
                "let": {"eid": "$_id"},
                "pipeline": [
                    {
                        "$match": {
                            "$expr": {
                                "$and": [
                                    {"$eq": ["$event_id", "$$eid"]},
                                    {"$ne": ["$status", "cancelled"]}
                                ]
                            }
                        }
                    }
                ],
                "as": "tickets"
            }
        },
        {
            "$project": {
                "_id": 0,
                "event_id": "$_id",
                "title": "$title",
                "total_tickets": "$total_tickets",
                "tickets_sold": {"$size": "$tickets"},
                "revenue": {"$sum": "$tickets.price.amount"}
            }
        },
        {"$sort": {"tickets_sold": -1, "title": 1}},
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

    # 4. Event Status Distribution
    status_pipeline = [
        {"$group": {"_id": "$status", "count": {"$sum": 1}}},
        {"$project": {"_id": 0, "status": "$_id", "count": 1}},
        {"$sort": {"count": -1}},
    ]

    # 5. Monthly Sales Trend
    monthly_pipeline = [
        {"$match": {"status": {"$ne": "cancelled"}}},
        {
            "$group": {
                "_id": {"$dateToString": {"format": "%Y-%m", "date": "$purchased_at"}},
                "tickets_sold": {"$sum": 1},
                "revenue": {"$sum": "$price.amount"},
            }
        },
        {"$project": {"_id": 0, "month": "$_id", "tickets_sold": 1, "revenue": 1}},
        {"$sort": {"month": 1}},
    ]

    # 6. Average Ticket Price
    avg_price_pipeline = [
        {"$match": {"status": {"$ne": "cancelled"}}},
        {"$group": {"_id": None, "avg_price": {"$avg": "$price.amount"}}},
    ]

    # 7. Top Genres by Sales
    genres_pipeline = [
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
        {"$match": {"event.genre": {"$ne": None}}},
        {
            "$group": {
                "_id": "$event.genre",
                "tickets_sold": {"$sum": 1},
                "revenue": {"$sum": "$price.amount"},
            }
        },
        {
            "$project": {
                "_id": 0,
                "genre": "$_id",
                "tickets_sold": 1,
                "revenue": 1,
            }
        },
        {"$sort": {"tickets_sold": -1}},
    ]

    try:
        events = list(db.Events.aggregate(events_pipeline))
        venues = list(db.Tickets.aggregate(venues_pipeline))
        artists = list(db.Tickets.aggregate(artists_pipeline))
        status_dist = list(db.Events.aggregate(status_pipeline))
        monthly_sales = list(db.Tickets.aggregate(monthly_pipeline))
        avg_result = list(db.Tickets.aggregate(avg_price_pipeline))
        avg_price = avg_result[0]["avg_price"] if avg_result else 0.0
        top_genres = list(db.Tickets.aggregate(genres_pipeline))
    except Exception:
        events = []
        venues = []
        artists = []
        status_dist = []
        monthly_sales = []
        avg_price = 0.0
        top_genres = []

    return {
        "events": events,
        "venues": venues,
        "artists": artists,
        "status_distribution": status_dist,
        "monthly_sales": monthly_sales,
        "avg_ticket_price": round(avg_price, 2),
        "top_genres": top_genres,
    }

