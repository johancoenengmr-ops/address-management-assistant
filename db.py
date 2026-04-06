"""Database layer for the contact management system using SQLite."""

import sqlite3
from contextlib import contextmanager
from typing import Generator, List, Optional

from models import Contact

DEFAULT_DB_PATH = "contacts.db"


class ContactDatabase:
    """Manages a SQLite database of contacts."""

    def __init__(self, db_path: str = DEFAULT_DB_PATH):
        self.db_path = db_path
        self._init_db()

    @contextmanager
    def _connect(self) -> Generator[sqlite3.Connection, None, None]:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS contacts (
                    id        INTEGER PRIMARY KEY AUTOINCREMENT,
                    first_name TEXT NOT NULL,
                    last_name  TEXT NOT NULL,
                    email      TEXT,
                    phone      TEXT,
                    address    TEXT,
                    city       TEXT,
                    state      TEXT,
                    zip_code   TEXT,
                    country    TEXT,
                    notes      TEXT
                )
                """
            )

    # ------------------------------------------------------------------
    # CRUD operations
    # ------------------------------------------------------------------

    def add(self, contact: Contact) -> Contact:
        """Insert a new contact and return it with its assigned id."""
        with self._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO contacts
                    (first_name, last_name, email, phone, address,
                     city, state, zip_code, country, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    contact.first_name,
                    contact.last_name,
                    contact.email,
                    contact.phone,
                    contact.address,
                    contact.city,
                    contact.state,
                    contact.zip_code,
                    contact.country,
                    contact.notes,
                ),
            )
            contact.id = cursor.lastrowid
        return contact

    def get(self, contact_id: int) -> Optional[Contact]:
        """Retrieve a single contact by id, or None if not found."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM contacts WHERE id = ?", (contact_id,)
            ).fetchone()
        return _row_to_contact(row) if row else None

    def list_all(self) -> List[Contact]:
        """Return all contacts sorted by last name, then first name."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM contacts ORDER BY last_name, first_name"
            ).fetchall()
        return [_row_to_contact(r) for r in rows]

    def search(self, query: str) -> List[Contact]:
        """Case-insensitive search across name, email, phone, city and notes."""
        pattern = f"%{query}%"
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT * FROM contacts
                WHERE first_name LIKE ?
                   OR last_name  LIKE ?
                   OR email      LIKE ?
                   OR phone      LIKE ?
                   OR city       LIKE ?
                   OR notes      LIKE ?
                ORDER BY last_name, first_name
                """,
                (pattern, pattern, pattern, pattern, pattern, pattern),
            ).fetchall()
        return [_row_to_contact(r) for r in rows]

    def update(self, contact: Contact) -> bool:
        """Update an existing contact. Returns True if a row was changed."""
        if contact.id is None:
            raise ValueError("Cannot update a contact without an id.")
        with self._connect() as conn:
            cursor = conn.execute(
                """
                UPDATE contacts SET
                    first_name = ?,
                    last_name  = ?,
                    email      = ?,
                    phone      = ?,
                    address    = ?,
                    city       = ?,
                    state      = ?,
                    zip_code   = ?,
                    country    = ?,
                    notes      = ?
                WHERE id = ?
                """,
                (
                    contact.first_name,
                    contact.last_name,
                    contact.email,
                    contact.phone,
                    contact.address,
                    contact.city,
                    contact.state,
                    contact.zip_code,
                    contact.country,
                    contact.notes,
                    contact.id,
                ),
            )
        return cursor.rowcount > 0

    def delete(self, contact_id: int) -> bool:
        """Delete a contact by id. Returns True if a row was removed."""
        with self._connect() as conn:
            cursor = conn.execute(
                "DELETE FROM contacts WHERE id = ?", (contact_id,)
            )
        return cursor.rowcount > 0


# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------

def _row_to_contact(row: sqlite3.Row) -> Contact:
    return Contact(
        id=row["id"],
        first_name=row["first_name"],
        last_name=row["last_name"],
        email=row["email"],
        phone=row["phone"],
        address=row["address"],
        city=row["city"],
        state=row["state"],
        zip_code=row["zip_code"],
        country=row["country"],
        notes=row["notes"],
    )
