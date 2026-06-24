"""dao/admin_dao.py - data access for the admin/librarian account."""

from db_connection import Database
from utils import hash_password


class AdminDAO:
    def __init__(self):
        self.db = Database.get_instance()

    def authenticate(self, username: str, password: str):
        row = self.db.execute(
            "SELECT * FROM admin WHERE username = %s",
            (username,),
            fetch_one=True,
        )

        print("Entered Username:", username)
        print("Entered Password:", password)
        print("DB Row:", row)

        if row:
            print("DB Hash:", row["password_hash"])
            print("Generated Hash:", hash_password(password))

        if row and row["password_hash"] == hash_password(password):
            print("LOGIN SUCCESS")
            return row

        print("LOGIN FAILED")
        return None

    def get_by_id(self, admin_id: int):
        return self.db.execute(
            "SELECT * FROM admin WHERE admin_id = %s",
            (admin_id,),
            fetch_one=True
        )