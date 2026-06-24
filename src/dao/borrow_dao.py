"""dao/borrow_dao.py - data access for issuing, returning books and history."""

from datetime import date

from db_connection import Database
from config import DEFAULT_LOAN_PERIOD_DAYS, DEFAULT_FINE_PER_DAY
from utils import calculate_due_date, calculate_fine


class BorrowDAO:
    def __init__(self):
        self.db = Database.get_instance()

    # ------------------------------------------------------------------
    # Settings
    # ------------------------------------------------------------------
    def get_settings(self):
        row = self.db.execute(
            "SELECT * FROM fine_settings WHERE setting_id = 1", fetch_one=True
        )
        return row or {
            "loan_period_days": DEFAULT_LOAN_PERIOD_DAYS,
            "fine_per_day": DEFAULT_FINE_PER_DAY,
            "max_books_allowed": 3,
        }

    def update_settings(self, loan_period_days, fine_per_day, max_books_allowed):
        query = """
            UPDATE fine_settings
            SET loan_period_days = %s, fine_per_day = %s, max_books_allowed = %s
            WHERE setting_id = 1
        """
        return self.db.execute(
            query, (loan_period_days, fine_per_day, max_books_allowed), commit=True
        )

    # ------------------------------------------------------------------
    # Issue
    # ------------------------------------------------------------------
    def issue_book(self, student_id, book_id, admin_id):
        """
        Issues a book to a student. Raises ValueError with a user-friendly
        message if business rules are violated (no stock, limit reached,
        unpaid fines, already holding this book, etc).
        Returns the new record_id on success.
        """
        settings = self.get_settings()

        book = self.db.execute(
            "SELECT * FROM books WHERE book_id = %s", (book_id,), fetch_one=True
        )
        if not book:
            raise ValueError("Book not found.")
        if book["available_copies"] <= 0:
            raise ValueError(f"'{book['title']}' has no available copies right now.")

        active_loans = self.db.execute(
            "SELECT COUNT(*) AS cnt FROM borrow_records WHERE student_id = %s AND status = 'ISSUED'",
            (student_id,),
            fetch_one=True,
        )["cnt"]
        if active_loans >= settings["max_books_allowed"]:
            raise ValueError(
                f"This student already has {active_loans} book(s) issued "
                f"(limit is {settings['max_books_allowed']})."
            )

        already_has = self.db.execute(
            """SELECT record_id FROM borrow_records
               WHERE student_id = %s AND book_id = %s AND status = 'ISSUED'""",
            (student_id, book_id),
            fetch_one=True,
        )
        if already_has:
            raise ValueError("This student already has a copy of this book issued.")

        unpaid = self.db.execute(
            """SELECT COUNT(*) AS cnt FROM borrow_records
               WHERE student_id = %s AND fine_amount > 0 AND fine_paid = FALSE""",
            (student_id,),
            fetch_one=True,
        )["cnt"]
        if unpaid > 0:
            raise ValueError("Student has unpaid fines. Please clear fines before issuing a new book.")

        issue_date = date.today()
        due_date = calculate_due_date(issue_date, settings["loan_period_days"])

        query = """
            INSERT INTO borrow_records (student_id, book_id, issue_date, due_date, status, issued_by)
            VALUES (%s, %s, %s, %s, 'ISSUED', %s)
        """
        # Trigger trg_after_issue automatically decrements available_copies
        return self.db.execute(query, (student_id, book_id, issue_date, due_date, admin_id), commit=True)

    # ------------------------------------------------------------------
    # Return
    # ------------------------------------------------------------------
    def return_book(self, record_id):
        """Marks a borrow record as returned and finalizes its fine."""
        record = self.db.execute(
            "SELECT * FROM borrow_records WHERE record_id = %s", (record_id,), fetch_one=True
        )
        if not record:
            raise ValueError("Borrow record not found.")
        if record["status"] == "RETURNED":
            raise ValueError("This book has already been returned.")

        settings = self.get_settings()
        return_date = date.today()
        fine = calculate_fine(record["due_date"], return_date, float(settings["fine_per_day"]))

        query = """
            UPDATE borrow_records
            SET return_date = %s, fine_amount = %s, status = 'RETURNED'
            WHERE record_id = %s
        """
        # Trigger trg_after_return automatically increments available_copies
        self.db.execute(query, (return_date, fine, record_id), commit=True)
        return fine

    def mark_fine_paid(self, record_id):
        return self.db.execute(
            "UPDATE borrow_records SET fine_paid = TRUE WHERE record_id = %s",
            (record_id,),
            commit=True,
        )

    # ------------------------------------------------------------------
    # Queries / Reports
    # ------------------------------------------------------------------
    def get_active_issues(self):
        return self.db.execute("SELECT * FROM vw_active_issues ORDER BY due_date", fetch=True)

    def get_active_issues_for_student(self, student_id):
        query = "SELECT * FROM vw_active_issues WHERE student_id = %s ORDER BY due_date"
        return self.db.execute(query, (student_id,), fetch=True)

    def get_history_for_student(self, student_id):
        query = """
            SELECT br.*, b.title, b.author
            FROM borrow_records br
            JOIN books b ON b.book_id = br.book_id
            WHERE br.student_id = %s
            ORDER BY br.issue_date DESC
        """
        return self.db.execute(query, (student_id,), fetch=True)

    def get_full_history(self):
        return self.db.execute("SELECT * FROM vw_borrow_history", fetch=True)

    def get_overdue(self):
        query = "SELECT * FROM vw_active_issues WHERE days_overdue > 0 ORDER BY days_overdue DESC"
        return self.db.execute(query, fetch=True)

    def get_due_soon(self, days=2):
        query = """
            SELECT * FROM vw_active_issues
            WHERE days_overdue BETWEEN -%s AND 0
            ORDER BY due_date
        """
        return self.db.execute(query, (days,), fetch=True)

    def dashboard_stats(self):
        stats = {}
        stats["total_students"] = self.db.execute(
            "SELECT COUNT(*) AS cnt FROM students", fetch_one=True
        )["cnt"]
        stats["total_books"] = self.db.execute(
            "SELECT COALESCE(SUM(total_copies),0) AS cnt FROM books", fetch_one=True
        )["cnt"]
        stats["books_issued"] = self.db.execute(
            "SELECT COUNT(*) AS cnt FROM borrow_records WHERE status = 'ISSUED'", fetch_one=True
        )["cnt"]
        stats["overdue_count"] = self.db.execute(
            "SELECT COUNT(*) AS cnt FROM borrow_records WHERE status = 'ISSUED' AND due_date < CURDATE()",
            fetch_one=True,
        )["cnt"]
        stats["pending_fines"] = self.db.execute(
            "SELECT COALESCE(SUM(fine_amount),0) AS total FROM borrow_records WHERE fine_paid = FALSE AND fine_amount > 0",
            fetch_one=True,
        )["total"]
        return stats
