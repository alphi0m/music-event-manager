from time import perf_counter

from database.config import DB_NAME, get_client


def main() -> None:
    client = get_client()
    db = client[DB_NAME]

    print("Explain for Events date/status query:")
    explain_events_query(db)

    print("\nMicrobenchmark Events date/status query:")
    benchmark(lambda: list(db.Events.find({"status": "onsale"}).sort("date", 1).limit(20)))


def explain_events_query(db) -> None:
    explain = db.Events.find({"status": "onsale"}).sort("date", 1).limit(20).explain()
    winning_plan = explain.get("queryPlanner", {}).get("winningPlan", {})
    print(winning_plan)


def benchmark(operation, iterations: int = 100) -> None:
    start = perf_counter()

    for _ in range(iterations):
        operation()

    elapsed = perf_counter() - start
    print(f"{iterations} iterations in {elapsed:.4f}s")
    print(f"Average: {(elapsed / iterations) * 1000:.3f} ms")


if __name__ == "__main__":
    main()
