# 🛠️ Setup Guide

This guide walks through getting the Library Management System running from
a completely fresh machine. It assumes basic comfort with a terminal but
explains every command.

---

## 1. Prerequisites

| Requirement | Notes |
|---|---|
| Python 3.10+ | Check with `python3 --version` |
| MySQL Server 8.0+ | Community Server is fine: https://dev.mysql.com/downloads/mysql/ |
| `pip` | Ships with Python |
| Tkinter | Ships with Python on Windows/macOS. On some Linux distros it's a separate package — see step 3 |

---

## 2. Get the project files

Unzip / copy the `library_management_system` folder anywhere on your machine,
e.g. `~/projects/library_management_system`.

---

## 3. Install Python dependencies

```bash
cd library_management_system
pip install -r requirements.txt
```

This installs `mysql-connector-python`, the driver the app uses to talk to MySQL.

### Linux only — installing Tkinter

Tkinter is part of the Python standard library but some Linux distros split
it into a separate OS package:

```bash
# Debian/Ubuntu
sudo apt-get install python3-tk

# Fedora
sudo dnf install python3-tkinter

# Arch
sudo pacman -S tk
```

Verify it works:

```bash
python3 -c "import tkinter; print('Tkinter OK')"
```

---

## 4. Create the MySQL database

The schema script creates the database, all tables, triggers, views, and
seed data (sample books, a sample student, and the admin account) in one go.

```bash
mysql -u root -p < database/schema.sql
```

You'll be prompted for your MySQL root password. If it succeeds, there's no
output — that's normal.

### Verify it worked

```bash
mysql -u root -p -e "USE library_management_system; SHOW TABLES;"
```

You should see:

```
+-------------------------------------+
| Tables_in_library_management_system |
+-------------------------------------+
| admin                               |
| books                               |
| borrow_records                      |
| categories                          |
| fine_settings                       |
| students                            |
+-------------------------------------+
```

---

## 5. Configure the database connection

Open `src/config.py` and update `DB_CONFIG` with your MySQL credentials:

```python
DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "your_actual_mysql_password",   # <-- change this
    "database": "library_management_system",
}
```

> **Tip for a cleaner setup:** instead of using `root`, create a dedicated
> MySQL user scoped to this database:
> ```sql
> CREATE USER 'lms_user'@'localhost' IDENTIFIED BY 'a_strong_password';
> GRANT ALL PRIVILEGES ON library_management_system.* TO 'lms_user'@'localhost';
> FLUSH PRIVILEGES;
> ```
> Then use `lms_user` / `a_strong_password` in `config.py`.

---

## 6. Test the database connection

```bash
cd src
python db_connection.py
```

Expected output:

```
Connected successfully. MySQL version: 8.0.x
```

