# 📚 Library Management System

A complete desktop **Library Management System** built with **Python (Tkinter)** for
the UI and **MySQL** for persistent storage. Built as an academic / portfolio
project — clean layered architecture (UI → DAO → Database), suitable for an
MCA resume and for walking an interviewer through end-to-end.

---

## ✨ Features

| Module | Description |
|---|---|
| 🔐 **Authentication** | Separate login flows for Students and Admin, with SHA-256 password hashing |
| 📝 **Student Registration** | Self-service sign-up with validation (email, phone, duplicate roll no/email checks) |
| 📚 **Book Management (Admin)** | Add / edit / delete books, manage categories, track total vs. available copies |
| 🔄 **Issue & Return** | Admin issues a book to a student (with business-rule checks) and processes returns |
| 💰 **Fine Calculation** | Automatic fine computation based on a configurable per-day rate and loan period |
| 🔍 **Search Books** | Search by title, author, or category (or all at once) — available to students and admin |
| 📊 **Admin Dashboard** | Live KPI cards: total students, total books, books issued, overdue count, pending fines |
| 🕑 **Borrow History** | Full audit trail of every issue/return, per student or library-wide |
| ⏰ **Due-Date Reminders** | Dashboard highlights overdue books and books due within 2 days (color-coded) |
| 🧑‍🎓 **Student Self-Service** | Students can view their active loans, history, fines, and update their profile |
| 🛡️ **Account Controls** | Admin can block/unblock student accounts; business rules prevent issuing to blocked/over-limit/fine-owing students |
| ⚙️ **Configurable Policy** | Loan period, fine-per-day, and max-books-per-student are editable from Admin → Settings |

---

## 🛠️ Tech Stack

- **Language:** Python 3.10+
- **GUI:** Tkinter / ttk (standard library — no extra GUI framework needed)
- **Database:** MySQL 8.0+
- **DB Driver:** `mysql-connector-python`
- **Architecture:** 3-layer — **UI (Tkinter pages)** → **DAO (Data Access Objects)** → **MySQL**

---

## 🗂️ Project Structure

```
library_management_system/
├── README.md
├── SETUP_GUIDE.md
├── requirements.txt
│
├── database/
│   └── schema.sql              # Full schema: tables, triggers, views, seed data
│
├── docs/
│   ├── ER_Diagram.png          # Rendered ER diagram
│   └── ER_Diagram.md           # Mermaid source + design notes
│
└── src/
    ├── main.py                 # Application entry point (page controller)
    ├── config.py                # DB credentials + app-wide constants/colors
    ├── db_connection.py        # MySQL connection pool (singleton) + query executor
    ├── utils.py                 # Password hashing, fine/date calculations, validation
    │
    ├── dao/                      # Data Access Objects — all SQL lives here
    │   ├── admin_dao.py
    │   ├── student_dao.py
    │   ├── book_dao.py
    │   └── borrow_dao.py        # Issue/return business rules + fine logic
    │
    └── ui/                       # Tkinter screens
        ├── styles.py             # Centralised ttk theming
        ├── widgets.py            # Reusable StatCard / DataTable / helpers
        ├── login_page.py
        ├── register_page.py
        ├── admin_dashboard.py     # Dashboard, Books, Issue/Return, Students, History, Settings
        └── student_dashboard.py   # My Books, Search, History, Fines, Profile
```

---

## 🧩 Architecture at a Glance

```
┌─────────────┐      ┌──────────────────┐      ┌──────────────────┐      ┌─────────┐
│  Tkinter UI │ ───▶ │  DAO Layer        │ ───▶ │  db_connection.py │ ───▶ │  MySQL  │
│  (ui/*.py)  │ ◀─── │  (dao/*.py)       │ ◀─── │  (pooled queries) │ ◀─── │         │
└─────────────┘      └──────────────────┘      └──────────────────┘      └─────────┘
```

- **UI layer** never writes raw SQL — it only calls DAO methods like
  `borrow_dao.issue_book(student_id, book_id, admin_id)`.
- **DAO layer** owns all SQL and business rules (e.g. "can't issue a book if
  the student has unpaid fines or has hit the max-books limit").
- **`db_connection.py`** uses a MySQL connection **pool** instead of opening
  a new connection per query — a common interview talking point.
- **Triggers** (`trg_after_issue`, `trg_after_return`) keep `available_copies`
  accurate at the database level, so it can never drift even if multiple
  parts of the app touch it.

---

## 🔑 Default Login Credentials (seed data)

| Role | Username / Email | Password |
|---|---|---|
| Admin | `admin` | `admin123` |
| Sample Student | `rahul.sharma@example.com` | `student123` |

> Change these immediately in a real deployment — see [SETUP_GUIDE.md](./SETUP_GUIDE.md).

---

## 🚀 Quick Start

```bash
# 1. Clone / copy the project, then:
cd library_management_system
pip install -r requirements.txt

# 2. Create the database
mysql -u root -p < database/schema.sql

# 3. Set your MySQL password in src/config.py

# 4. Run the app
cd src
python main.py
```

Full step-by-step instructions (including Linux `tkinter` install and
troubleshooting) are in **[SETUP_GUIDE.md](./SETUP_GUIDE.md)**.

---

## 🗄️ Database Schema Summary

6 tables: `admin`, `students`, `categories`, `books`, `borrow_records`,
`fine_settings` — plus 2 reporting views (`vw_active_issues`,
`vw_borrow_history`) and 2 triggers for stock-count integrity.
See **[docs/ER_Diagram.md](./docs/ER_Diagram.md)** for the full diagram and
design rationale.

---

## 💡 Possible Extensions (good interview talking points)

- Switch SHA-256 → `bcrypt`/`argon2` with per-user salts for password storage
- Add email/SMS due-date reminders via a scheduled job (e.g. `APScheduler`)
- Add book reservations / a waitlist queue when all copies are checked out
- Export borrow history / fine reports to PDF or Excel
- Add a barcode/ISBN scanner input mode for faster issue/return at the desk
- Move from a single shared `admin` account to role-based admin users with
  an audit log
- Containerize with Docker Compose (`app` + `mysql` services)

---

## 📄 License

This project was built for academic/portfolio use. Feel free to fork, modify,
and use it in your own coursework or resume projects.
