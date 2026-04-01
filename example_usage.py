"""Example usage (local-only).

This project has been reverted to local-only SQLite storage.
"""

from database.db_manager import DatabaseManager


def main() -> int:
    db = DatabaseManager(db_path="pharmacy.db")
    settings = db.execute_query("SELECT * FROM settings")
    print(f"Settings rows: {len(settings)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
