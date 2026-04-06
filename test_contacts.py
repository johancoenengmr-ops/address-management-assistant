"""Tests for the contact management system."""

import os
import tempfile
import unittest

from db import ContactDatabase
from models import Contact


def make_db() -> ContactDatabase:
    """Create a ContactDatabase backed by a temporary file."""
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    return ContactDatabase(db_path=path)


class TestContactModel(unittest.TestCase):
    def test_full_name(self):
        c = Contact(first_name="Jane", last_name="Doe")
        self.assertEqual(c.full_name, "Jane Doe")

    def test_to_dict_keys(self):
        c = Contact(first_name="Jane", last_name="Doe", email="jane@example.com")
        d = c.to_dict()
        self.assertIn("first_name", d)
        self.assertIn("last_name", d)
        self.assertIn("email", d)
        self.assertEqual(d["email"], "jane@example.com")


class TestContactDatabase(unittest.TestCase):
    def setUp(self):
        self.db = make_db()

    def tearDown(self):
        os.unlink(self.db.db_path)

    # ------------------------------------------------------------------
    # Add / Get
    # ------------------------------------------------------------------

    def test_add_returns_contact_with_id(self):
        c = Contact(first_name="Alice", last_name="Smith", email="alice@example.com")
        saved = self.db.add(c)
        self.assertIsNotNone(saved.id)
        self.assertGreater(saved.id, 0)

    def test_get_existing_contact(self):
        c = Contact(first_name="Bob", last_name="Jones", phone="555-0100")
        saved = self.db.add(c)
        retrieved = self.db.get(saved.id)
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.first_name, "Bob")
        self.assertEqual(retrieved.phone, "555-0100")

    def test_get_nonexistent_returns_none(self):
        self.assertIsNone(self.db.get(99999))

    # ------------------------------------------------------------------
    # List all
    # ------------------------------------------------------------------

    def test_list_all_empty(self):
        self.assertEqual(self.db.list_all(), [])

    def test_list_all_sorted(self):
        self.db.add(Contact(first_name="Zara", last_name="Zebra"))
        self.db.add(Contact(first_name="Alice", last_name="Apple"))
        self.db.add(Contact(first_name="Bob", last_name="Apple"))
        contacts = self.db.list_all()
        self.assertEqual(contacts[0].last_name, "Apple")
        self.assertEqual(contacts[0].first_name, "Alice")
        self.assertEqual(contacts[1].last_name, "Apple")
        self.assertEqual(contacts[1].first_name, "Bob")
        self.assertEqual(contacts[2].last_name, "Zebra")

    # ------------------------------------------------------------------
    # Search
    # ------------------------------------------------------------------

    def test_search_by_first_name(self):
        self.db.add(Contact(first_name="Charlie", last_name="Brown"))
        results = self.db.search("Charlie")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].first_name, "Charlie")

    def test_search_by_email(self):
        self.db.add(Contact(first_name="Dana", last_name="White", email="dana@test.org"))
        results = self.db.search("dana@test")
        self.assertEqual(len(results), 1)

    def test_search_case_insensitive(self):
        self.db.add(Contact(first_name="Eve", last_name="Black"))
        results = self.db.search("eve")
        self.assertEqual(len(results), 1)

    def test_search_no_results(self):
        self.db.add(Contact(first_name="Frank", last_name="Green"))
        results = self.db.search("xyznotfound")
        self.assertEqual(results, [])

    # ------------------------------------------------------------------
    # Update
    # ------------------------------------------------------------------

    def test_update_existing_contact(self):
        c = self.db.add(Contact(first_name="Grace", last_name="Hill"))
        c.email = "grace@example.com"
        c.city = "Springfield"
        updated = self.db.update(c)
        self.assertTrue(updated)
        retrieved = self.db.get(c.id)
        self.assertEqual(retrieved.email, "grace@example.com")
        self.assertEqual(retrieved.city, "Springfield")

    def test_update_nonexistent_contact(self):
        c = Contact(first_name="Ghost", last_name="User", id=99999)
        updated = self.db.update(c)
        self.assertFalse(updated)

    def test_update_without_id_raises(self):
        c = Contact(first_name="No", last_name="Id")
        with self.assertRaises(ValueError):
            self.db.update(c)

    # ------------------------------------------------------------------
    # Delete
    # ------------------------------------------------------------------

    def test_delete_existing_contact(self):
        c = self.db.add(Contact(first_name="Hank", last_name="Marsh"))
        deleted = self.db.delete(c.id)
        self.assertTrue(deleted)
        self.assertIsNone(self.db.get(c.id))

    def test_delete_nonexistent_returns_false(self):
        deleted = self.db.delete(99999)
        self.assertFalse(deleted)

    # ------------------------------------------------------------------
    # Multiple contacts
    # ------------------------------------------------------------------

    def test_multiple_contacts_isolated(self):
        c1 = self.db.add(Contact(first_name="Iris", last_name="Lane"))
        c2 = self.db.add(Contact(first_name="Jack", last_name="Stone"))
        self.assertNotEqual(c1.id, c2.id)
        self.assertEqual(len(self.db.list_all()), 2)


if __name__ == "__main__":
    unittest.main()
