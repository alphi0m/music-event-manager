from datetime import datetime, timezone

from pymongo import ReturnDocument
from pymongo.errors import OperationFailure


def purchase_ticket(client, db, event_id: str, user_id: str, ticket_id: str, seat_info: dict):
    try:
        with client.start_session() as session:
            with session.start_transaction():
                return _purchase_ticket(db, event_id, user_id, ticket_id, seat_info, session=session)
    except OperationFailure as error:
        if "Transaction numbers are only allowed" not in str(error):
            raise

        print("Transactions unavailable on this MongoDB instance; using single-node fallback.")
        return _purchase_ticket(db, event_id, user_id, ticket_id, seat_info, session=None)


def _purchase_ticket(db, event_id: str, user_id: str, ticket_id: str, seat_info: dict, session):
    event = db.Events.find_one_and_update(
        {"_id": event_id, "available_tickets": {"$gt": 0}, "status": "onsale"},
        {"$inc": {"available_tickets": -1}},
        return_document=ReturnDocument.AFTER,
        session=session,
    )

    if not event:
        raise ValueError("Event unavailable or sold out.")

    tier = event["price_tiers"]["standard"]
    ticket = {
        "_id": ticket_id,
        "event_id": event_id,
        "user_id": user_id,
        "seat_info": seat_info,
        "price": {
            "amount": tier["min"],
            "currency": tier["currency"],
        },
        "status": "paid",
        "purchased_at": datetime.now(timezone.utc),
    }
    db.Tickets.insert_one(ticket, session=session)
    return ticket
