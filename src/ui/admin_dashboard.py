"""
ui/admin_dashboard.py
----------------------
Main admin screen. Sidebar swaps the content panel between:
  Dashboard | Manage Books | Issue / Return | Students | Borrow History | Settings
"""

import tkinter as tk
from tkinter import ttk

from config import COLORS
from dao.book_dao import BookDAO
from dao.student_dao import StudentDAO
from dao.borrow_dao import BorrowDAO
from utils import format_currency, is_overdue
from ui.widgets import StatCard, DataTable, labeled_entry, info, error, confirm


class AdminDashboard(ttk.Frame):
    def __init__(self, parent, controller, admin):
        super().__init__(parent, style="TFrame")
        self.controller = controller
        self.admin = admin
        self.book_dao = BookDAO()
        self.student_dao = StudentDAO()
        self.borrow_dao = BorrowDAO()

        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        self._build_sidebar()

        self.content = ttk.Frame(self, style="TFrame", padding=24)
        self.content.grid(row=0, column=1, sticky="nsew")

        self.nav_buttons = {}
        self.show_dashboard()

    # ------------------------------------------------------------------
    def _build_sidebar(self):
        sidebar = ttk.Frame(self, style="Sidebar.TFrame", width=220)
        sidebar.grid(row=0, column=0, sticky="ns")
        sidebar.grid_propagate(False)

        tk.Label(
            sidebar, text=f"👤 {self.admin['full_name']}", bg=COLORS["primary"], fg="white",
            font=("Segoe UI", 11, "bold"), wraplength=190, justify="left", pady=20
        ).pack(fill="x", padx=12)

        nav_items = [
            ("📊  Dashboard", self.show_dashboard),
            ("📚  Manage Books", self.show_books),
            ("🔄  Issue / Return", self.show_issue_return),
            ("🧑‍🎓  Students", self.show_students),
            ("🕑  Borrow History", self.show_history),
            ("⚠️  Overdue & Reminders", self.show_overdue),
            ("⚙️  Settings", self.show_settings),
        ]
        self._sidebar = sidebar
        self._nav_item_specs = nav_items
        self._nav_widgets = []
        for label, cmd in nav_items:
            btn = ttk.Button(sidebar, text=label, style="Sidebar.TButton", command=cmd)
            btn.pack(fill="x", padx=8, pady=2)
            self._nav_widgets.append(btn)

        ttk.Frame(sidebar, style="Sidebar.TFrame", height=20).pack()
        ttk.Button(
            sidebar, text="🚪  Logout", style="Sidebar.TButton",
            command=self.controller.show_login_page
        ).pack(fill="x", padx=8, pady=(20, 8), side="bottom")

    def _set_active_nav(self, index):
        for i, btn in enumerate(self._nav_widgets):
            label = self._nav_item_specs[i][0]
            btn.configure(style="SidebarActive.TButton" if i == index else "Sidebar.TButton")

    def _clear_content(self):
        for widget in self.content.winfo_children():
            widget.destroy()

    # ==================================================================
    # DASHBOARD (overview / KPIs)
    # ==================================================================
    def show_dashboard(self):
        self._set_active_nav(0)
        self._clear_content()
        stats = self.borrow_dao.dashboard_stats()

        ttk.Label(self.content, text="Dashboard Overview", style="Heading.TLabel").pack(anchor="w")
        ttk.Label(
            self.content, text="Live snapshot of the library's current state.", style="SubHeading.TLabel"
        ).pack(anchor="w", pady=(0, 20))

        cards = ttk.Frame(self.content, style="TFrame")
        cards.pack(fill="x")
        for i in range(4):
            cards.columnconfigure(i, weight=1)

        StatCard(cards, "Total Students", stats["total_students"], COLORS["accent"]).grid(
            row=0, column=0, sticky="we", padx=(0, 10)
        )
        StatCard(cards, "Total Book Copies", stats["total_books"], COLORS["success"]).grid(
            row=0, column=1, sticky="we", padx=10
        )
        StatCard(cards, "Currently Issued", stats["books_issued"], COLORS["warning"]).grid(
            row=0, column=2, sticky="we", padx=10
        )
        StatCard(cards, "Overdue Books", stats["overdue_count"], COLORS["danger"]).grid(
            row=0, column=3, sticky="we", padx=(10, 0)
        )

        ttk.Label(
            self.content, text=f"Pending fines to collect: {format_currency(float(stats['pending_fines']))}",
            style="SubHeading.TLabel"
        ).pack(anchor="w", pady=(20, 10))

        ttk.Label(self.content, text="Recently Issued Books", style="Heading.TLabel").pack(anchor="w", pady=(10, 8))
        table = DataTable(
            self.content,
            columns=["Student", "Roll No", "Book", "Issue Date", "Due Date"],
            widths=[150, 100, 220, 100, 100],
            height=8,
        )
        table.pack(fill="both", expand=True)
        rows = self.borrow_dao.get_active_issues()[:8]
        table.load(
            rows,
            lambda r: (r["student_name"], r["roll_no"], r["title"], r["issue_date"], r["due_date"]),
        )

    # ==================================================================
    # MANAGE BOOKS
    # ==================================================================
    def show_books(self):
        self._set_active_nav(1)
        self._clear_content()

        ttk.Label(self.content, text="Manage Books", style="Heading.TLabel").pack(anchor="w")
        ttk.Label(
            self.content, text="Add, edit, delete, and track your book catalog.", style="SubHeading.TLabel"
        ).pack(anchor="w", pady=(0, 16))

        body = ttk.Frame(self.content, style="TFrame")
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=0)
        body.rowconfigure(0, weight=1)

        # --- table (left) ---
        table_frame = ttk.Frame(body, style="TFrame")
        table_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 16))

        search_row = ttk.Frame(table_frame, style="TFrame")
        search_row.pack(fill="x", pady=(0, 8))
        ttk.Label(search_row, text="Search:").pack(side="left")
        search_entry = ttk.Entry(search_row, width=30)
        search_entry.pack(side="left", padx=8)

        self.book_table = DataTable(
            table_frame,
            columns=["ID", "Title", "Author", "Category", "Rack", "Total", "Available"],
            widths=[40, 220, 140, 110, 60, 50, 70],
            height=16,
        )
        self.book_table.pack(fill="both", expand=True)

        def refresh_books(keyword=""):
            rows = self.book_dao.search(keyword) if keyword else self.book_dao.get_all()
            self._books_cache = rows
            self.book_table.load(
                rows,
                lambda r: (
                    r["book_id"], r["title"], r["author"], r["category_name"] or "-",
                    r["rack_no"] or "-", r["total_copies"], r["available_copies"],
                ),
                row_tag=lambda r: "overdue" if r["available_copies"] == 0 else "",
            )

        ttk.Button(search_row, text="Search", style="Primary.TButton",
                   command=lambda: refresh_books(search_entry.get().strip())).pack(side="left")
        ttk.Button(search_row, text="Clear", command=lambda: (search_entry.delete(0, "end"), refresh_books())).pack(
            side="left", padx=6
        )

        # --- form (right) ---
        form = ttk.Frame(body, style="Card.TFrame", padding=18, width=320)
        form.grid(row=0, column=1, sticky="ns")

        ttk.Label(form, text="Book Details", style="Card.TLabel", font=("Segoe UI", 12, "bold")).grid(
            row=0, column=0, columnspan=2, pady=(0, 12), sticky="w"
        )

        self.book_id_var = tk.StringVar()
        f_isbn = labeled_entry(form, "ISBN:", row=1, width=24)
        f_title = labeled_entry(form, "Title:", row=2, width=24)
        f_author = labeled_entry(form, "Author:", row=3, width=24)

        ttk.Label(form, text="Category:").grid(row=4, column=0, sticky="w", pady=6)
        categories = self.book_dao.get_categories()
        cat_names = [c["category_name"] for c in categories]
        cat_var = tk.StringVar()
        cat_combo = ttk.Combobox(form, textvariable=cat_var, values=cat_names, width=22, state="readonly")
        cat_combo.grid(row=4, column=1, sticky="we", pady=6)

        f_publisher = labeled_entry(form, "Publisher:", row=5, width=24)
        f_year = labeled_entry(form, "Year:", row=6, width=24)
        f_rack = labeled_entry(form, "Rack No:", row=7, width=24)
        f_copies = labeled_entry(form, "Total Copies:", row=8, width=24)
        f_price = labeled_entry(form, "Price:", row=9, width=24)

        def cat_id_from_name(name):
            for c in categories:
                if c["category_name"] == name:
                    return c["category_id"]
            return None

        def clear_form():
            self.book_id_var.set("")
            for f in [f_isbn, f_title, f_author, f_publisher, f_year, f_rack, f_copies, f_price]:
                f.delete(0, "end")
            cat_var.set("")

        def load_selected():
            idx = self.book_table.get_selected_index()
            if idx is None:
                error("No Selection", "Please select a book from the table first.")
                return
            book = self._books_cache[idx]
            self.book_id_var.set(book["book_id"])
            clear_pairs = [
                (f_isbn, book["isbn"]), (f_title, book["title"]), (f_author, book["author"]),
                (f_publisher, book["publisher"]), (f_year, book["publish_year"]),
                (f_rack, book["rack_no"]), (f_copies, book["total_copies"]), (f_price, book["price"]),
            ]
            for widget, val in clear_pairs:
                widget.delete(0, "end")
                widget.insert(0, val if val is not None else "")
            cat_var.set(book["category_name"] or "")

        def save_book():
            title = f_title.get().strip()
            author = f_author.get().strip()
            if not title or not author:
                error("Validation Error", "Title and Author are required.")
                return
            try:
                total_copies = int(f_copies.get().strip() or 1)
                price = float(f_price.get().strip() or 0)
                year = int(f_year.get().strip()) if f_year.get().strip() else None
            except ValueError:
                error("Validation Error", "Copies/Price/Year must be numeric.")
                return

            category_id = cat_id_from_name(cat_var.get())
            isbn = f_isbn.get().strip() or None
            publisher = f_publisher.get().strip() or None
            rack = f_rack.get().strip() or None

            if self.book_id_var.get():
                try:
                    self.book_dao.update_book(
                        int(self.book_id_var.get()), title, author, category_id, publisher,
                        year, rack, total_copies, price
                    )
                except Exception as e:
                    error("Update Failed", f"Could not update book (it may have copies currently issued):\n{e}")
                    return
                info("Updated", "Book details updated successfully.")
            else:
                try:
                    self.book_dao.add_book(isbn, title, author, category_id, publisher, year, rack, total_copies, price)
                except Exception as e:
                    error("Add Failed", f"Could not add book:\n{e}")
                    return
                info("Added", "New book added to the catalog.")
            clear_form()
            refresh_books()

        def delete_book():
            idx = self.book_table.get_selected_index()
            if idx is None:
                error("No Selection", "Please select a book from the table first.")
                return
            book = self._books_cache[idx]
            if confirm("Confirm Delete", f"Delete '{book['title']}'? This cannot be undone."):
                try:
                    self.book_dao.delete_book(book["book_id"])
                except Exception as e:
                    error("Delete Failed", f"Could not delete this book (it may have borrow history):\n{e}")
                    return
                clear_form()
                refresh_books()

        btns = ttk.Frame(form, style="Card.TFrame")
        btns.grid(row=10, column=0, columnspan=2, pady=(16, 0), sticky="we")
        ttk.Button(btns, text="Load Selected", command=load_selected).pack(fill="x", pady=2)
        ttk.Button(btns, text="Save / Update", style="Primary.TButton", command=save_book).pack(fill="x", pady=2)
        ttk.Button(btns, text="Delete", style="Danger.TButton", command=delete_book).pack(fill="x", pady=2)
        ttk.Button(btns, text="Clear Form", command=clear_form).pack(fill="x", pady=2)

        refresh_books()

    # ==================================================================
    # ISSUE / RETURN
    # ==================================================================
    def show_issue_return(self):
        self._set_active_nav(2)
        self._clear_content()

        ttk.Label(self.content, text="Issue / Return Books", style="Heading.TLabel").pack(anchor="w")
        ttk.Label(
            self.content, text="Issue a new book to a student, or process a return.", style="SubHeading.TLabel"
        ).pack(anchor="w", pady=(0, 16))

        notebook = ttk.Notebook(self.content)
        notebook.pack(fill="both", expand=True)

        issue_tab = ttk.Frame(notebook, style="TFrame", padding=16)
        return_tab = ttk.Frame(notebook, style="TFrame", padding=16)
        notebook.add(issue_tab, text="  Issue Book  ")
        notebook.add(return_tab, text="  Return Book  ")

        self._build_issue_tab(issue_tab)
        self._build_return_tab(return_tab)

    def _build_issue_tab(self, frame):
        form = ttk.Frame(frame, style="Card.TFrame", padding=20)
        form.pack(anchor="n", fill="x")
        form.columnconfigure(1, weight=1)

        student_id_entry = labeled_entry(form, "Student Roll No or Email:", row=0, width=34)
        book_id_entry = labeled_entry(form, "Book ID or ISBN:", row=1, width=34)

        result_label = ttk.Label(frame, text="", style="SubHeading.TLabel", wraplength=600)
        result_label.pack(anchor="w", pady=12)

        def find_student():
            value = student_id_entry.get().strip()
            row = self.student_dao.db.execute(
                "SELECT * FROM students WHERE roll_no = %s OR email = %s",
                (value, value), fetch_one=True
            ) if hasattr(self.student_dao, "db") else None
            return row

        def find_book():
            value = book_id_entry.get().strip()
            row = self.book_dao.db.execute(
                "SELECT * FROM books WHERE book_id = %s OR isbn = %s",
                (value if value.isdigit() else -1, value), fetch_one=True
            )
            return row

        def do_issue():
            student = find_student()
            if not student:
                error("Not Found", "No student found with that roll no / email.")
                return
            book = find_book()
            if not book:
                error("Not Found", "No book found with that ID / ISBN.")
                return
            try:
                self.borrow_dao.issue_book(student["student_id"], book["book_id"], self.admin["admin_id"])
                result_label.config(
                    text=f"✔ '{book['title']}' issued to {student['full_name']} ({student['roll_no']}).",
                    foreground=COLORS["success"],
                )
                student_id_entry.delete(0, "end")
                book_id_entry.delete(0, "end")
            except ValueError as e:
                result_label.config(text=f"✘ {e}", foreground=COLORS["danger"])

        ttk.Button(form, text="Issue Book", style="Primary.TButton", command=do_issue).grid(
            row=2, column=0, columnspan=2, pady=(12, 0), sticky="we"
        )

    def _build_return_tab(self, frame):
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(1, weight=1)

        toolbar = ttk.Frame(frame, style="TFrame")
        toolbar.pack(fill="x", pady=(0, 8))
        ttk.Label(toolbar, text="Currently issued books — select a row, then click Return.").pack(side="left")

        table = DataTable(
            frame,
            columns=["Record ID", "Student", "Roll No", "Book", "Issue Date", "Due Date", "Days Overdue"],
            widths=[80, 140, 100, 220, 100, 100, 100],
            height=14,
        )
        table.pack(fill="both", expand=True)

        def refresh():
            rows = self.borrow_dao.get_active_issues()
            self._issued_cache = rows
            table.load(
                rows,
                lambda r: (
                    r["record_id"], r["student_name"], r["roll_no"], r["title"],
                    r["issue_date"], r["due_date"], max(r["days_overdue"], 0),
                ),
                row_tag=lambda r: "overdue" if r["days_overdue"] > 0 else ("due_soon" if r["days_overdue"] >= -2 else ""),
            )

        def do_return():
            idx = table.get_selected_index()
            if idx is None:
                error("No Selection", "Please select an issued book to return.")
                return
            record = self._issued_cache[idx]
            if confirm("Confirm Return", f"Mark '{record['title']}' as returned for {record['student_name']}?"):
                fine = self.borrow_dao.return_book(record["record_id"])
                if fine > 0:
                    info("Returned", f"Book returned. Fine due: {format_currency(fine)}")
                else:
                    info("Returned", "Book returned on time. No fine due.")
                refresh()

        btn_row = ttk.Frame(frame, style="TFrame")
        btn_row.pack(fill="x", pady=8)
        ttk.Button(btn_row, text="Return Selected Book", style="Success.TButton", command=do_return).pack(side="left")
        ttk.Button(btn_row, text="Refresh", command=refresh).pack(side="left", padx=8)

        refresh()

    # ==================================================================
    # STUDENTS
    # ==================================================================
    def show_students(self):
        self._set_active_nav(3)
        self._clear_content()

        ttk.Label(self.content, text="Manage Students", style="Heading.TLabel").pack(anchor="w")
        ttk.Label(
            self.content, text="View registered students, block/unblock accounts.", style="SubHeading.TLabel"
        ).pack(anchor="w", pady=(0, 16))

        search_row = ttk.Frame(self.content, style="TFrame")
        search_row.pack(fill="x", pady=(0, 8))
        ttk.Label(search_row, text="Search:").pack(side="left")
        search_entry = ttk.Entry(search_row, width=30)
        search_entry.pack(side="left", padx=8)

        table = DataTable(
            self.content,
            columns=["ID", "Roll No", "Name", "Email", "Phone", "Course", "Status", "Active Loans"],
            widths=[40, 90, 150, 190, 100, 80, 80, 90],
            height=16,
        )
        table.pack(fill="both", expand=True)

        def refresh(keyword=""):
            rows = self.student_dao.search(keyword) if keyword else self.student_dao.get_all()
            self._students_cache = rows
            table.load(
                rows,
                lambda r: (
                    r["student_id"], r["roll_no"], r["full_name"], r["email"], r["phone"],
                    r["course"] or "-", r["status"], self.student_dao.count_active_loans(r["student_id"]),
                ),
                row_tag=lambda r: "overdue" if r["status"] == "BLOCKED" else "",
            )

        ttk.Button(search_row, text="Search", style="Primary.TButton",
                   command=lambda: refresh(search_entry.get().strip())).pack(side="left")
        ttk.Button(search_row, text="Clear", command=lambda: (search_entry.delete(0, "end"), refresh())).pack(
            side="left", padx=6
        )

        def toggle_status(new_status):
            idx = table.get_selected_index()
            if idx is None:
                error("No Selection", "Please select a student first.")
                return
            student = self._students_cache[idx]
            self.student_dao.set_status(student["student_id"], new_status)
            refresh(search_entry.get().strip())

        btn_row = ttk.Frame(self.content, style="TFrame")
        btn_row.pack(fill="x", pady=8)
        ttk.Button(btn_row, text="Block Selected", style="Danger.TButton",
                   command=lambda: toggle_status("BLOCKED")).pack(side="left")
        ttk.Button(btn_row, text="Unblock Selected", style="Success.TButton",
                   command=lambda: toggle_status("ACTIVE")).pack(side="left", padx=8)

        refresh()

    # ==================================================================
    # BORROW HISTORY (all students)
    # ==================================================================
    def show_history(self):
        self._set_active_nav(4)
        self._clear_content()

        ttk.Label(self.content, text="Borrow History", style="Heading.TLabel").pack(anchor="w")
        ttk.Label(
            self.content, text="Complete record of every issue and return.", style="SubHeading.TLabel"
        ).pack(anchor="w", pady=(0, 16))

        table = DataTable(
            self.content,
            columns=["Student", "Roll No", "Book", "Issue Date", "Due Date", "Return Date", "Fine", "Status"],
            widths=[150, 90, 220, 95, 95, 95, 70, 90],
            height=20,
        )
        table.pack(fill="both", expand=True)

        rows = self.borrow_dao.get_full_history()
        table.load(
            rows,
            lambda r: (
                r["student_name"], r["roll_no"], r["title"], r["issue_date"], r["due_date"],
                r["return_date"] or "-", format_currency(float(r["fine_amount"])), r["status"],
            ),
            row_tag=lambda r: "overdue" if r["status"] == "ISSUED" and is_overdue(r["due_date"]) else "",
        )

    # ==================================================================
    # OVERDUE & REMINDERS
    # ==================================================================
    def show_overdue(self):
        self._set_active_nav(5)
        self._clear_content()

        ttk.Label(self.content, text="Overdue & Due-Soon Reminders", style="Heading.TLabel").pack(anchor="w")
        ttk.Label(
            self.content,
            text="Books past their due date, and books due within the next 2 days.",
            style="SubHeading.TLabel",
        ).pack(anchor="w", pady=(0, 16))

        ttk.Label(self.content, text="🔴 Overdue", style="Card.TLabel", font=("Segoe UI", 12, "bold")).pack(
            anchor="w", pady=(4, 4)
        )
        overdue_table = DataTable(
            self.content,
            columns=["Student", "Roll No", "Book", "Due Date", "Days Overdue", "Est. Fine"],
            widths=[150, 90, 220, 90, 100, 90],
            height=6,
        )
        overdue_table.pack(fill="x", pady=(0, 16))
        overdue_rows = self.borrow_dao.get_overdue()
        overdue_table.load(
            overdue_rows,
            lambda r: (r["student_name"], r["roll_no"], r["title"], r["due_date"],
                       r["days_overdue"], format_currency(float(r["estimated_fine"]))),
            row_tag=lambda r: "overdue",
        )

        ttk.Label(self.content, text="🟠 Due Within 2 Days", style="Card.TLabel", font=("Segoe UI", 12, "bold")).pack(
            anchor="w", pady=(4, 4)
        )
        soon_table = DataTable(
            self.content,
            columns=["Student", "Roll No", "Book", "Due Date"],
            widths=[150, 90, 220, 90],
            height=6,
        )
        soon_table.pack(fill="x")
        soon_rows = self.borrow_dao.get_due_soon(2)
        soon_table.load(
            soon_rows,
            lambda r: (r["student_name"], r["roll_no"], r["title"], r["due_date"]),
            row_tag=lambda r: "due_soon",
        )

    # ==================================================================
    # SETTINGS
    # ==================================================================
    def show_settings(self):
        self._set_active_nav(6)
        self._clear_content()

        ttk.Label(self.content, text="Library Settings", style="Heading.TLabel").pack(anchor="w")
        ttk.Label(
            self.content, text="Configure loan policy used for fine & due-date calculations.",
            style="SubHeading.TLabel"
        ).pack(anchor="w", pady=(0, 16))

        settings = self.borrow_dao.get_settings()
        form = ttk.Frame(self.content, style="Card.TFrame", padding=20)
        form.pack(anchor="w")
        form.columnconfigure(1, weight=1)

        loan_entry = labeled_entry(form, "Loan period (days):", row=0, width=20)
        loan_entry.insert(0, settings["loan_period_days"])
        fine_entry = labeled_entry(form, "Fine per day (Rs.):", row=1, width=20)
        fine_entry.insert(0, settings["fine_per_day"])
        max_entry = labeled_entry(form, "Max books per student:", row=2, width=20)
        max_entry.insert(0, settings["max_books_allowed"])

        def save():
            try:
                self.borrow_dao.update_settings(
                    int(loan_entry.get()), float(fine_entry.get()), int(max_entry.get())
                )
                info("Saved", "Library settings updated.")
            except ValueError:
                error("Validation Error", "Please enter valid numbers.")

        ttk.Button(form, text="Save Settings", style="Primary.TButton", command=save).grid(
            row=3, column=0, columnspan=2, pady=(16, 0), sticky="we"
        )
