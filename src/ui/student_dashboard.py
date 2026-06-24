"""
ui/student_dashboard.py
------------------------
Main student screen. Sidebar swaps between:
  My Books | Search Books | Borrow History | Fines | Profile
"""

import tkinter as tk
from tkinter import ttk

from config import COLORS
from dao.book_dao import BookDAO
from dao.student_dao import StudentDAO
from dao.borrow_dao import BorrowDAO
from utils import format_currency, is_valid_phone
from ui.widgets import StatCard, DataTable, labeled_entry, info, error


class StudentDashboard(ttk.Frame):
    def __init__(self, parent, controller, student):
        super().__init__(parent, style="TFrame")
        self.controller = controller
        self.student = student
        self.book_dao = BookDAO()
        self.student_dao = StudentDAO()
        self.borrow_dao = BorrowDAO()

        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        self._build_sidebar()

        self.content = ttk.Frame(self, style="TFrame", padding=24)
        self.content.grid(row=0, column=1, sticky="nsew")

        self.show_my_books()

    # ------------------------------------------------------------------
    def _build_sidebar(self):
        sidebar = ttk.Frame(self, style="Sidebar.TFrame", width=220)
        sidebar.grid(row=0, column=0, sticky="ns")
        sidebar.grid_propagate(False)

        tk.Label(
            sidebar, text=f"🎓 {self.student['full_name']}\n{self.student['roll_no']}",
            bg=COLORS["primary"], fg="white", font=("Segoe UI", 11, "bold"),
            wraplength=190, justify="left", pady=20
        ).pack(fill="x", padx=12)

        nav_items = [
            ("📖  My Borrowed Books", self.show_my_books),
            ("🔍  Search & Browse Books", self.show_search),
            ("🕑  Borrow History", self.show_history),
            ("💰  Fines", self.show_fines),
            ("⚙️  My Profile", self.show_profile),
        ]
        self._nav_item_specs = nav_items
        self._nav_widgets = []
        for label, cmd in nav_items:
            btn = ttk.Button(sidebar, text=label, style="Sidebar.TButton", command=cmd)
            btn.pack(fill="x", padx=8, pady=2)
            self._nav_widgets.append(btn)

        ttk.Button(
            sidebar, text="🚪  Logout", style="Sidebar.TButton", command=self.controller.show_login_page
        ).pack(fill="x", padx=8, pady=(20, 8), side="bottom")

    def _set_active_nav(self, index):
        for i, btn in enumerate(self._nav_widgets):
            btn.configure(style="SidebarActive.TButton" if i == index else "Sidebar.TButton")

    def _clear_content(self):
        for widget in self.content.winfo_children():
            widget.destroy()

    # ==================================================================
    # MY BORROWED BOOKS (+ due-date reminders)
    # ==================================================================
    def show_my_books(self):
        self._set_active_nav(0)
        self._clear_content()
        sid = self.student["student_id"]

        ttk.Label(self.content, text="My Borrowed Books", style="Heading.TLabel").pack(anchor="w")
        ttk.Label(
            self.content, text="Books currently issued to you, with due dates.", style="SubHeading.TLabel"
        ).pack(anchor="w", pady=(0, 16))

        rows = self.borrow_dao.get_active_issues_for_student(sid)
        settings = self.borrow_dao.get_settings()

        cards = ttk.Frame(self.content, style="TFrame")
        cards.pack(fill="x", pady=(0, 16))
        for i in range(3):
            cards.columnconfigure(i, weight=1)
        overdue_count = sum(1 for r in rows if r["days_overdue"] > 0)
        due_soon_count = sum(1 for r in rows if -2 <= r["days_overdue"] <= 0)

        StatCard(cards, "Books Issued", len(rows), COLORS["accent"]).grid(row=0, column=0, sticky="we", padx=(0, 10))
        StatCard(cards, "Due Soon", due_soon_count, COLORS["warning"]).grid(row=0, column=1, sticky="we", padx=10)
        StatCard(cards, "Overdue", overdue_count, COLORS["danger"]).grid(row=0, column=2, sticky="we", padx=(10, 0))

        if overdue_count:
            ttk.Label(
                self.content,
                text=f"⚠ You have {overdue_count} overdue book(s). Fines are accruing at "
                     f"{format_currency(float(settings['fine_per_day']))}/day. Please return them soon.",
                foreground=COLORS["danger"], background=COLORS["bg"], font=("Segoe UI", 10, "bold"),
                wraplength=700,
            ).pack(anchor="w", pady=(0, 10))
        elif due_soon_count:
            ttk.Label(
                self.content,
                text=f"🔔 Reminder: {due_soon_count} book(s) due within the next 2 days.",
                foreground=COLORS["warning"], background=COLORS["bg"], font=("Segoe UI", 10, "bold"),
                wraplength=700,
            ).pack(anchor="w", pady=(0, 10))

        table = DataTable(
            self.content,
            columns=["Book", "Author", "Issue Date", "Due Date", "Status"],
            widths=[230, 160, 100, 100, 120],
            height=14,
        )
        table.pack(fill="both", expand=True)

        def status_text(r):
            if r["days_overdue"] > 0:
                return f"Overdue by {r['days_overdue']}d"
            if r["days_overdue"] >= -2:
                return "Due soon"
            return "On time"

        table.load(
            rows,
            lambda r: (r["title"], r["author"], r["issue_date"], r["due_date"], status_text(r)),
            row_tag=lambda r: "overdue" if r["days_overdue"] > 0 else ("due_soon" if r["days_overdue"] >= -2 else "ok"),
        )

        if len(rows) >= settings["max_books_allowed"]:
            ttk.Label(
                self.content,
                text=f"You've reached the maximum of {settings['max_books_allowed']} books. "
                     f"Return a book before borrowing another.",
                style="SubHeading.TLabel",
            ).pack(anchor="w", pady=(10, 0))

    # ==================================================================
    # SEARCH & BROWSE
    # ==================================================================
    def show_search(self):
        self._set_active_nav(1)
        self._clear_content()

        ttk.Label(self.content, text="Search & Browse Books", style="Heading.TLabel").pack(anchor="w")
        ttk.Label(
            self.content, text="Find books by title, author, or category.", style="SubHeading.TLabel"
        ).pack(anchor="w", pady=(0, 16))

        toolbar = ttk.Frame(self.content, style="TFrame")
        toolbar.pack(fill="x", pady=(0, 12))

        keyword_entry = ttk.Entry(toolbar, width=32)
        keyword_entry.pack(side="left", padx=(0, 8))
        keyword_entry.insert(0, "")

        search_by_var = tk.StringVar(value="all")
        ttk.Combobox(
            toolbar, textvariable=search_by_var, state="readonly", width=12,
            values=["all", "title", "author", "category"],
        ).pack(side="left", padx=(0, 8))

        table = DataTable(
            self.content,
            columns=["Title", "Author", "Category", "Publisher", "Year", "Rack", "Available"],
            widths=[210, 150, 120, 130, 60, 60, 80],
            height=16,
        )

        def do_search():
            keyword = keyword_entry.get().strip()
            rows = self.book_dao.search(keyword=keyword, search_by=search_by_var.get())
            table.load(
                rows,
                lambda r: (
                    r["title"], r["author"], r["category_name"] or "-", r["publisher"] or "-",
                    r["publish_year"] or "-", r["rack_no"] or "-", r["available_copies"],
                ),
                row_tag=lambda r: "overdue" if r["available_copies"] == 0 else "",
            )

        ttk.Button(toolbar, text="Search", style="Primary.TButton", command=do_search).pack(side="left")
        ttk.Button(
            toolbar, text="Show All",
            command=lambda: (keyword_entry.delete(0, "end"), do_search())
        ).pack(side="left", padx=8)

        keyword_entry.bind("<Return>", lambda e: do_search())
        table.pack(fill="both", expand=True)

        ttk.Label(
            self.content,
            text="Note: visit the library desk to have a book issued to your account.",
            style="SubHeading.TLabel",
        ).pack(anchor="w", pady=(10, 0))

        do_search()  # initial load - show everything

    # ==================================================================
    # BORROW HISTORY
    # ==================================================================
    def show_history(self):
        self._set_active_nav(2)
        self._clear_content()
        sid = self.student["student_id"]

        ttk.Label(self.content, text="My Borrow History", style="Heading.TLabel").pack(anchor="w")
        ttk.Label(
            self.content, text="All books you have ever borrowed.", style="SubHeading.TLabel"
        ).pack(anchor="w", pady=(0, 16))

        table = DataTable(
            self.content,
            columns=["Book", "Author", "Issue Date", "Due Date", "Return Date", "Fine", "Status"],
            widths=[210, 150, 95, 95, 95, 70, 90],
            height=18,
        )
        table.pack(fill="both", expand=True)

        rows = self.borrow_dao.get_history_for_student(sid)
        table.load(
            rows,
            lambda r: (
                r["title"], r["author"], r["issue_date"], r["due_date"],
                r["return_date"] or "-", format_currency(float(r["fine_amount"])), r["status"],
            ),
        )

    # ==================================================================
    # FINES
    # ==================================================================
    def show_fines(self):
        self._set_active_nav(3)
        self._clear_content()
        sid = self.student["student_id"]

        ttk.Label(self.content, text="My Fines", style="Heading.TLabel").pack(anchor="w")
        ttk.Label(
            self.content, text="Outstanding and paid fines from late returns.", style="SubHeading.TLabel"
        ).pack(anchor="w", pady=(0, 16))

        history = self.borrow_dao.get_history_for_student(sid)
        fine_rows = [r for r in history if float(r["fine_amount"]) > 0]
        total_unpaid = sum(float(r["fine_amount"]) for r in fine_rows if not r["fine_paid"])

        StatCard(self.content, "Total Unpaid Fines", format_currency(total_unpaid), COLORS["danger"]).pack(
            anchor="w", pady=(0, 16)
        )

        table = DataTable(
            self.content,
            columns=["Book", "Due Date", "Return Date", "Fine Amount", "Paid?"],
            widths=[230, 100, 100, 100, 80],
            height=14,
        )
        table.pack(fill="both", expand=True)
        table.load(
            fine_rows,
            lambda r: (r["title"], r["due_date"], r["return_date"] or "-",
                       format_currency(float(r["fine_amount"])), "Yes" if r["fine_paid"] else "No"),
            row_tag=lambda r: "ok" if r["fine_paid"] else "overdue",
        )

        ttk.Label(
            self.content, text="Please pay outstanding fines at the library desk to clear your record.",
            style="SubHeading.TLabel",
        ).pack(anchor="w", pady=(10, 0))

    # ==================================================================
    # PROFILE
    # ==================================================================
    def show_profile(self):
        self._set_active_nav(4)
        self._clear_content()

        ttk.Label(self.content, text="My Profile", style="Heading.TLabel").pack(anchor="w")
        ttk.Label(
            self.content, text="Update your contact details.", style="SubHeading.TLabel"
        ).pack(anchor="w", pady=(0, 16))

        form = ttk.Frame(self.content, style="Card.TFrame", padding=20)
        form.pack(anchor="w")
        form.columnconfigure(1, weight=1)

        ttk.Label(form, text="Roll No:").grid(row=0, column=0, sticky="w", pady=6)
        ttk.Label(form, text=self.student["roll_no"], style="Card.TLabel", font=("Segoe UI", 10, "bold")).grid(
            row=0, column=1, sticky="w", pady=6
        )
        ttk.Label(form, text="Email:").grid(row=1, column=0, sticky="w", pady=6)
        ttk.Label(form, text=self.student["email"], style="Card.TLabel", font=("Segoe UI", 10, "bold")).grid(
            row=1, column=1, sticky="w", pady=6
        )

        name_entry = labeled_entry(form, "Full Name:", row=2, width=28)
        name_entry.insert(0, self.student["full_name"])
        phone_entry = labeled_entry(form, "Phone:", row=3, width=28)
        phone_entry.insert(0, self.student["phone"] or "")
        course_entry = labeled_entry(form, "Course:", row=4, width=28)
        course_entry.insert(0, self.student["course"] or "")
        address_entry = labeled_entry(form, "Address:", row=5, width=28)
        address_entry.insert(0, self.student["address"] or "")

        def save():
            phone = phone_entry.get().strip()
            if not is_valid_phone(phone):
                error("Validation Error", "Phone number must be exactly 10 digits.")
                return
            self.student_dao.update_profile(
                self.student["student_id"], name_entry.get().strip(), phone,
                course_entry.get().strip(), address_entry.get().strip(),
            )
            self.student = self.student_dao.get_by_id(self.student["student_id"])
            info("Saved", "Profile updated successfully.")

        ttk.Button(form, text="Save Changes", style="Primary.TButton", command=save).grid(
            row=6, column=0, columnspan=2, pady=(16, 0), sticky="we"
        )
