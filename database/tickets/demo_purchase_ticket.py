from pprint import pprint

from database.config import DB_NAME, get_client
from database.tickets.purchase_ticket import purchase_ticket


DEMO_TICKET_ID = "ticket_purchase_demo"


def main() -> None:
    client = get_client()
    db = client[DB_NAME]

    user = db.Users.find_one()
    event = db.Events.find_one(
        {"status": "onsale", "available_tickets": {"$gt": 0}},
        sort=[("date", 1)],
    )

    if not user or not event:
        raise RuntimeError("Seeded user and onsale event are required. Run the seed script first.")

    db.Tickets.delete_one({"_id": DEMO_TICKET_ID})
    before = event["available_tickets"]

    print("\nPurchase ticket:")
    ticket = purchase_ticket(
        client,
        db,
        event["_id"],
        user["_id"],
        DEMO_TICKET_ID,
        {"section": "PURCHASE", "row": "1", "seat": "1"},
    )
    pprint(ticket)

    updated_event = db.Events.find_one({"_id": event["_id"]})
    if updated_event is None:
        raise RuntimeError("Updated event not found.")
    after = updated_event["available_tickets"]

    print("\nAvailability:")
    print(f"before={before}")
    print(f"after={after}")
    print(f"decrement={before - after}")


if __name__ == "__main__":
    main()
