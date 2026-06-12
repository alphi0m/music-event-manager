from flask import Flask, jsonify, request
from pymongo.errors import DuplicateKeyError, PyMongoError

from .serialization import serialize_document
from database.config import DB_NAME, get_client, get_database
from database.utils.password import hash_password, verify_password
from database.queries.crud_queries import (
    add_favorite,
    create_user,
    delete_user,
    delete_event,
    delete_ticket,
    get_event,
    get_user,
    get_ticket_details,
    list_user_favorites,
    list_user_ticket_history,
    list_users,
    remove_favorite,
    update_event_poster,
    update_event_status,
    update_ticket_status,
    update_user_fields,
    create_notification,
    list_user_notifications,
    mark_notification_as_read,
    count_unread_notifications,
)
from database.queries.event_queries import (
    count_events_by_genre,
    find_event_details_by_id,
    search_events,
)
from database.queries.geo_queries import find_nearby_venues
from database.queries.stats_queries import get_admin_sales_stats, get_user_stats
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

    def api_error(message: str, status_code: int, **extra):
        payload = {"error": message}
        payload.update(extra)
        return jsonify(payload), status_code

    def parse_limit():
        raw_limit = request.args.get("limit", str(DEFAULT_LIMIT))

        try:
            limit = int(raw_limit)
        except ValueError:
            return None, api_error("Query parameter 'limit' must be an integer.", 400)

        if limit < 1 or limit > MAX_LIMIT:
            return None, api_error(f"Query parameter 'limit' must be between 1 and {MAX_LIMIT}.", 400)

        return limit, None

    def parse_required_float(name: str):
        raw_value = request.args.get(name)

        if raw_value is None:
            return None, api_error(f"Missing required query parameter '{name}'.", 400)

        try:
            return float(raw_value), None
        except ValueError:
            return None, api_error(f"Query parameter '{name}' must be a number.", 400)

    def parse_max_distance():
        raw_distance = request.args.get("max_distance", str(DEFAULT_MAX_DISTANCE_METERS))

        try:
            distance = int(raw_distance)
        except ValueError:
            return None, api_error("Query parameter 'max_distance' must be an integer.", 400)

        if distance < 1 or distance > MAX_DISTANCE_METERS:
            return None, api_error(
                "Query parameter 'max_distance' must be between "
                f"1 and {MAX_DISTANCE_METERS} meters.",
                400,
            )

        return distance, None

    def get_json_body():
        body = request.get_json(silent=True)

        if not isinstance(body, dict):
            return None, api_error("Request body must be a JSON object.", 400)

        return body, None

    def validate_required_fields(body: dict, required_fields: set[str]):
        missing_fields = sorted(required_fields - body.keys())

        if missing_fields:
            return api_error("Missing required fields.", 400, fields=missing_fields)

        empty_fields = sorted(
            field
            for field in required_fields
            if isinstance(body.get(field), str) and not body[field].strip()
        )

        if empty_fields:
            return api_error("Required fields cannot be empty.", 400, fields=empty_fields)

        return None

    def validate_non_empty_strings(body: dict, fields: set[str]):
        empty_fields = sorted(
            field
            for field in fields
            if field in body and isinstance(body[field], str) and not body[field].strip()
        )

        if empty_fields:
            return api_error("Fields cannot be empty.", 400, fields=empty_fields)

        return None

    def serialize_user(user: dict) -> dict:
        return serialize_document({key: value for key, value in user.items() if key != "password_hash"})

    def get_admin_user(db, admin_user_id: str):
        admin = get_user(db, admin_user_id)

        if admin is None:
            return None, api_error("Admin user not found.", 404)

        if admin.get("role") != "admin":
            return None, api_error("Admin privileges required.", 403)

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
        artist = request.args.get("artist")
        genre = request.args.get("genre")
        date_from = request.args.get("date_from")
        date_to = request.args.get("date_to")

        try:
            db = get_database()
            events = search_events(
                db,
                artist=artist or None,
                genre=genre or None,
                date_from=date_from or None,
                date_to=date_to or None,
                city=city or None,
                limit=limit,
            )

            return jsonify(serialize_document(list(events)))
        except PyMongoError as error:
            return api_error("Database query failed.", 503, details=str(error))

    @app.get("/api/events/genres")
    def list_event_genres():
        try:
            genres = count_events_by_genre(get_database())
            return jsonify(serialize_document(list(genres)))
        except PyMongoError as error:
            return api_error("Database query failed.", 503, details=str(error))

    @app.get("/api/events/<event_id>")
    def get_event_details(event_id: str):
        try:
            event = find_event_details_by_id(get_database(), event_id)
        except PyMongoError as error:
            return api_error("Database query failed.", 503, details=str(error))

        if event is None:
            return api_error("Event not found.", 404)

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
            return api_error("Query parameter 'lng' must be between -180 and 180.", 400)

        if latitude < -90 or latitude > 90:
            return api_error("Query parameter 'lat' must be between -90 and 90.", 400)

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
            return api_error("Database query failed.", 503, details=str(error))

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
            return api_error("Database query failed.", 503, details=str(error))

    @app.post("/api/users")
    def create_api_user():
        body, error_response = get_json_body()
        if error_response:
            return error_response
        assert body is not None

        # Accept either 'password' (plaintext) or 'password_hash' (legacy)
        password_plain = body.get("password")
        password_hash_legacy = body.get("password_hash")

        if password_plain:
            body["password_hash"] = hash_password(password_plain)
        elif password_hash_legacy and not password_hash_legacy.startswith("$2"):
            # Legacy plaintext value — hash it
            body["password_hash"] = hash_password(password_hash_legacy)

        validation_error = validate_required_fields(body, {"_id", "username", "email", "password_hash"})
        if validation_error:
            return validation_error

        role = body.get("role", "user")
        if role not in USER_ROLES:
            return api_error("Field 'role' must be one of: admin, user.", 400)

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
            return api_error("A user with the same username or email already exists.", 409)
        except PyMongoError as error:
            return api_error("Database query failed.", 503, details=str(error))

    @app.post("/api/users/login")
    def login_api_user():
        body, error_response = get_json_body()
        if error_response:
            return error_response
        assert body is not None

        # Accept either 'password' (plaintext) or 'password_hash' (legacy)
        password_plain = body.get("password") or body.get("password_hash", "")
        username = body.get("username", "")

        if not username or not password_plain:
            return api_error("Missing required fields.", 400, fields=["username", "password"])

        try:
            db = get_database()
            user = db.Users.find_one({"username": username})
            if user is None:
                return api_error("User not found.", 404)

            stored_hash = user.get("password_hash", "")
            if stored_hash.startswith("$2"):
                # bcrypt hash — verify properly
                if not verify_password(password_plain, stored_hash):
                    return api_error("Invalid credentials.", 401)
            else:
                # Legacy plaintext comparison (for backward compat before re-seed)
                if stored_hash != password_plain:
                    return api_error("Invalid credentials.", 401)

            return jsonify(serialize_user(user)), 200
        except PyMongoError as error:
            return api_error("Database query failed.", 503, details=str(error))

    @app.get("/api/users/<user_id>")
    def get_api_user(user_id: str):
        try:
            user = get_user(get_database(), user_id)
        except PyMongoError as error:
            return api_error("Database query failed.", 503, details=str(error))

        if user is None:
            return api_error("User not found.", 404)

        return jsonify(serialize_user(user))

    @app.get("/api/users/<user_id>/stats")
    def get_api_user_stats(user_id: str):
        try:
            db = get_database()
            if get_user(db, user_id) is None:
                return api_error("User not found.", 404)
            stats = get_user_stats(db, user_id)
            return jsonify(stats)
        except PyMongoError as error:
            return api_error("Database query failed.", 503, details=str(error))

    @app.get("/api/users/<user_id>/notifications")
    def get_api_user_notifications(user_id: str):
        try:
            db = get_database()
            if get_user(db, user_id) is None:
                return api_error("User not found.", 404)
            
            notifications = list_user_notifications(db, user_id)
            unread_count = count_unread_notifications(db, user_id)
            
            return jsonify({
                "notifications": serialize_document(list(notifications)),
                "unread_count": unread_count
            })
        except PyMongoError as error:
            return api_error("Database query failed.", 503, details=str(error))

    @app.patch("/api/users/<user_id>/notifications/<notification_id>/read")
    def mark_api_notification_read(user_id: str, notification_id: str):
        try:
            db = get_database()
            if get_user(db, user_id) is None:
                return api_error("User not found.", 404)
            
            notification = mark_notification_as_read(db, notification_id)
            if notification is None:
                return api_error("Notification not found.", 404)
            
            return jsonify(serialize_document(notification))
        except PyMongoError as error:
            return api_error("Database query failed.", 503, details=str(error))

    @app.patch("/api/users/<user_id>")
    def update_api_user(user_id: str):
        body, error_response = get_json_body()
        if error_response:
            return error_response
        assert body is not None

        allowed_fields = {"username", "email", "role", "favorites"}
        updates = {key: value for key, value in body.items() if key in allowed_fields}

        if not updates:
            return api_error("No supported fields provided.", 400)

        validation_error = validate_non_empty_strings(updates, {"username", "email", "role"})
        if validation_error:
            return validation_error

        if "role" in updates and updates["role"] not in USER_ROLES:
            return api_error("Field 'role' must be one of: admin, user.", 400)

        if "favorites" in updates and not isinstance(updates["favorites"], list):
            return api_error("Field 'favorites' must be a list.", 400)

        try:
            user = update_user_fields(get_database(), user_id, updates)
        except DuplicateKeyError:
            return api_error("A user with the same username or email already exists.", 409)
        except PyMongoError as error:
            return api_error("Database query failed.", 503, details=str(error))

        if user is None:
            return api_error("User not found.", 404)

        return jsonify(serialize_user(user))

    @app.delete("/api/users/<user_id>")
    def delete_api_user(user_id: str):
        try:
            result = delete_user(get_database(), user_id)
        except PyMongoError as error:
            return api_error("Database query failed.", 503, details=str(error))

        if result.deleted_count == 0:
            return api_error("User not found.", 404)

        return jsonify({"deleted": True, "user_id": user_id})

    @app.post("/api/tickets/purchase")
    def purchase_api_ticket():
        body, error_response = get_json_body()
        if error_response:
            return error_response
        assert body is not None

        validation_error = validate_required_fields(body, {"event_id", "user_id", "ticket_id", "seat_info"})
        if validation_error:
            return validation_error

        if not isinstance(body["seat_info"], dict):
            return api_error("Field 'seat_info' must be an object.", 400)

        client = get_client()
        db = client[DB_NAME]

        try:
            if get_user(db, body["user_id"]) is None:
                return api_error("User not found.", 404)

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
            return api_error("A ticket with the same id already exists.", 409)
        except ValueError as error:
            return api_error(str(error), 409)
        except PyMongoError as error:
            return api_error("Database query failed.", 503, details=str(error))

    @app.get("/api/tickets/<ticket_id>")
    def get_api_ticket(ticket_id: str):
        try:
            ticket = get_ticket_details(get_database(), ticket_id)
        except PyMongoError as error:
            return api_error("Database query failed.", 503, details=str(error))

        if ticket is None:
            return api_error("Ticket not found.", 404)

        return jsonify(serialize_document(ticket))

    @app.patch("/api/tickets/<ticket_id>")
    def update_api_ticket(ticket_id: str):
        body, error_response = get_json_body()
        if error_response:
            return error_response
        assert body is not None

        status = body.get("status")
        if not isinstance(status, str) or status not in TICKET_STATUSES:
            return api_error("Field 'status' must be one of: cancelled, paid, reserved.", 400)

        try:
            ticket = update_ticket_status(get_database(), ticket_id, status)
        except PyMongoError as error:
            return api_error("Database query failed.", 503, details=str(error))

        if ticket is None:
            return api_error("Ticket not found.", 404)

        return jsonify(serialize_document(ticket))

    @app.delete("/api/tickets/<ticket_id>")
    def delete_api_ticket(ticket_id: str):
        try:
            result = delete_ticket(get_database(), ticket_id)
        except PyMongoError as error:
            return api_error("Database query failed.", 503, details=str(error))

        if result.deleted_count == 0:
            return api_error("Ticket not found.", 404)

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
                return api_error("User not found.", 404)

            tickets = list_user_ticket_history(db, user_id, limit=limit)
            return jsonify(serialize_document(list(tickets)))
        except PyMongoError as error:
            return api_error("Database query failed.", 503, details=str(error))

    @app.get("/api/users/<user_id>/favorites")
    def list_api_user_favorites(user_id: str):
        limit, error_response = parse_limit()
        if error_response:
            return error_response
        assert limit is not None

        try:
            db = get_database()
            if get_user(db, user_id) is None:
                return api_error("User not found.", 404)

            favorites = list_user_favorites(db, user_id, limit=limit)
            return jsonify(serialize_document(list(favorites)))
        except PyMongoError as error:
            return api_error("Database query failed.", 503, details=str(error))

    @app.post("/api/users/<user_id>/favorites")
    def add_api_user_favorite(user_id: str):
        body, error_response = get_json_body()
        if error_response:
            return error_response
        assert body is not None

        validation_error = validate_required_fields(body, {"event_id"})
        if validation_error:
            return validation_error

        try:
            db = get_database()
            if get_event(db, body["event_id"]) is None:
                return api_error("Event not found.", 404)

            user = add_favorite(db, user_id, body["event_id"])
            if user is None:
                return api_error("User not found.", 404)

            return jsonify(serialize_user(user)), 200
        except PyMongoError as error:
            return api_error("Database query failed.", 503, details=str(error))

    @app.delete("/api/users/<user_id>/favorites/<event_id>")
    def remove_api_user_favorite(user_id: str, event_id: str):
        try:
            db = get_database()
            user = remove_favorite(db, user_id, event_id)
            if user is None:
                return api_error("User not found.", 404)

            return jsonify(serialize_user(user)), 200
        except PyMongoError as error:
            return api_error("Database query failed.", 503, details=str(error))

    @app.patch("/api/admin/events/<event_id>/status")
    def update_api_event_status(event_id: str):
        body, error_response = get_json_body()
        if error_response:
            return error_response
        assert body is not None

        validation_error = validate_required_fields(body, {"admin_user_id", "status"})
        if validation_error:
            return validation_error

        status = body["status"]
        if status not in EVENT_STATUSES:
            return api_error(
                "Field 'status' must be one of: cancelled, offsale, onsale, postponed, rescheduled.",
                400,
            )

        try:
            db = get_database()
            _admin, error_response = get_admin_user(db, body["admin_user_id"])
            if error_response:
                return error_response

            if get_event(db, event_id) is None:
                return api_error("Event not found.", 404)

            event = update_event_status(db, event_id, status)
            
            if event is None:
                return api_error("Event not found.", 404)

            # Cascade updates and notifications for cancelled or postponed events
            if status in {"cancelled", "postponed"}:
                import uuid
                # Find all tickets for this event (not already cancelled)
                tickets = list(db.Tickets.find({"event_id": event_id, "status": {"$ne": "cancelled"}}))

                # Update ticket status in DB if event cancelled
                if status == "cancelled":
                    db.Tickets.update_many(
                        {"event_id": event_id, "status": {"$ne": "cancelled"}},
                        {"$set": {"status": "cancelled"}}
                    )

                # Notify users
                for ticket in tickets:
                    u_id = ticket.get("user_id")
                    if u_id:
                        event_title = event.get("title", "Evento")
                        if status == "cancelled":
                            message = f"L'evento '{event_title}' è stato ANNULLATO. Il tuo biglietto {ticket.get('_id')} è stato rimborsato/annullato."
                        else:
                            message = f"L'evento '{event_title}' è stato POSTICIPATO. Il tuo biglietto {ticket.get('_id')} rimane valido per la nuova data."

                        create_notification(
                            db,
                            notification_id=f"notif_{uuid.uuid4().hex[:12]}",
                            user_id=u_id,
                            event_id=event_id,
                            message=message,
                            type_val=f"event_{status}"
                        )

            return jsonify(serialize_document(event))
        except PyMongoError as error:
            return api_error("Database query failed.", 503, details=str(error))

    @app.delete("/api/admin/events/<event_id>")
    def delete_api_event(event_id: str):
        admin_user_id = request.args.get("admin_user_id")
        if not admin_user_id:
            return api_error("Query parameter 'admin_user_id' is required.", 400)

        try:
            db = get_database()
            _admin, error_response = get_admin_user(db, admin_user_id)
            if error_response:
                return error_response

            event = get_event(db, event_id)
            if event is None:
                return api_error("Event not found.", 404)

            # Cascade: notify users and cancel tickets before deleting
            import uuid
            tickets = list(db.Tickets.find({"event_id": event_id, "status": {"$ne": "cancelled"}}))

            # Cancel all tickets
            db.Tickets.update_many(
                {"event_id": event_id, "status": {"$ne": "cancelled"}},
                {"$set": {"status": "cancelled"}}
            )

            # Send notifications
            for ticket in tickets:
                u_id = ticket.get("user_id")
                if u_id:
                    event_title = event.get("title", "Evento")
                    message = f"L'evento '{event_title}' è stato ELIMINATO dall'amministratore. Il tuo biglietto {ticket.get('_id')} è stato annullato."
                    create_notification(
                        db,
                        notification_id=f"notif_{uuid.uuid4().hex[:12]}",
                        user_id=u_id,
                        event_id=event_id,
                        message=message,
                        type_val="event_deleted"
                    )

            # Finally delete the event
            delete_event(db, event_id)
            return jsonify({"deleted": True, "event_id": event_id, "notified_users": len(tickets)})
        except PyMongoError as error:
            return api_error("Database query failed.", 503, details=str(error))

    @app.get("/api/admin/stats/sales")
    def get_api_admin_sales_stats():
        admin_user_id = request.args.get("admin_user_id")
        if not admin_user_id:
            return api_error("Query parameter 'admin_user_id' is required.", 400)

        try:
            db = get_database()
            _admin, error_response = get_admin_user(db, admin_user_id)
            if error_response:
                return error_response

            stats = get_admin_sales_stats(db)
            return jsonify(stats)
        except PyMongoError as error:
            return api_error("Database query failed.", 503, details=str(error))

    @app.patch("/api/events/<event_id>/poster")
    def update_api_event_poster(event_id: str):
        body, error_response = get_json_body()
        if error_response:
            return error_response
        assert body is not None

        poster_url = body.get("poster_url")
        if poster_url is not None and not isinstance(poster_url, str):
            return api_error("Field 'poster_url' must be a string or null.", 400)

        if isinstance(poster_url, str):
            url_clean = poster_url.strip()
            if not url_clean:
                return api_error("Field 'poster_url' cannot be empty.", 400)
            if not url_clean.lower().startswith(("http://", "https://")):
                return api_error("Field 'poster_url' must be a valid HTTP/HTTPS URL.", 400)
            poster_url = url_clean

        try:
            db = get_database()
            event = update_event_poster(db, event_id, poster_url)
            if event is None:
                return api_error("Event not found.", 404)

            return jsonify(serialize_document(event))
        except PyMongoError as error:
            return api_error("Database query failed.", 503, details=str(error))

    @app.errorhandler(404)
    def not_found(_error):
        return api_error("Resource not found.", 404)

    @app.errorhandler(500)
    def internal_error(_error):
        return api_error("Internal server error.", 500)

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
