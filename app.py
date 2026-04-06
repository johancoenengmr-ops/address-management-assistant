"""Command-line interface for the address/contact management assistant."""

import sys
from typing import Optional

from db import ContactDatabase
from models import Contact

# Single shared database instance used by the CLI helpers
_db: Optional[ContactDatabase] = None


def get_db() -> ContactDatabase:
    global _db
    if _db is None:
        _db = ContactDatabase()
    return _db


# ------------------------------------------------------------------
# Formatting helpers
# ------------------------------------------------------------------

SEPARATOR = "-" * 60


def _format_contact(contact: Contact) -> str:
    lines = [
        f"ID       : {contact.id}",
        f"Name     : {contact.full_name}",
    ]
    if contact.email:
        lines.append(f"Email    : {contact.email}")
    if contact.phone:
        lines.append(f"Phone    : {contact.phone}")
    addr_parts = filter(
        None,
        [
            contact.address,
            contact.city,
            contact.state,
            contact.zip_code,
            contact.country,
        ],
    )
    addr = ", ".join(addr_parts)
    if addr:
        lines.append(f"Address  : {addr}")
    if contact.notes:
        lines.append(f"Notes    : {contact.notes}")
    return "\n".join(lines)


def _prompt(label: str, default: Optional[str] = None) -> Optional[str]:
    display = f"{label} [{default}]" if default else label
    value = input(f"  {display}: ").strip()
    if not value:
        return default
    return value or None


# ------------------------------------------------------------------
# CLI commands
# ------------------------------------------------------------------

def cmd_add() -> None:
    print("\n=== Add New Contact ===")
    first_name = _prompt("First name")
    last_name = _prompt("Last name")
    if not first_name or not last_name:
        print("Error: first name and last name are required.")
        return
    contact = Contact(
        first_name=first_name,
        last_name=last_name,
        email=_prompt("Email"),
        phone=_prompt("Phone"),
        address=_prompt("Street address"),
        city=_prompt("City"),
        state=_prompt("State/Province"),
        zip_code=_prompt("ZIP / Postal code"),
        country=_prompt("Country"),
        notes=_prompt("Notes"),
    )
    contact = get_db().add(contact)
    print(f"\nContact saved with ID {contact.id}.")


def cmd_list() -> None:
    contacts = get_db().list_all()
    if not contacts:
        print("No contacts found.")
        return
    print(f"\n=== All Contacts ({len(contacts)}) ===")
    for c in contacts:
        print(SEPARATOR)
        print(_format_contact(c))
    print(SEPARATOR)


def cmd_search() -> None:
    query = input("\nSearch query: ").strip()
    if not query:
        print("Please enter a search term.")
        return
    results = get_db().search(query)
    if not results:
        print(f"No contacts matching '{query}'.")
        return
    print(f"\n=== Results for '{query}' ({len(results)}) ===")
    for c in results:
        print(SEPARATOR)
        print(_format_contact(c))
    print(SEPARATOR)


def cmd_view() -> None:
    try:
        contact_id = int(input("\nContact ID: ").strip())
    except ValueError:
        print("Invalid ID.")
        return
    contact = get_db().get(contact_id)
    if not contact:
        print(f"No contact with ID {contact_id}.")
        return
    print(f"\n{SEPARATOR}")
    print(_format_contact(contact))
    print(SEPARATOR)


def cmd_update() -> None:
    try:
        contact_id = int(input("\nContact ID to update: ").strip())
    except ValueError:
        print("Invalid ID.")
        return
    contact = get_db().get(contact_id)
    if not contact:
        print(f"No contact with ID {contact_id}.")
        return

    print(f"\n=== Update Contact: {contact.full_name} ===")
    print("(Press Enter to keep the current value.)\n")
    contact.first_name = _prompt("First name", contact.first_name) or contact.first_name
    contact.last_name = _prompt("Last name", contact.last_name) or contact.last_name
    contact.email = _prompt("Email", contact.email)
    contact.phone = _prompt("Phone", contact.phone)
    contact.address = _prompt("Street address", contact.address)
    contact.city = _prompt("City", contact.city)
    contact.state = _prompt("State/Province", contact.state)
    contact.zip_code = _prompt("ZIP / Postal code", contact.zip_code)
    contact.country = _prompt("Country", contact.country)
    contact.notes = _prompt("Notes", contact.notes)

    if get_db().update(contact):
        print(f"\nContact {contact_id} updated successfully.")
    else:
        print(f"\nFailed to update contact {contact_id}.")


def cmd_delete() -> None:
    try:
        contact_id = int(input("\nContact ID to delete: ").strip())
    except ValueError:
        print("Invalid ID.")
        return
    contact = get_db().get(contact_id)
    if not contact:
        print(f"No contact with ID {contact_id}.")
        return
    confirm = input(
        f"Delete '{contact.full_name}'? This cannot be undone. (yes/no): "
    ).strip().lower()
    if confirm != "yes":
        print("Deletion cancelled.")
        return
    if get_db().delete(contact_id):
        print(f"Contact {contact_id} deleted.")
    else:
        print(f"Failed to delete contact {contact_id}.")


# ------------------------------------------------------------------
# Main menu
# ------------------------------------------------------------------

MENU = """
Address Management Assistant
=============================
  1. List all contacts
  2. Search contacts
  3. View contact details
  4. Add new contact
  5. Update contact
  6. Delete contact
  0. Quit
"""

COMMANDS = {
    "1": cmd_list,
    "2": cmd_search,
    "3": cmd_view,
    "4": cmd_add,
    "5": cmd_update,
    "6": cmd_delete,
}


def main() -> None:
    print("Welcome to the Address Management Assistant!")
    while True:
        print(MENU)
        choice = input("Select an option: ").strip()
        if choice == "0":
            print("Goodbye!")
            sys.exit(0)
        handler = COMMANDS.get(choice)
        if handler:
            handler()
        else:
            print("Invalid option. Please try again.")


if __name__ == "__main__":
    main()
