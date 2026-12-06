"""Assign the existing, explicitly identified pilot account to the Admin group."""
import argparse
from uuid import UUID

from .database import connect
from .settings import Settings


def bootstrap(settings: Settings, user_id: UUID, tenant_id: UUID, issuer: str) -> None:
    with connect(settings) as db:
        if db.execute("SELECT current_user AS name").fetchone()["name"] != "investalo_migration":
            raise ValueError("Bootstrap requires investalo_migration")
        db.execute("SELECT pg_advisory_xact_lock(724809363)")
        row = db.execute(
            "SELECT g.group_name FROM platform.users u JOIN platform.memberships m ON m.user_id=u.id "
            "LEFT JOIN platform.user_groups g ON g.user_id=u.id "
            "WHERE u.id=%s AND u.oidc_issuer=%s AND u.active AND m.tenant_id=%s AND m.active AND m.role='owner'",
            (user_id, issuer, tenant_id),
        ).fetchone()
        if row is None or row["group_name"] not in (None, "admin"):
            raise ValueError("Original pilot owner identity mismatch")
        if row["group_name"] == "admin":
            return
        if db.execute("SELECT 1 FROM platform.user_groups LIMIT 1").fetchone():
            raise ValueError("User management already bootstrapped")
        db.execute("INSERT INTO platform.user_groups(user_id,group_name,changed_by) VALUES (%s,'admin',%s)",
                   (user_id, user_id))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--user-id", required=True, type=UUID)
    parser.add_argument("--tenant-id", required=True, type=UUID)
    parser.add_argument("--issuer", required=True)
    bootstrap(Settings.from_environment(), **vars(parser.parse_args()))
    print("Existing pilot assigned to Admin group.")


if __name__ == "__main__":
    main()
