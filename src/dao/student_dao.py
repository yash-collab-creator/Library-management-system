"""dao/student_dao.py - data access for student accounts."""

from db_connection import Database
from utils import hash_password


class StudentDAO:
    def __init__(self):
        self.db = Database.get_instance()

    def register(self, roll_no, full_name, email, password, phone, course, address):
        query = """
            INSERT INTO students (roll_no, full_name, email, password_hash, phone, course, address)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        params = (roll_no, full_name, email, hash_password(password), phone, course, address)
        return self.db.execute(query, params, commit=True)

    def authenticate(self, email: str, password: str):
        row = self.db.execute(
            "SELECT * FROM students WHERE email = %s", (email,), fetch_one=True
        )
        if row and row["password_hash"] == hash_password(password):
            return row
        return None

    def email_exists(self, email: str) -> bool:
        row = self.db.execute(
            "SELECT student_id FROM students WHERE email = %s", (email,), fetch_one=True
        )
        return row is not None

    def roll_no_exists(self, roll_no: str) -> bool:
        row = self.db.execute(
            "SELECT student_id FROM students WHERE roll_no = %s", (roll_no,), fetch_one=True
        )
        return row is not None

    def get_by_id(self, student_id: int):
        return self.db.execute(
            "SELECT * FROM students WHERE student_id = %s", (student_id,), fetch_one=True
        )

    def get_all(self):
        return self.db.execute(
            "SELECT * FROM students ORDER BY full_name", fetch=True
        )

    def search(self, keyword: str):
        query = """
            SELECT * FROM students
            WHERE full_name LIKE %s OR roll_no LIKE %s OR email LIKE %s
            ORDER BY full_name
        """
        like = f"%{keyword}%"
        return self.db.execute(query, (like, like, like), fetch=True)

    def set_status(self, student_id: int, status: str):
        return self.db.execute(
            "UPDATE students SET status = %s WHERE student_id = %s",
            (status, student_id),
            commit=True,
        )

    def update_profile(self, student_id, full_name, phone, course, address):
        query = """
            UPDATE students SET full_name = %s, phone = %s, course = %s, address = %s
            WHERE student_id = %s
        """
        return self.db.execute(query, (full_name, phone, course, address, student_id), commit=True)

    def count_active_loans(self, student_id: int) -> int:
        row = self.db.execute(
            "SELECT COUNT(*) AS cnt FROM borrow_records WHERE student_id = %s AND status = 'ISSUED'",
            (student_id,),
            fetch_one=True,
        )
        return row["cnt"] if row else 0

    def has_unpaid_fines(self, student_id: int) -> bool:
        row = self.db.execute(
            """SELECT COUNT(*) AS cnt FROM borrow_records
               WHERE student_id = %s AND fine_amount > 0 AND fine_paid = FALSE""",
            (student_id,),
            fetch_one=True,
        )
        return row["cnt"] > 0
