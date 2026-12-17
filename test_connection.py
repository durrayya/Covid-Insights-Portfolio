"""Verify that the configured SQL Server database is reachable."""
from db_connection import get_connection


def main():
    try:
        with get_connection() as connection:
            cursor = connection.cursor()
            cursor.execute("SELECT DB_NAME()")
            print(f"Connected successfully to: {cursor.fetchone()[0]}")
    except Exception as error:
        print(f"Connection failed: {error}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
