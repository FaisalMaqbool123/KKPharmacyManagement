"""Deprecated.

This project has been reverted to local-only SQLite storage.
Cloud/Turso sync has been removed.
"""


def main() -> int:
    print("Cloud sync has been removed. This app now uses local SQLite only.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
