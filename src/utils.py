"""
utils.py
--------
Small stateless helper functions shared across the UI modules.
"""

import hashlib
import re
from datetime import date, timedelta

from config import DEFAULT_LOAN_PERIOD_DAYS, DEFAULT_FINE_PER_DAY, DUE_SOON_WARNING_DAYS


def hash_password(plain_text: str) -> str:
    """SHA-256 hash. For a production system, prefer bcrypt/argon2 with a
    per-user salt - SHA-256 is used here to keep the dependency list short
    and the code easy to explain in an interview."""
    return hashlib.sha256(plain_text.encode("utf-8")).hexdigest()


def verify_password(plain_text: str, hashed: str) -> bool:
    return hash_password(plain_text) == hashed


def is_valid_email(email: str) -> bool:
    pattern = r"^[\w\.\-]+@[\w\-]+\.[a-zA-Z]{2,}$"
    return re.match(pattern, email or "") is not None


def is_valid_phone(phone: str) -> bool:
    return bool(re.match(r"^\d{10}$", phone or ""))


def calculate_due_date(issue_date: date, loan_period_days: int = DEFAULT_LOAN_PERIOD_DAYS) -> date:
    return issue_date + timedelta(days=loan_period_days)


def calculate_fine(due_date: date, return_date: date = None, fine_per_day: float = DEFAULT_FINE_PER_DAY) -> float:
    """
    Fine is charged only for days strictly after the due date.
    If the book hasn't been returned yet, fine is computed against today.
    """
    effective_return = return_date or date.today()
    overdue_days = (effective_return - due_date).days
    if overdue_days <= 0:
        return 0.0
    return round(overdue_days * fine_per_day, 2)


def days_until_due(due_date: date) -> int:
    """Negative number = overdue, 0 = due today, positive = days remaining."""
    return (due_date - date.today()).days


def is_due_soon(due_date: date) -> bool:
    remaining = days_until_due(due_date)
    return 0 <= remaining <= DUE_SOON_WARNING_DAYS


def is_overdue(due_date: date) -> bool:
    return days_until_due(due_date) < 0


def format_currency(amount: float) -> str:
    return f"Rs. {amount:,.2f}"


def truncate(text: str, length: int = 40) -> str:
    if text is None:
        return ""
    return text if len(text) <= length else text[: length - 1] + "…"
