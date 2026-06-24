"""
db_connection.py
----------------
Single place that knows how to talk to MySQL. Every other module goes
through Database.get_instance() so we don't open a fresh connection
per query.
"""

import sys
import mysql.connector
from mysql.connector import Error, pooling

from config import DB_CONFIG


class Database:
    """Thin wrapper around a MySQL connection pool (Singleton)."""

    _instance = None

    def __init__(self):
        try:
            self.pool = pooling.MySQLConnectionPool(
                pool_name="lms_pool",
                pool_size=5,
                **DB_CONFIG,
            )
        except Error as e:
            print(f"[FATAL] Could not connect to MySQL: {e}")
            print("Check that MySQL is running and config.py has the right credentials.")
            sys.exit(1)

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = Database()
        return cls._instance

    def get_connection(self):
        return self.pool.get_connection()

    def execute(self, query, params=None, fetch=False, fetch_one=False, commit=False):
        """
        Generic query runner.

        fetch      -> returns list of dict rows
        fetch_one  -> returns a single dict row (or None)
        commit     -> commits the transaction (for INSERT/UPDATE/DELETE)

        Returns the new row's lastrowid when commit=True and it's an INSERT,
        otherwise the row count affected.
        """
        conn = None
        cursor = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute(query, params or ())

            if fetch_one:
                result = cursor.fetchone()
                return result
            if fetch:
                result = cursor.fetchall()
                return result
            if commit:
                conn.commit()
                return cursor.lastrowid if cursor.lastrowid else cursor.rowcount

            return None
        except Error as e:
            if conn:
                conn.rollback()
            raise e
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    def call_many(self, statements):
        """Run several statements in one transaction. statements = [(sql, params), ...]"""
        conn = None
        cursor = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            for sql, params in statements:
                cursor.execute(sql, params or ())
            conn.commit()
            return True
        except Error as e:
            if conn:
                conn.rollback()
            raise e
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()


def test_connection():
    """Quick smoke test - run `python db_connection.py` to verify setup."""
    try:
        db = Database.get_instance()
        row = db.execute("SELECT VERSION() AS version", fetch_one=True)
        print(f"Connected successfully. MySQL version: {row['version']}")
    except Exception as e:
        print(f"Connection failed: {e}")


if __name__ == "__main__":
    test_connection()
