"""
ui/login_page.py
-----------------
Landing screen: lets a Student or the Admin log in, and links across
to the registration page for new students.
"""

import tkinter as tk
from tkinter import ttk

from config import COLORS, APP_NAME
from dao.student_dao import StudentDAO
from dao.admin_dao import AdminDAO
from ui.widgets import labeled_entry, error, info


class LoginPage(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, style="TFrame")
        self.controller = controller
        self.student_dao = StudentDAO()
        self.admin_dao = AdminDAO()

        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        wrapper = ttk.Frame(self, style="TFrame")
        wrapper.grid(row=0, column=0)

        ttk.Label(wrapper, text=APP_NAME, style="Heading.TLabel").pack(pady=(40, 4))
        ttk.Label(
            wrapper, text="Search, borrow and manage books — all in one place.",
            style="SubHeading.TLabel"
        ).pack(pady=(0, 24))

        card = ttk.Frame(wrapper, style="Card.TFrame", padding=24)
        card.pack()

        notebook = ttk.Notebook(card)
        notebook.pack()

        student_tab = ttk.Frame(notebook, style="Card.TFrame", padding=20)
        admin_tab = ttk.Frame(notebook, style="Card.TFrame", padding=20)
        notebook.add(student_tab, text="  Student Login  ")
        notebook.add(admin_tab, text="  Admin Login  ")

        self._build_student_tab(student_tab)
        self._build_admin_tab(admin_tab)

    # ------------------------------------------------------------------
    def _build_student_tab(self, frame):
        frame.columnconfigure(1, weight=1)
        self.s_email = labeled_entry(frame, "Email:", row=0, width=30)
        self.s_password = labeled_entry(frame, "Password:", row=1, show="*", width=30)

        btn_row = ttk.Frame(frame, style="Card.TFrame")
        btn_row.grid(row=2, column=0, columnspan=2, pady=(16, 4), sticky="we")

        ttk.Button(
            btn_row, text="Login", style="Primary.TButton",
            command=self._student_login
        ).pack(side="left", expand=True, fill="x", padx=(0, 6))

        link = ttk.Label(
            frame, text="New student? Register here", foreground=COLORS["accent"],
            background=COLORS["card_bg"], cursor="hand2", font=("Segoe UI", 9, "underline")
        )
        link.grid(row=3, column=0, columnspan=2, pady=(12, 0))
        link.bind("<Button-1>", lambda e: self.controller.show_register_page())

        frame.bind("<Return>", lambda e: self._student_login())

    def _build_admin_tab(self, frame):
        frame.columnconfigure(1, weight=1)
        self.a_username = labeled_entry(frame, "Username:", row=0, width=30)
        self.a_password = labeled_entry(frame, "Password:", row=1, show="*", width=30)

        ttk.Button(
            frame, text="Login", style="Primary.TButton", command=self._admin_login
        ).grid(row=2, column=0, columnspan=2, pady=(16, 4), sticky="we")

        ttk.Label(
            frame, text="Default: admin / admin123", style="Card.TLabel",
            foreground=COLORS["muted"], font=("Segoe UI", 8, "italic")
        ).grid(row=3, column=0, columnspan=2, pady=(8, 0))

        frame.bind("<Return>", lambda e: self._admin_login())

    # ------------------------------------------------------------------
    def _student_login(self):
        email = self.s_email.get().strip()
        password = self.s_password.get().strip()
        if not email or not password:
            error("Login Failed", "Please enter both email and password.")
            return

        student = self.student_dao.authenticate(email, password)
        if not student:
            error("Login Failed", "Invalid email or password.")
            return
        if student["status"] == "BLOCKED":
            error("Account Blocked", "Your account has been blocked. Please contact the library admin.")
            return

        self.controller.show_student_dashboard(student)

    def _admin_login(self):
        username = self.a_username.get().strip()
        password = self.a_password.get().strip()
        if not username or not password:
            error("Login Failed", "Please enter both username and password.")
            return

        admin = self.admin_dao.authenticate(username, password)
        if not admin:
            error("Login Failed", "Invalid admin credentials.")
            return

        self.controller.show_admin_dashboard(admin)
