import sqlite3
from contextlib import closing
from datetime import date, timedelta
from pathlib import Path

from config import MAX_SEATS
from models import Flight

DB_FILE = Path(__file__).with_name("flights.db")


def connect():
    """Дерекқорды ашады. Жолдарды row["code"] түрінде оқуға болады."""
    connection = sqlite3.connect(DB_FILE)
    connection.row_factory = sqlite3.Row
    return connection


def create_tables():
    """Кестелерді құрып, база бос болса, үлгі рейстерді қосады."""
    with closing(connect()) as db, db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS flights (
                code     TEXT PRIMARY KEY,
                route    TEXT NOT NULL,
                day      TEXT NOT NULL,
                time     TEXT NOT NULL,
                price    INTEGER NOT NULL,
                capacity INTEGER NOT NULL
            )""")
        db.execute("""
            CREATE TABLE IF NOT EXISTS bookings (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                flight_code TEXT NOT NULL REFERENCES flights(code),
                passenger   TEXT NOT NULL,
                seat        TEXT NOT NULL,
                UNIQUE (flight_code, seat)
            )""")
        if db.execute("SELECT COUNT(*) FROM flights").fetchone()[0] == 0:
            today = date.today()
            samples = [
                ("AB101", "Астана - Алматы", 7, "08:30", 24900, MAX_SEATS),
                ("AB204", "Астана - Шымкент", 8, "12:15", 27500, 90),
                ("AB317", "Алматы - Ақтау", 9, "17:40", 38900, 60),
                ("AB420", "Астана - Өскемен", 10, "19:05", 31200, 6),
            ]
            for code, route, days, time, price, capacity in samples:
                day = (today + timedelta(days=days)).isoformat()
                db.execute("INSERT INTO flights VALUES (?, ?, ?, ?, ?, ?)",
                           (code, route, day, time, price, capacity))


def to_card(row):
    """База жолынан Flight объектісін және бетке керек деректерді құрайды."""
    flight = Flight(row["code"], row["route"], row["capacity"] - row["taken"])
    return {"flight": flight, "day": row["day"], "time": row["time"],
            "price": row["price"], "capacity": row["capacity"]}


SELECT_FLIGHTS = """
    SELECT flights.*,
           (SELECT COUNT(*) FROM bookings
            WHERE bookings.flight_code = flights.code) AS taken
    FROM flights"""


def get_flights(search=""):
    with closing(connect()) as db:
        rows = db.execute(SELECT_FLIGHTS + " ORDER BY day, time").fetchall()
    search = search.lower()
    return [to_card(row) for row in rows
            if search in (row["route"] + " " + row["code"]).lower()]


def get_flight(code):
    with closing(connect()) as db:
        row = db.execute(SELECT_FLIGHTS + " WHERE code = ?", (code,)).fetchone()
    return to_card(row) if row else None


def add_flight(code, route, day, time, price, capacity):
    """Рейс қосады. Мұндай код бұрыннан болса, False қайтарады."""
    try:
        with closing(connect()) as db, db:
            db.execute("INSERT INTO flights VALUES (?, ?, ?, ?, ?, ?)",
                       (code, route, day, time, price, capacity))
        return True
    except sqlite3.IntegrityError:
        return False


def get_taken_seats(code):
    with closing(connect()) as db:
        rows = db.execute("SELECT seat FROM bookings WHERE flight_code = ?", (code,))
        return {row["seat"] for row in rows}


def add_booking(code, passenger, seat):
    """Бронь қосады. Орын әлдеқашан алынған болса, False қайтарады."""
    try:
        with closing(connect()) as db, db:
            db.execute("INSERT INTO bookings (flight_code, passenger, seat) "
                       "VALUES (?, ?, ?)", (code, passenger, seat))
        return True
    except sqlite3.IntegrityError:
        return False


def get_bookings():
    with closing(connect()) as db:
        return db.execute("""
            SELECT bookings.id, bookings.passenger, bookings.seat,
                   flights.code, flights.route, flights.day, flights.time
            FROM bookings JOIN flights ON flights.code = bookings.flight_code
            ORDER BY bookings.id DESC""").fetchall()


def delete_booking(booking_id):
    with closing(connect()) as db, db:
        db.execute("DELETE FROM bookings WHERE id = ?", (booking_id,))
