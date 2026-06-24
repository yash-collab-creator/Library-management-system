"""
ui/register_page.py
--------------------
New-student self-registration form.
"""

from tkinter import ttk

from config import APP_NAME
from dao.student_dao import StudentDAO
from utils import is_valid_email, is_valid_phone
from ui.widgets import labeled_entry, error, info


class RegisterPage(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, style="TFrame")
        self.controller = controller
        self.student_dao = StudentDAO()

        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        wrapper = ttk.Frame(self, style="TFrame")
        wrapper.grid(row=0, column=0)

        ttk.Label(wrapper, text=f"{APP_NAME} — Student Registration", style="Heading.TLabel").pack(pady=(30, 16))

        card = ttk.Frame(wrapper, style="Card.TFrame", padding=24)
        card.pack()
        card.columnconfigure(1, weight=1)

        self.roll_no = labeled_entry(card, "Roll No:", row=0, width=32)
        self.full_name = labeled_entry(card, "Full Name:", row=1, width=32)
        self.email = labeled_entry(card, "Email:", row=2, width=32)
        self.phone = labeled_entry(card, "Phone:", row=3, width=32)
        self.course = labeled_entry(card, "Course (e.g. MCA):", row=4, width=32)
        self.address = labeled_entry(card, "Address:", row=5, width=32)
        self.password = labeled_entry(card, "Password:", row=6, show="*", width=32)
        self.confirm_password = labeled_entry(card, "Confirm Password:", row=7, show="*", width=32)

        btns = ttk.Frame(card, style="Card.TFrame")
        btns.grid(row=8, column=0, columnspan=2, pady=(18, 4), sticky="we")
        ttk.Button(btns, text="Register", style="Primary.TButton", command=self._register).pack(
            side="left", expand=True, fill="x", padx=(0, 6)
        )
        ttk.Button(btns, text="Back to Login", command=self.controller.show_login_page).pack(
            side="left", expand=True, fill="x"
        )

    def _register(self):
        roll_no = self.roll_no.get().strip()
        full_name = self.full_name.get().strip()
        email = self.email.get().strip()
        phone = self.phone.get().strip()
        course = self.course.get().strip()
        address = self.address.get().strip()
        password = self.password.get().strip()
        confirm = self.confirm_password.get().strip()

        if not all([roll_no, full_name, email, phone, password, confirm]):
            error("Registration Failed", "Please fill in all required fields.")
            return
        if not is_valid_email(email):
            error("Registration Failed", "Please enter a valid email address.")
            return
        if not is_valid_phone(phone):
            error("Registration Failed", "Phone number must be exactly 10 digits.")
            return
        if len(password) < 6:
            error("Registration Failed", "Password must be at least 6 characters.")
            return
        if password != confirm:
            error("Registration Failed", "Passwords do not match.")
            return
        if self.student_dao.roll_no_exists(roll_no):
            error("Registration Failed", "This roll number is already registered.")
            return
        if self.student_dao.email_exists(email):
            error("Registration Failed", "This email is already registered.")
            return

        self.student_dao.register(roll_no, full_name, email, password, phone, course, address)
        info("Success", "Registration successful! You can now log in.")
        self.controller.show_login_page()
