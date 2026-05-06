from flask import Flask, jsonify, request
from pymongo.errors import DuplicateKeyError, PyMongoError

from api.serialization import serialize_document
from database.config import DB_NAME, get_client, get_database
from database.queries.crud_queries import (
    create_user,
    delete_user,
    delete_ticket,
    get_event,
    get_user,
    get_ticket_details,
    list_user_ticket_history,
    list_users,
    update_event_status,
    update_ticket_status,
    update_user_fields,
)
from database.queries.event_queries import (
    count_events_by_genre,
    find_event_details_by_id,
    find_events_by_city,
    find_events_with_details,
)
from database.queries.geo_queries import find_nearby_venues
from database.tickets.purchase_ticket import purchase_ticket


DEFAULT_LIMIT = 10
MAX_LIMIT = 50
DEFAULT_MAX_DISTANCE_METERS = 5000
MAX_DISTANCE_METERS = 100000
USER_ROLES = {"user", "admin"}
TICKET_STATUSES = {"reserved", "paid", "cancelled"}
EVENT_STATUSES = {"onsale", "offsale", "cancelled", "postponed", "rescheduled"}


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

    def get_json_body():
        body = request.get_json(silent=True)

        if not isinstance(body, dict):
            return None, (jsonify({"error": "Request body must be a JSON object."}), 400)

        return body, None

    def serialize_user(user: dict) -> dict:
        return serialize_document({key: value for key, value in user.items() if key != "password_hash"})

    def get_admin_user(db, admin_user_id: str):
        admin = get_user(db, admin_user_id)

        if admin is None:
            return None, (jsonify({"error": "Admin user not found."}), 404)

        if admin.get("role") != "admin":
            return None, (jsonify({"error": "Admin privileges required."}), 403)

        return admin, None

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
        assert limit is not None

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
        assert longitude is not None

        latitude, error_response = parse_required_float("lat")
        if error_response:
            return error_response
        assert latitude is not None

        if longitude < -180 or longitude > 180:
            return jsonify({"error": "Query parameter 'lng' must be between -180 and 180."}), 400

        if latitude < -90 or latitude > 90:
            return jsonify({"error": "Query parameter 'lat' must be between -90 and 90."}), 400

        max_distance, error_response = parse_max_distance()
        if error_response:
            return error_response
        assert max_distance is not None

        limit, error_response = parse_limit()
        if error_response:
            return error_response
        assert limit is not None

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

    @app.get("/api/users")
    def list_api_users():
        limit, error_response = parse_limit()
        if error_response:
            return error_response
        assert limit is not None

        try:
            users = list_users(get_database(), limit=limit)
            return jsonify(serialize_document(list(users)))
        except PyMongoError as error:
            return jsonify({"error": "Database query failed.", "details": str(error)}), 503

    @app.post("/api/users")
    def create_api_user():
        body, error_response = get_json_body()
        if error_response:
            return error_response
        assert body is not None

        required_fields = {"_id", "username", "email", "password_hash"}
        missing_fields = sorted(required_fields - body.keys())

        if missing_fields:
            return jsonify({"error": "Missing required fields.", "fields": missing_fields}), 400

        role = body.get("role", "user")
        if role not in USER_ROLES:
            return jsonify({"error": "Field 'role' must be one of: admin, user."}), 400

        try:
            user = create_user(
                get_database(),
                user_id=body["_id"],
                username=body["username"],
                email=body["email"],
                password_hash=body["password_hash"],
                role=role,
            )
            return jsonify(serialize_user(user)), 201
        except DuplicateKeyError:
            return jsonify({"error": "A user with the same username or email already exists."}), 409
        except PyMongoError as error:
            return jsonify({"error": "Database query failed.", "details": str(error)}), 503

    @app.get("/api/users/<user_id>")
    def get_api_user(user_id: str):
        try:
            user = get_user(get_database(), user_id)
        except PyMongoError as error:
            return jsonify({"error": "Database query failed.", "details": str(error)}), 503

        if user is None:
            return jsonify({"error": "User not found."}), 404

        return jsonify(serialize_user(user))

    @app.patch("/api/users/<user_id>")
    def update_api_user(user_id: str):
        body, error_response = get_json_body()
        if error_response:
            return error_response
        assert body is not None

        allowed_fields = {"username", "email", "role", "favorites"}
        updates = {key: value for key, value in body.items() if key in allowed_fields}

        if not updates:
            return jsonify({"error": "No supported fields provided."}), 400

        if "role" in updates and updates["role"] not in USER_ROLES:
            return jsonify({"error": "Field 'role' must be one of: admin, user."}), 400

        if "favorites" in updates and not isinstance(updates["favorites"], list):
            return jsonify({"error": "Field 'favorites' must be a list."}), 400

        try:
            user = update_user_fields(get_database(), user_id, updates)
        except DuplicateKeyError:
            return jsonify({"error": "A user with the same username or email already exists."}), 409
        except PyMongoError as error:
            return jsonify({"error": "Database query failed.", "details": str(error)}), 503

        if user is None:
            return jsonify({"error": "User not found."}), 404

        return jsonify(serialize_user(user))

    @app.delete("/api/users/<user_id>")
    def delete_api_user(user_id: str):
        try:
            result = delete_user(get_database(), user_id)
        except PyMongoError as error:
            return jsonify({"error": "Database query failed.", "details": str(error)}), 503

        if result.deleted_count == 0:
            return jsonify({"error": "User not found."}), 404

        return jsonify({"deleted": True, "user_id": user_id})

    @app.post("/api/tickets/purchase")
    def purchase_api_ticket():
        body, error_response = get_json_body()
        if error_response:
            return error_response
        assert body is not None

        required_fields = {"event_id", "user_id", "ticket_id", "seat_info"}
        missing_fields = sorted(required_fields - body.keys())

        if missing_fields:
            return jsonify({"error": "Missing required fields.", "fields": missing_fields}), 400

        if not isinstance(body["seat_info"], dict):
            return jsonify({"error": "Field 'seat_info' must be an object."}), 400

        client = get_client()
        db = client[DB_NAME]

        try:
            if get_user(db, body["user_id"]) is None:
                return jsonify({"error": "User not found."}), 404

            ticket = purchase_ticket(
                client,
                db,
                event_id=body["event_id"],
                user_id=body["user_id"],
                ticket_id=body["ticket_id"],
                seat_info=body["seat_info"],
            )
            return jsonify(serialize_document(ticket)), 201
        except DuplicateKeyError:
            return jsonify({"error": "A ticket with the same id already exists."}), 409
        except ValueError as error:
            return jsonify({"error": str(error)}), 409
        except PyMongoError as error:
            return jsonify({"error": "Database query failed.", "details": str(error)}), 503

    @app.get("/api/tickets/<ticket_id>")
    def get_api_ticket(ticket_id: str):
        try:
            ticket = get_ticket_details(get_database(), ticket_id)
        except PyMongoError as error:
            return jsonify({"error": "Database query failed.", "details": str(error)}), 503

        if ticket is None:
            return jsonify({"error": "Ticket not found."}), 404

        return jsonify(serialize_document(ticket))

    @app.patch("/api/tickets/<ticket_id>")
    def update_api_ticket(ticket_id: str):
        body, error_response = get_json_body()
        if error_response:
            return error_response
        assert body is not None

        status = body.get("status")
        if status not in TICKET_STATUSES:
            return jsonify({"error": "Field 'status' must be one of: cancelled, paid, reserved."}), 400

        try:
            ticket = update_ticket_status(get_database(), ticket_id, status)
        except PyMongoError as error:
            return jsonify({"error": "Database query failed.", "details": str(error)}), 503

        if ticket is None:
            return jsonify({"error": "Ticket not found."}), 404

        return jsonify(serialize_document(ticket))

    @app.delete("/api/tickets/<ticket_id>")
    def delete_api_ticket(ticket_id: str):
        try:
            result = delete_ticket(get_database(), ticket_id)
        except PyMongoError as error:
            return jsonify({"error": "Database query failed.", "details": str(error)}), 503

        if result.deleted_count == 0:
            return jsonify({"error": "Ticket not found."}), 404

        return jsonify({"deleted": True, "ticket_id": ticket_id})

    @app.get("/api/users/<user_id>/tickets")
    def list_api_user_tickets(user_id: str):
        limit, error_response = parse_limit()
        if error_response:
            return error_response
        assert limit is not None
        

        try:
            db = get_database()
            if get_user(db, user_id) is None:
                return jsonify({"error": "User not found."}), 404

            tickets = list_user_ticket_history(db, user_id, limit=limit)
            return jsonify(serialize_document(list(tickets)))
        except PyMongoError as error:
            return jsonify({"error": "Database query failed.", "details": str(error)}), 503

    @app.patch("/api/admin/events/<event_id>/status")
    def update_api_event_status(event_id: str):
        body, error_response = get_json_body()
        if error_response:
            return error_response
        assert body is not None

        required_fields = {"admin_user_id", "status"}
        missing_fields = sorted(required_fields - body.keys())

        if missing_fields:
            return jsonify({"error": "Missing required fields.", "fields": missing_fields}), 400

        status = body["status"]
        if status not in EVENT_STATUSES:
            return (
                jsonify(
                    {
                        "error": (
                            "Field 'status' must be one of: "
                            "cancelled, offsale, onsale, postponed, rescheduled."
                        )
                    }
                ),
                400,
            )

        try:
            db = get_database()
            _admin, error_response = get_admin_user(db, body["admin_user_id"])
            if error_response:
                return error_response

            if get_event(db, event_id) is None:
                return jsonify({"error": "Event not found."}), 404

            event = update_event_status(db, event_id, status)
            return jsonify(serialize_document(event))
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
