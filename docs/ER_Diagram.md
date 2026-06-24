# Entity-Relationship Diagram

A rendered image is also available at [`ER_Diagram.png`](./ER_Diagram.png).
Below is the same schema as a Mermaid diagram (renders natively on GitHub).

```mermaid
erDiagram
    ADMIN {
        int admin_id PK
        varchar username
        varchar password_hash
        varchar full_name
        varchar email
        timestamp created_at
    }

    STUDENTS {
        int student_id PK
        varchar roll_no
        varchar full_name
        varchar email
        varchar password_hash
        varchar phone
        varchar course
        varchar address
        timestamp registered_on
        enum status
    }

    CATEGORIES {
        int category_id PK
        varchar category_name
    }

    BOOKS {
        int book_id PK
        varchar isbn
        varchar title
        varchar author
        int category_id FK
        varchar publisher
        year publish_year
        varchar rack_no
        int total_copies
        int available_copies
        decimal price
        timestamp added_on
    }

    BORROW_RECORDS {
        int record_id PK
        int student_id FK
        int book_id FK
        date issue_date
        date due_date
        date return_date
        decimal fine_amount
        boolean fine_paid
        enum status
        int issued_by FK
    }

    FINE_SETTINGS {
        int setting_id PK
        int loan_period_days
        decimal fine_per_day
        int max_books_allowed
    }

    STUDENTS ||--o{ BORROW_RECORDS : "borrows"
    BOOKS ||--o{ BORROW_RECORDS : "is borrowed in"
    ADMIN ||--o{ BORROW_RECORDS : "issues / processes"
    CATEGORIES ||--o{ BOOKS : "classifies"
```

## Relationship summary

| Relationship | Cardinality | Notes |
|---|---|---|
| Student → Borrow Records | 1 : M | A student can have many borrow records (current + historical) |
| Book → Borrow Records | 1 : M | A book (title) can be borrowed many times over its life |
| Admin → Borrow Records | 1 : M | Each issue/return is processed by one admin (`issued_by`) |
| Category → Books | 1 : M | A category groups many books; a book has one category |

## Design notes

- `borrow_records` is the central transactional table — it's effectively the
  many-to-many junction between `students` and `books`, enriched with
  issue/due/return dates and fine tracking.
- `available_copies` on `books` is kept in sync automatically using two
  MySQL triggers (`trg_after_issue`, `trg_after_return`) rather than being
  recalculated in application code — this guarantees consistency even if
  multiple admin sessions are issuing books at the same time.
- `fine_settings` is a single-row configuration table so the loan period,
  fine-per-day rate, and max-books-per-student policy can be changed from
  the Admin → Settings screen without touching code.
- Two views (`vw_active_issues`, `vw_borrow_history`) pre-join the tables
  needed for the dashboards, keeping SQL out of the DAO layer's day-to-day
  query strings.
