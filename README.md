# Address Management Assistant

A lightweight, SQLite-backed command-line application for managing your personal contact database.

## Features

- **Add** contacts with name, email, phone, full address, and notes
- **List** all contacts (sorted alphabetically by last name)
- **Search** contacts by name, email, phone, city, or notes (case-insensitive)
- **View** the full details of a single contact
- **Update** any field of an existing contact
- **Delete** contacts with a confirmation prompt

All data is stored locally in a `contacts.db` SQLite file — no external services required.

## Requirements

- Python 3.8 or later (standard library only, no third-party packages needed)

## Usage

```bash
python app.py
```

You will be presented with an interactive menu:

```
Address Management Assistant
=============================
  1. List all contacts
  2. Search contacts
  3. View contact details
  4. Add new contact
  5. Update contact
  6. Delete contact
  0. Quit
```

## Project Structure

| File | Description |
|------|-------------|
| `app.py` | Interactive CLI — entry point |
| `db.py` | `ContactDatabase` class — all SQLite CRUD operations |
| `models.py` | `Contact` dataclass — data model |
| `test_contacts.py` | Unit tests for models and database layer |

## Running Tests

```bash
python -m unittest test_contacts -v
```
