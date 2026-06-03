
from datetime import datetime, timezone

from pymongo import ReturnDocument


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


def list_users(db, limit: int = 10):
    return db.Users.find(
        {},
        {"password_hash": 0},
    ).sort("username", 1).limit(limit)


def update_user_fields(db, user_id: str, updates: dict):
    return db.Users.find_one_and_update(
        {"_id": user_id},
        {"$set": updates},
        return_document=ReturnDocument.AFTER,
    )


def update_user_email(db, user_id: str, email: str):
    return update_user_fields(db, user_id, {"email": email})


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


def update_event_poster(db, event_id: str, poster_url: str | None):
    return db.Events.find_one_and_update(
        {"_id": event_id},
        {"$set": {"poster_url": poster_url}},
        return_document=ReturnDocument.AFTER,
    )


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


def get_ticket_details(db, ticket_id: str):
    results = db.Tickets.aggregate(
        [
            {"$match": {"_id": ticket_id}},
            {
                "$lookup": {
                    "from": "Events",
                    "localField": "event_id",
                    "foreignField": "_id",
                    "as": "event",
                }
            },
            {"$unwind": {"path": "$event", "preserveNullAndEmptyArrays": True}},
            {
                "$lookup": {
                    "from": "Venues",
                    "localField": "event.venue_id",
                    "foreignField": "_id",
                    "as": "venue",
                }
            },
            {"$unwind": {"path": "$venue", "preserveNullAndEmptyArrays": True}},
            {
                "$lookup": {
                    "from": "Users",
                    "localField": "user_id",
                    "foreignField": "_id",
                    "as": "user",
                }
            },
            {"$unwind": {"path": "$user", "preserveNullAndEmptyArrays": True}},
            {"$project": {"user.password_hash": 0}},
        ]
    )
    return next(results, None)


def list_user_ticket_history(db, user_id: str, limit: int = 10):
    return db.Tickets.aggregate(
        [
            {"$match": {"user_id": user_id}},
            {"$sort": {"purchased_at": -1}},
            {"$limit": limit},
            {
                "$lookup": {
                    "from": "Events",
                    "localField": "event_id",
                    "foreignField": "_id",
                    "as": "event",
                }
            },
            {"$unwind": {"path": "$event", "preserveNullAndEmptyArrays": True}},
            {
                "$lookup": {
                    "from": "Venues",
                    "localField": "event.venue_id",
                    "foreignField": "_id",
                    "as": "venue",
                }
            },
            {"$unwind": {"path": "$venue", "preserveNullAndEmptyArrays": True}},
        ]
    )


def update_ticket_status(db, ticket_id: str, status: str):
    return db.Tickets.find_one_and_update(
        {"_id": ticket_id},
        {"$set": {"status": status}},
        return_document=ReturnDocument.AFTER,
    )


def delete_ticket(db, ticket_id: str):
    return db.Tickets.delete_one({"_id": ticket_id})


def add_favorite(db, user_id: str, event_id: str):
    return db.Users.find_one_and_update(
        {"_id": user_id},
        {"$addToSet": {"favorites": event_id}},
        return_document=ReturnDocument.AFTER,
    )


def remove_favorite(db, user_id: str, event_id: str):
    return db.Users.find_one_and_update(
        {"_id": user_id},
        {"$pull": {"favorites": event_id}},
        return_document=ReturnDocument.AFTER,
    )


def list_user_favorites(db, user_id: str, limit: int = 20):
    return db.Users.aggregate(
        [
            {"$match": {"_id": user_id}},
            {"$unwind": {"path": "$favorites", "preserveNullAndEmptyArrays": False}},
            {"$limit": limit},
            {
                "$lookup": {
                    "from": "Events",
                    "localField": "favorites",
                    "foreignField": "_id",
                    "as": "event",
                }
            },
            {"$unwind": {"path": "$event", "preserveNullAndEmptyArrays": True}},
            {
                "$lookup": {
                    "from": "Venues",
                    "localField": "event.venue_id",
                    "foreignField": "_id",
                    "as": "venue",
                }
            },
            {"$unwind": {"path": "$venue", "preserveNullAndEmptyArrays": True}},
            {
                "$project": {
                    "_id": "$event._id",
                    "title": "$event.title",
                    "date": "$event.date",
                    "status": "$event.status",
                    "genre": "$event.genre",
                    "available_tickets": "$event.available_tickets",
                    "venue": {
                        "name": "$venue.name",
                        "address": "$venue.address",
                    },
                }
            },
        ]
    )


def create_notification(db, notification_id: str, user_id: str, event_id: str, message: str, type_val: str):
    notification = {
        "_id": notification_id,
        "user_id": user_id,
        "event_id": event_id,
        "message": message,
        "type": type_val,
        "read": False,
        "created_at": datetime.now(timezone.utc),
    }
    db.Notifications.insert_one(notification)
    return notification


def list_user_notifications(db, user_id: str, limit: int = 20):
    return db.Notifications.find({"user_id": user_id}).sort("created_at", -1).limit(limit)


def mark_notification_as_read(db, notification_id: str):
    return db.Notifications.find_one_and_update(
        {"_id": notification_id},
        {"$set": {"read": True}},
        return_document=ReturnDocument.AFTER,
    )


def count_unread_notifications(db, user_id: str) -> int:
    return db.Notifications.count_documents({"user_id": user_id, "read": False})
