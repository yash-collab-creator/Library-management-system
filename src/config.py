"""
config.py
---------
Central place for configuration values. Edit DB_CONFIG to match your
local MySQL setup before running the application.

In a production app these would come from environment variables / a
.env file instead of being hard-coded — kept simple here for clarity.
"""

DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "",   # <-- change this
    "database": "library_management_system",
}


APP_NAME = "Library Management System"
APP_VERSION = "1.0.0"

# Business rules (mirrors the defaults seeded into fine_settings table)
DEFAULT_LOAN_PERIOD_DAYS = 14
DEFAULT_FINE_PER_DAY = 5.00
DEFAULT_MAX_BOOKS_PER_STUDENT = 3

# Due-date reminder window (show a warning if a book is due within N days)
DUE_SOON_WARNING_DAYS = 2

# Theme colors used across the UI
COLORS = {
    "primary": "#1f3a5f",
    "primary_light": "#2c5282",
    "accent": "#3182ce",
    "success": "#2f855a",
    "danger": "#c53030",
    "warning": "#dd6b20",
    "bg": "#f4f6f8",
    "card_bg": "#ffffff",
    "text": "#1a202c",
    "muted": "#718096",
}
