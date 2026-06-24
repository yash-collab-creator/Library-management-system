"""
main.py
-------
Application entry point. Run this file to launch the Library
Management System desktop app.

    cd src
    python main.py

The App class acts as a simple page controller: it owns one Tk root
window and swaps a single content Frame between Login / Register /
Admin Dashboard / Student Dashboard, rather than opening multiple
windows. This keeps window management simple and is a common,
interview-friendly pattern for Tkinter apps.
"""

import tkinter as tk
from tkinter import messagebox

from config import APP_NAME
from ui.styles import apply_styles
from ui.login_page import LoginPage
from ui.register_page import RegisterPage
from ui.admin_dashboard import AdminDashboard
from ui.student_dashboard import StudentDashboard


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_NAME)
        self.geometry("1150x700")
        self.minsize(1000, 620)

        apply_styles(self)

        self.container = tk.Frame(self, bg="#f4f6f8")
        self.container.pack(fill="both", expand=True)

        self.current_page = None
        self.show_login_page()

    # ------------------------------------------------------------------
    def _set_page(self, page_widget):
        if self.current_page is not None:
            self.current_page.destroy()
        self.current_page = page_widget
        self.current_page.pack(fill="both", expand=True)

    def show_login_page(self):
        self._set_page(LoginPage(self.container, self))

    def show_register_page(self):
        self._set_page(RegisterPage(self.container, self))

    def show_admin_dashboard(self, admin):
        self._set_page(AdminDashboard(self.container, self, admin))

    def show_student_dashboard(self, student):
        self._set_page(StudentDashboard(self.container, self, student))


def main():
    try:
        app = App()
        app.mainloop()
    except Exception as e:
        # Fall back to a message box so the user isn't left with a silent crash
        try:
            messagebox.showerror("Fatal Error", str(e))
        except Exception:
            print(f"Fatal Error: {e}")
        raise


if __name__ == "__main__":
    main()
