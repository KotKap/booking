from typing import Any, Dict, List, Optional
from datetime import datetime

from postgres_driver import PostgresDBDriver
from models.booking import Booking
from models.tables import DiningTable
from models.user import User


# --- Users CRUD ---
def create_user(db: PostgresDBDriver, user: User) -> Optional[int]:
    query = (
        "INSERT INTO users (email, first_name, last_name) "
        "VALUES (%s, %s, %s) RETURNING id"
    )
    rows = db.execute(query, (user.email, user.first_name, user.last_name), commit=True)
    return rows[0][0] if rows else None


def get_user(db: PostgresDBDriver, user_id: int) -> Optional[User]:
    rows = db.select("users", ["id", "email", "first_name", "last_name"], {"id": user_id})
    if not rows:
        return None
    _id, email, first_name, last_name = rows[0]
    return User(id=_id, email=email, first_name=first_name, last_name=last_name)


def list_users(db: PostgresDBDriver) -> List[User]:
    rows = db.select("users")
    return [User(id=r[0], email=r[1], first_name=r[2], last_name=r[3]) for r in rows]


def update_user(db: PostgresDBDriver, user_id: int, updates: Dict[str, Any]) -> None:
    db.update("users", updates, {"id": user_id})


def delete_user(db: PostgresDBDriver, user_id: int) -> None:
    db.delete("users", {"id": user_id})


# --- DiningTable CRUD ---
def create_table_record(db: PostgresDBDriver, table: DiningTable) -> Optional[int]:
    query = (
        "INSERT INTO tables (number, seats, status) VALUES (%s, %s, %s) RETURNING id"
    )
    rows = db.execute(query, (table.number, table.seats, table.status), commit=True)
    return rows[0][0] if rows else None


def get_table(db: PostgresDBDriver, table_id: int) -> Optional[DiningTable]:
    rows = db.select("tables", ["id", "number", "seats", "status"], {"id": table_id})
    if not rows:
        return None
    _id, number, seats, status = rows[0]
    return DiningTable(id=_id, number=number, seats=seats, status=status)


def list_tables(db: PostgresDBDriver) -> List[DiningTable]:
    rows = db.select("tables")
    return [DiningTable(id=r[0], number=r[1], seats=r[2], status=r[3]) for r in rows]


def update_table_record(db: PostgresDBDriver, table_id: int, updates: Dict[str, Any]) -> None:
    db.update("tables", updates, {"id": table_id})


def delete_table_record(db: PostgresDBDriver, table_id: int) -> None:
    db.delete("tables", {"id": table_id})


# --- Bookings CRUD ---
def create_booking(db: PostgresDBDriver, booking: Booking) -> Optional[int]:
    query = (
        "INSERT INTO bookings (user_id, table_id, start_time, end_time, status) "
        "VALUES (%s, %s, %s, %s, %s) RETURNING id"
    )
    rows = db.execute(
        query,
        (booking.user_id, booking.table_id, booking.start_time, booking.end_time, booking.status),
        commit=True,
    )
    return rows[0][0] if rows else None


def get_booking(db: PostgresDBDriver, booking_id: int) -> Optional[Booking]:
    rows = db.select(
        "bookings",
        ["id", "user_id", "table_id", "start_time", "end_time", "status"],
        {"id": booking_id},
    )
    if not rows:
        return None
    _id, user_id, table_id, start_time, end_time, status = rows[0]
    return Booking(id=_id, user_id=user_id, table_id=table_id, start_time=start_time, end_time=end_time, status=status)


def list_bookings(db: PostgresDBDriver) -> List[Booking]:
    rows = db.select("bookings")
    return [
        Booking(id=r[0], user_id=r[1], table_id=r[2], start_time=r[3], end_time=r[4], status=r[5])
        for r in rows
    ]


def update_booking(db: PostgresDBDriver, booking_id: int, updates: Dict[str, Any]) -> None:
    db.update("bookings", updates, {"id": booking_id})


def delete_booking(db: PostgresDBDriver, booking_id: int) -> None:
    db.delete("bookings", {"id": booking_id})


# --- Availability check ---
def is_table_available(db: PostgresDBDriver, table_id: int, start_time: datetime, end_time: datetime) -> bool:
    """Возвращает True, если столик свободен на указанный интервал времени."""
    query = (
        "SELECT id FROM bookings WHERE table_id = %s "
        "AND NOT (end_time <= %s OR start_time >= %s) "
        "AND status != %s LIMIT 1"
    )
    # считаем, что статус 'cancelled' не блокирует столик
    rows = db.execute(query, (table_id, start_time, end_time, "cancelled"))
    return len(rows) == 0


def create_all_tables(db: PostgresDBDriver) -> None:
    """Создает все таблицы приложения по моделям dataclass."""
    db.create_table(User)
    db.create_table(DiningTable)
    db.create_table(Booking)


def main():
    with PostgresDBDriver() as db:
        create_all_tables(db)


if __name__ == "__main__":
    main()