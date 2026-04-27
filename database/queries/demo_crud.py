from pprint import pprint

from database.config import DB_NAME, get_client
from database.queries.crud_queries import (
    create_ticket,
    create_user,
    delete_ticket,
    delete_user,
    get_event,
    get_ticket,
    get_user,
    update_event_status,
    update_ticket_status,
    update_user_email,
)


DEMO_USER_ID = "user_crud_demo"
DEMO_TICKET_ID = "ticket_crud_demo"


def main() -> None:
    client = get_client()
    db = client[DB_NAME]

    cleanup(db)
    event = db.Events.find_one(sort=[("date", 1)])

    if not event:
        raise RuntimeError("No seeded events found. Run python3 -m database.seed.seed_data first.")

    original_status = event["status"]

    print("\nCreate user:")
    pprint(create_user(db, DEMO_USER_ID, "crud_demo", "crud.demo@example.com", "demo_hash"))

    print("\nRead user:")
    pprint(get_user(db, DEMO_USER_ID))

    print("\nUpdate user email:")
    pprint(update_user_email(db, DEMO_USER_ID, "crud.demo.updated@example.com"))

    print("\nRead event:")
    pprint(get_event(db, event["_id"]))

    print("\nUpdate event status:")
    pprint(update_event_status(db, event["_id"], "postponed"))

    print("\nCreate ticket:")
    tier = event["price_tiers"]["standard"]
    pprint(
        create_ticket(
            db,
            DEMO_TICKET_ID,
            event["_id"],
            DEMO_USER_ID,
            {"section": "CRUD", "row": "1", "seat": "1"},
            {"amount": tier["min"], "currency": tier["currency"]},
        )
    )

    print("\nRead ticket:")
    pprint(get_ticket(db, DEMO_TICKET_ID))

    print("\nUpdate ticket status:")
    pprint(update_ticket_status(db, DEMO_TICKET_ID, "cancelled"))

    print("\nDelete ticket:")
    print(f"deleted_count={delete_ticket(db, DEMO_TICKET_ID).deleted_count}")

    print("\nDelete user:")
    print(f"deleted_count={delete_user(db, DEMO_USER_ID).deleted_count}")

    update_event_status(db, event["_id"], original_status)


def cleanup(db) -> None:
    db.Tickets.delete_one({"_id": DEMO_TICKET_ID})
    db.Users.delete_one({"_id": DEMO_USER_ID})


if __name__ == "__main__":
    main()
