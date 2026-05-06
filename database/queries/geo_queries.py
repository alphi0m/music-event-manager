def find_nearby_venues(
    db,
    longitude: float,
    latitude: float,
    max_distance_meters: int = 5000,
    limit: int = 10,
):
    return db.Venues.find(
        {
            "location": {
                "$near": {
                    "$geometry": {
                        "type": "Point",
                        "coordinates": [longitude, latitude],
                    },
                    "$maxDistance": max_distance_meters,
                }
            }
        },
        {"name": 1, "address": 1, "capacity": 1, "location": 1},
    ).limit(limit)
