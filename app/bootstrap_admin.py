"""Create the first agency administrator.

Credentials are taken from environment variables (``F5_ADMIN_EMAIL``,
``F5_ADMIN_PASSWORD``, optionally ``F5_ADMIN_AGENCY_NAME``) or from
interactive prompts. They are never hardcoded and never written to a file.

This is a scaffold bootstrap only: do not rely on it once an agency exists.
If an admin account with the given email already exists, nothing is created.

Usage:
    F5_ADMIN_EMAIL=admin@example.com F5_ADMIN_PASSWORD=... python -m app.bootstrap_admin
    python -m app.bootstrap_admin   # prompts for email and password
"""

import getpass
import os
import sys

from sqlalchemy import select

from app.database import SessionLocal
from app.models import Agency, AgentAccount, AgentRole
from app.security import hash_password

DEFAULT_AGENCY_NAME = "F5 Agency"


def _prompt_email() -> str:
    while True:
        email = input("Admin email: ").strip().lower()
        if "@" in email:
            return email
        print("Enter a valid email address.")


def _prompt_password() -> str:
    while True:
        password = getpass.getpass("Admin password (min 8 characters): ")
        if len(password) >= 8:
            confirm = getpass.getpass("Confirm password: ")
            if confirm == password:
                return password
            print("Passwords do not match. Try again.")
        else:
            print("Password must be at least 8 characters.")


def main() -> int:
    """Create the first agency and its administrator. Returns a process exit code."""
    email = os.environ.get("F5_ADMIN_EMAIL", "").strip().lower() or _prompt_email()
    password = os.environ.get("F5_ADMIN_PASSWORD", "") or _prompt_password()
    if len(password) < 8:
        print("Password must be at least 8 characters.", file=sys.stderr)
        return 1
    agency_name = os.environ.get("F5_ADMIN_AGENCY_NAME", DEFAULT_AGENCY_NAME).strip()

    with SessionLocal() as db:
        existing = db.scalars(select(AgentAccount).where(AgentAccount.email == email)).first()
        if existing is not None:
            print(f"An agent account already exists for {email}; nothing created.")
            return 0

        agency = db.scalars(select(Agency).where(Agency.name == agency_name)).first()
        if agency is None:
            agency = Agency(name=agency_name)
            db.add(agency)
            db.flush()

        admin = AgentAccount(
            agency_id=agency.id,
            email=email,
            password_hash=hash_password(password),
            role=AgentRole.ADMIN.value,
            is_active=True,
        )
        db.add(admin)
        db.commit()
        print(f"Created admin {email} for agency '{agency.name}' (id {agency.id}).")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
