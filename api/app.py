from flask import Flask, jsonify, request
from pymongo.errors import PyMongoError

from api.serialization import serialize_document
from database.config import DB_NAME, get_database
from database.queries.event_queries import (
    count_events_by_genre,
    find_event_details_by_id,
    find_events_by_city,
    find_events_with_details,
)
from database.queries.geo_queries import find_nearby_venues


DEFAULT_LIMIT = 10
MAX_LIMIT = 50
DEFAULT_MAX_DISTANCE_METERS = 5000
MAX_DISTANCE_METERS = 100000


def create_app() -> Flask:
    app = Flask(__name__)

    def parse_limit():
        raw_limit = request.args.get("limit", str(DEFAULT_LIMIT))

        try:
            limit = int(raw_limit)
        except ValueError:
            return None, (jsonify({"error": "Query parameter 'limit' must be an integer."}), 400)

        if limit < 1 or limit > MAX_LIMIT:
            return None, (
                jsonify({"error": f"Query parameter 'limit' must be between 1 and {MAX_LIMIT}."}),
                400,
            )

        return limit, None

    def parse_required_float(name: str):
        raw_value = request.args.get(name)

        if raw_value is None:
            return None, (jsonify({"error": f"Missing required query parameter '{name}'."}), 400)

        try:
            return float(raw_value), None
        except ValueError:
            return None, (jsonify({"error": f"Query parameter '{name}' must be a number."}), 400)

    def parse_max_distance():
        raw_distance = request.args.get("max_distance", str(DEFAULT_MAX_DISTANCE_METERS))

        try:
            distance = int(raw_distance)
        except ValueError:
            return None, (jsonify({"error": "Query parameter 'max_distance' must be an integer."}), 400)

        if distance < 1 or distance > MAX_DISTANCE_METERS:
            return None, (
                jsonify(
                    {
                        "error": (
                            "Query parameter 'max_distance' must be between "
                            f"1 and {MAX_DISTANCE_METERS} meters."
                        )
                    }
                ),
                400,
            )

        return distance, None

    @app.get("/api/health")
    def healthcheck():
        mongo_status = "connected"

        try:
            get_database().command("ping")
        except PyMongoError as error:
            mongo_status = "unavailable"
            return (
                jsonify(
                    {
                        "status": "degraded",
                        "database": {
                            "name": DB_NAME,
                            "status": mongo_status,
                            "error": str(error),
                        },
                    }
                ),
                503,
            )

        return jsonify(
            {
                "status": "ok",
                "database": {
                    "name": DB_NAME,
                    "status": mongo_status,
                },
            }
        )

    @app.get("/api/events")
    def list_events():
        limit, error_response = parse_limit()
        if error_response:
            return error_response

        city = request.args.get("city")

        try:
            db = get_database()
            if city:
                events = find_events_by_city(db, city, limit=limit)
            else:
                events = find_events_with_details(db, limit=limit)

            return jsonify(serialize_document(list(events)))
        except PyMongoError as error:
            return jsonify({"error": "Database query failed.", "details": str(error)}), 503

    @app.get("/api/events/genres")
    def list_event_genres():
        try:
            genres = count_events_by_genre(get_database())
            return jsonify(serialize_document(list(genres)))
        except PyMongoError as error:
            return jsonify({"error": "Database query failed.", "details": str(error)}), 503

    @app.get("/api/events/<event_id>")
    def get_event_details(event_id: str):
        try:
            event = find_event_details_by_id(get_database(), event_id)
        except PyMongoError as error:
            return jsonify({"error": "Database query failed.", "details": str(error)}), 503

        if event is None:
            return jsonify({"error": "Event not found."}), 404

        return jsonify(serialize_document(event))

    @app.get("/api/venues/nearby")
    def list_nearby_venues():
        longitude, error_response = parse_required_float("lng")
        if error_response:
            return error_response

        latitude, error_response = parse_required_float("lat")
        if error_response:
            return error_response

        if longitude < -180 or longitude > 180:
            return jsonify({"error": "Query parameter 'lng' must be between -180 and 180."}), 400

        if latitude < -90 or latitude > 90:
            return jsonify({"error": "Query parameter 'lat' must be between -90 and 90."}), 400

        max_distance, error_response = parse_max_distance()
        if error_response:
            return error_response

        limit, error_response = parse_limit()
        if error_response:
            return error_response

        try:
            venues = find_nearby_venues(
                get_database(),
                longitude=longitude,
                latitude=latitude,
                max_distance_meters=max_distance,
                limit=limit,
            )
            return jsonify(serialize_document(list(venues)))
        except PyMongoError as error:
            return jsonify({"error": "Database query failed.", "details": str(error)}), 503

    @app.errorhandler(404)
    def not_found(_error):
        return jsonify({"error": "Resource not found."}), 404

    @app.errorhandler(500)
    def internal_error(_error):
        return jsonify({"error": "Internal server error."}), 500

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
