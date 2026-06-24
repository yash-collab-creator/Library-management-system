"""dao/book_dao.py - data access for the book catalog."""

from db_connection import Database


class BookDAO:
    def __init__(self):
        self.db = Database.get_instance()

    def add_book(self, isbn, title, author, category_id, publisher, publish_year,
                 rack_no, total_copies, price):
        query = """
            INSERT INTO books (isbn, title, author, category_id, publisher,
                                publish_year, rack_no, total_copies, available_copies, price)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        params = (isbn, title, author, category_id, publisher, publish_year,
                   rack_no, total_copies, total_copies, price)
        return self.db.execute(query, params, commit=True)

    def update_book(self, book_id, title, author, category_id, publisher,
                     publish_year, rack_no, total_copies, price):
        # Keep available_copies consistent if total_copies changes
        query = """
            UPDATE books
            SET title = %s, author = %s, category_id = %s, publisher = %s,
                publish_year = %s, rack_no = %s,
                available_copies = available_copies + (%s - total_copies),
                total_copies = %s, price = %s
            WHERE book_id = %s
        """
        params = (title, author, category_id, publisher, publish_year, rack_no,
                   total_copies, total_copies, price, book_id)
        return self.db.execute(query, params, commit=True)

    def delete_book(self, book_id):
        return self.db.execute(
            "DELETE FROM books WHERE book_id = %s", (book_id,), commit=True
        )

    def get_by_id(self, book_id):
        query = """
            SELECT b.*, c.category_name FROM books b
            LEFT JOIN categories c ON c.category_id = b.category_id
            WHERE b.book_id = %s
        """
        return self.db.execute(query, (book_id,), fetch_one=True)

    def get_all(self):
        query = """
            SELECT b.*, c.category_name FROM books b
            LEFT JOIN categories c ON c.category_id = b.category_id
            ORDER BY b.title
        """
        return self.db.execute(query, fetch=True)

    def search(self, keyword="", category_id=None, search_by="all"):
        """
        search_by: 'title' | 'author' | 'category' | 'all'
        """
        base = """
            SELECT b.*, c.category_name FROM books b
            LEFT JOIN categories c ON c.category_id = b.category_id
            WHERE 1=1
        """
        params = []

        if keyword:
            like = f"%{keyword}%"
            if search_by == "title":
                base += " AND b.title LIKE %s"
                params.append(like)
            elif search_by == "author":
                base += " AND b.author LIKE %s"
                params.append(like)
            elif search_by == "category":
                base += " AND c.category_name LIKE %s"
                params.append(like)
            else:  # all
                base += " AND (b.title LIKE %s OR b.author LIKE %s OR c.category_name LIKE %s OR b.isbn LIKE %s)"
                params.extend([like, like, like, like])

        if category_id:
            base += " AND b.category_id = %s"
            params.append(category_id)

        base += " ORDER BY b.title"
        return self.db.execute(base, tuple(params), fetch=True)

    def get_categories(self):
        return self.db.execute("SELECT * FROM categories ORDER BY category_name", fetch=True)

    def add_category(self, category_name):
        return self.db.execute(
            "INSERT INTO categories (category_name) VALUES (%s)",
            (category_name,),
            commit=True,
        )

    def total_books_count(self):
        row = self.db.execute("SELECT COUNT(*) AS cnt, SUM(total_copies) AS copies FROM books", fetch_one=True)
        return row

    def low_stock_books(self, threshold=1):
        query = "SELECT * FROM books WHERE available_copies <= %s ORDER BY available_copies"
        return self.db.execute(query, (threshold,), fetch=True)