If this fails, see [Troubleshooting](#troubleshooting) below before moving on.

---

## 7. Run the application

```bash
# from the src/ folder
python main.py
```

The login window should appear. Try the seed credentials:

- **Admin:** username `admin`, password `admin123`
- **Student:** email `rahul.sharma@example.com`, password `student123`

---

## 8. First things to try

1. Log in as **admin** → **Dashboard** to see live KPIs.
2. Go to **Manage Books** → add a new book.
3. Go to **Issue / Return** → issue that book to roll no `MCA2024001`.
4. Log out, log in as the **student** → **My Borrowed Books** to see it
   appear with its due date.
5. Back in admin, go to **Settings** and lower the loan period to 1 day,
   then return to **Borrow History** / **Overdue & Reminders** to see the
   fine logic and reminder highlighting kick in.
6. Try registering a brand-new student from the login screen's
   "Register here" link.

---

## Troubleshooting

**`mysql.connector.errors.ProgrammingError: Access denied for user`**
Your username/password in `config.py` doesn't match MySQL. Re-check step 5,
or reset the MySQL root password.

**`Can't connect to MySQL server on 'localhost'`**
MySQL isn't running. Start it:
```bash
# Linux (systemd)
sudo systemctl start mysql
# macOS (Homebrew)
brew services start mysql
# Windows: start the "MySQL80" service from Services, or via MySQL Installer
```

**`ModuleNotFoundError: No module named 'mysql'`**
The driver isn't installed in the Python environment you're running. Re-run
`pip install -r requirements.txt` and confirm you're using the same `python`/`pip`
(check with `which python` / `where python`).

**`ModuleNotFoundError: No module named 'tkinter'`**
See the Linux Tkinter install commands in step 3.

**`Unknown database 'library_management_system'`**
The schema script didn't run successfully. Re-run step 4 and check for error
output this time (don't redirect stderr away).

**App opens but tables are empty**
The seed `INSERT` statements in `schema.sql` may not have run if you only
ran partial SQL. Re-run the full script — it starts with `DROP DATABASE IF
EXISTS`, so it's safe to re-run from scratch at any time (you will lose any
data you've added since).

**Login fails with correct seed credentials**
Make sure you ran the *exact* `schema.sql` from this project (the seed
password hashes are tied to specific SHA-256 values for `admin123` /
`student123`). If you regenerate hashes yourself, use:
```python
import hashlib
print(hashlib.sha256("admin123".encode()).hexdigest())
```

---

## Setting Up the Project in VS Code (Step-by-Step)

This section walks through doing the entire setup *inside* VS Code instead
of a plain terminal — useful if that's your primary editor.

### Step 1 — Install VS Code & the Python extension

1. Download VS Code: https://code.visualstudio.com/
2. Open VS Code → click the **Extensions** icon in the left sidebar (or
   `Ctrl+Shift+X` / `Cmd+Shift+X`).
3. Search for **"Python"** (publisher: Microsoft) and click **Install**.
   This pulls in Pylance (IntelliSense) automatically.
4. (Optional but handy) Also install **"SQLTools"** + **"SQLTools MySQL/MariaDB"**
   from the same Extensions panel — lets you browse tables and run `schema.sql`
   without leaving VS Code.

### Step 2 — Open the project folder

1. `File → Open Folder...` (or `Ctrl+K Ctrl+O`)
2. Select the unzipped `library_management_system` folder.
3. You should see `database/`, `docs/`, `src/`, `README.md`, etc. in the
   Explorer sidebar on the left.

### Step 3 — Select the Python interpreter

1. Press `Ctrl+Shift+P` (`Cmd+Shift+P` on Mac) to open the Command Palette.
2. Type **"Python: Select Interpreter"** and press Enter.
3. Choose your installed Python 3.10+ (if you plan to use a virtual
   environment, create it first — see Step 4 — then re-run this and pick
   the `venv` interpreter instead).

### Step 4 — Create a virtual environment (recommended)

Open the integrated terminal: `` Ctrl+` `` (backtick), then:

```bash
# from the library_management_system root
python -m venv venv
```

Activate it:
```bash
# Windows (PowerShell)
venv\Scripts\Activate.ps1
# Windows (cmd.exe)
venv\Scripts\activate.bat
# macOS / Linux
source venv/bin/activate
```

VS Code will usually pop up a prompt asking "Select this venv as the
workspace interpreter?" — click **Yes**. If it doesn't, repeat Step 3 and
pick the interpreter at `./venv/...`.

### Step 5 — Install dependencies

Still in the integrated terminal (with `venv` active, prompt shows `(venv)`):

```bash
pip install -r requirements.txt
```

### Step 6 — Set up the MySQL database

**Option A — terminal (same as the main guide):**
```bash
mysql -u root -p < database/schema.sql
```

**Option B — using the SQLTools extension:**
1. Click the SQLTools icon in the sidebar → **Add New Connection**.
2. Driver: `MySQL/MariaDB`, fill in host (`localhost`), port (`3306`),
   username (`root`), and your password. Save and connect.
3. Open `database/schema.sql` in the editor.
4. Right-click inside the file → **Run on Active Connection** (or use the
   "Run" button SQLTools adds above the file).

### Step 7 — Configure the connection in `config.py`

Open `src/config.py` directly in the VS Code editor and update:

```python
DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "your_actual_mysql_password",
    "database": "library_management_system",
}
```
Save with `Ctrl+S`.

### Step 8 — Run the app

**Quickest way:**
1. Open `src/main.py` in the editor.
2. Click the ▶ **Run** button in the top-right corner of the editor
   (or right-click anywhere in the file → **Run Python File in Terminal**).

VS Code automatically adds `src/main.py`'s own folder to `sys.path`, so the
`from config import ...` / `from dao... import ...` style imports in this
project work correctly without any extra configuration — you don't need to
`cd` into `src/` first.

### Step 9 — (Optional) Set up debugging with breakpoints

1. Click the **Run and Debug** icon in the sidebar (`Ctrl+Shift+D`).
2. Click **"create a launch.json file"** → choose **Python** → **Python File**.
3. VS Code creates `.vscode/launch.json`. It's fine as generated, but to make
   it always launch `main.py` regardless of which file you have open, replace
   its contents with:

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "Library Management System",
      "type": "debugpy",
      "request": "launch",
      "program": "${workspaceFolder}/src/main.py",
      "console": "integratedTerminal",
      "justMyCode": true
    }
  ]
}
```

4. Set a breakpoint by clicking in the gutter next to any line (e.g. inside
   `borrow_dao.issue_book`), then press `F5` to launch with the debugger
   attached.

### Notes for WSL / remote setups

If you're using **VS Code's WSL Remote extension** on Windows, Tkinter
windows need a display server to draw to. Windows 11 with WSLg handles this
automatically; on Windows 10 or older WSL setups you'd need an X server like
VcXsrv. If this becomes a hassle, it's simplest to run this particular
project directly on Windows/macOS/native Linux rather than inside WSL.

### Recommended (optional) extensions for this project

| Extension | Why |
|---|---|
| Python (Microsoft) | Core language support, linting, debugging |
| Pylance | Fast IntelliSense (installs alongside Python extension) |
| SQLTools + SQLTools MySQL/MariaDB | Browse tables / run `.sql` files in-editor |
| Better Comments | Highlights the `# ---` section dividers used throughout this codebase |

---

## Resetting the database

To wipe everything and start over:

```bash
mysql -u root -p < database/schema.sql
```

This is safe to run repeatedly — it drops and recreates the database each time.
