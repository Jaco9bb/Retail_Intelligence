"""Run the Retail Intelligence dashboard: python main.py."""
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
import os
import sqlite3

from local_web import LocalHandler, run

DB = Path(os.environ.get("RETAIL_DB", Path(__file__).with_name("retail.db")))


def connect():
    db = sqlite3.connect(DB, timeout=10)
    db.row_factory = sqlite3.Row
    return db


def initialize():
    with connect() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS cases(
            case_id TEXT PRIMARY KEY, happened_at TEXT NOT NULL,
            merchandise TEXT NOT NULL, quantity INTEGER NOT NULL CHECK(quantity > 0),
            price_cents INTEGER NOT NULL CHECK(price_cents >= 0),
            recovered INTEGER NOT NULL CHECK(recovered IN (0,1))
        )""")
        db.execute("CREATE INDEX IF NOT EXISTS case_time ON cases(happened_at)")


def clean_case(data):
    """Validate case input. Money is integer cents, rather than floating point."""
    case_id = str(data.get("case_id", "")).strip()
    merchandise = str(data.get("merchandise", "")).strip()
    if not case_id or len(case_id) > 60 or not merchandise or len(merchandise) > 120:
        raise ValueError("Enter a case ID and merchandise name (60 and 120 characters max).")
    try:
        quantity = int(str(data.get("quantity", "")))
        price = Decimal(str(data.get("price", "")))
        if not price.is_finite() or not 0 <= price <= 100000 or not 1 <= quantity <= 10000:
            raise ValueError
        cents = int((price * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    except (ValueError, InvalidOperation, OverflowError):
        raise ValueError("Use a whole quantity of 1–10,000 and a price from $0 to $100,000.")
    try:
        happened_at = datetime.fromisoformat(str(data.get("happened_at", "")))
        if happened_at.tzinfo:
            raise ValueError
        happened_at = happened_at.isoformat(timespec="minutes")
    except ValueError:
        raise ValueError("Enter a valid local date and time.")
    recovered = data.get("recovered")
    if not isinstance(recovered, bool):
        raise ValueError("Select whether the merchandise was recovered.")
    return (case_id, happened_at, merchandise, quantity, cents, int(recovered))


def add_case(data):
    values = clean_case(data)
    try:
        with connect() as db:
            db.execute("INSERT INTO cases VALUES (?, ?, ?, ?, ?, ?)", values)
    except sqlite3.IntegrityError:
        raise ValueError("A case with that ID already exists.")
    return values[0]


def get_cases(day=None, status="all"):
    clauses, params = [], []
    if day:
        try:
            day = datetime.strptime(day, "%Y-%m-%d").date().isoformat()
        except ValueError:
            raise ValueError("Invalid filter date.")
        clauses.append("substr(happened_at,1,10)=?")
        params.append(day)
    if status in ("recovered", "loss"):
        clauses.append("recovered=?")
        params.append(1 if status == "recovered" else 0)
    elif status != "all":
        raise ValueError("Invalid status.")
    where = " WHERE " + " AND ".join(clauses) if clauses else ""
    with connect() as db:
        rows = db.execute("SELECT * FROM cases" + where + " ORDER BY happened_at DESC, case_id", params).fetchall()
    result = []
    for row in rows:
        item = dict(row)
        item["recovered"] = bool(item["recovered"])
        item["total_cents"] = item["quantity"] * item["price_cents"]
        item["loss_cents"] = 0 if item["recovered"] else item["total_cents"]
        result.append(item)
    return result


def summarize(cases):
    by_day = {}
    for case in cases:
        day = case["happened_at"][:10]
        by_day[day] = by_day.get(day, 0) + 1
    count = len(cases)
    recovered = sum(case["recovered"] for case in cases)
    return {"count": count, "total_cents": sum(c["total_cents"] for c in cases),
            "loss_cents": sum(c["loss_cents"] for c in cases),
            "recovered": recovered, "recovery_rate": round(recovered / count * 100, 1) if count else 0,
            "by_day": [{"day": day, "count": n} for day, n in sorted(by_day.items())]}


def seed_demo():
    """Idempotent, entirely fictional records with dates relative to today."""
    products = [("Headphones", 2, "89.99", False), ("Skincare", 3, "18.50", True),
                ("Power bank", 1, "39.99", True), ("Athletic shoes", 2, "65", False),
                ("Coffee maker", 1, "129.99", True), ("Wireless speaker", 3, "49.95", False),
                ("Backpack", 2, "32.00", True), ("Charging cable", 4, "14.99", True),
                ("Kitchen set", 1, "74.50", False), ("Gaming mouse", 2, "45", True),
                ("Sunglasses", 3, "22.50", False), ("T-shirt", 5, "12.99", True)]
    now = datetime.now()
    with connect() as db:
        for i, (name, qty, price, recovered) in enumerate(products):
            time = (now - timedelta(days=i % 6)).replace(hour=10 + i % 9, minute=(i * 13) % 60)
            values = clean_case({"case_id": f"DEMO-{i+1:03}", "merchandise": name, "quantity": qty,
                                 "price": price, "recovered": recovered, "happened_at": time.isoformat()})
            db.execute("INSERT OR IGNORE INTO cases VALUES (?, ?, ?, ?, ?, ?)", values)


class Handler(LocalHandler):
    def api_get(self, path, query):
        if path == "/api/cases":
            cases = get_cases(query.get("day"), query.get("status", "all"))
            self.respond({"cases": cases, "summary": summarize(cases), "overall": summarize(get_cases())})
        else:
            self.respond({"error": "Not found."}, 404)

    def api_post(self, path):
        if path == "/api/cases":
            self.respond({"case_id": add_case(self.json_body())}, 201)
        elif path == "/api/demo":
            seed_demo()
            self.respond({"ok": True})
        else:
            self.respond({"error": "Not found."}, 404)


if __name__ == "__main__":
    initialize()
    run(Handler, 8000)
