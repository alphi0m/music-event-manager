from datetime import datetime, timezone

from pymongo import ReturnDocument


def list_users(db, limit: int = 10):
    return db.Users.find({}, {"password_hash": 0}).sort("username", 1).limit(limit)


def create_user(db, user_id: str, username: str, email: str, password_hash: str, role: str = "user"):
    user = {
        "_id": user_id,
        "username": username,
        "email": email,
        "password_hash": password_hash,
        "role": role,
        "favorites": [],
    }
    db.Users.insert_one(user)
    return user


def get_user(db, user_id: str):
    return db.Users.find_one({"_id": user_id})


def update_user_email(db, user_id: str, email: str):
    return db.Users.find_one_and_update(
        {"_id": user_id},
        {"$set": {"email": email}},
        {"password_hash": 0},
        return_document=ReturnDocument.AFTER,
    )


def update_user_fields(db, user_id: str, fields: dict):
    return db.Users.find_one_and_update(
        {"_id": user_id},
        {"$set": fields},
        {"password_hash": 0},
        return_document=ReturnDocument.AFTER,
    )


def delete_user(db, user_id: str):
    return db.Users.delete_one({"_id": user_id})


def create_event(db, event: dict):
    db.Events.insert_one(event)
    return event


def get_event(db, event_id: str):
    return db.Events.find_one({"_id": event_id})


def update_event_status(db, event_id: str, status: str):
    return db.Events.find_one_and_update(
        {"_id": event_id},
        {"$set": {"status": status}},
        return_document=ReturnDocument.AFTER,
    )


def delete_event(db, event_id: str):
    return db.Events.delete_one({"_id": event_id})


def create_ticket(db, ticket_id: str, event_id: str, user_id: str, seat_info: dict, price: dict):
    ticket = {
        "_id": ticket_id,
        "event_id": event_id,
        "user_id": user_id,
        "seat_info": seat_info,
        "price": price,
        "status": "reserved",
        "purchased_at": datetime.now(timezone.utc),
    }
    db.Tickets.insert_one(ticket)
    return ticket


def get_ticket(db, ticket_id: str):
    return db.Tickets.find_one({"_id": ticket_id})


def update_ticket_status(db, ticket_id: str, status: str):
    return db.Tickets.find_one_and_update(
        {"_id": ticket_id},
        {"$set": {"status": status}},
        return_document=ReturnDocument.AFTER,
    )


def delete_ticket(db, ticket_id: str):
    return db.Tickets.delete_one({"_id": ticket_id})
