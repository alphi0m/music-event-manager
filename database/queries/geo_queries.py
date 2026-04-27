def find_nearby_venues(db, longitude: float, latitude: float, max_distance_meters: int = 5000):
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
        {"name": 1, "address.city": 1, "location": 1},
    ).limit(10)
