"""Deprecated.

This project has been reverted to local-only SQLite storage.
The previous Turso/libsql connection test has been removed.
"""


def main() -> int:
    print("Cloud connection test removed. Local SQLite is used.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
