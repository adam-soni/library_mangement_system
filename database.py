"""
Database Management Module for Library Management System
Uses standard Python sqlite3 module (no external dependencies).
"""

import sqlite3
import os
import hashlib
from datetime import datetime, timedelta

DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "library.db")


def get_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    # Books Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS books (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        isbn TEXT UNIQUE NOT NULL,
        title TEXT NOT NULL,
        author TEXT NOT NULL,
        category TEXT NOT NULL,
        total_copies INTEGER NOT NULL DEFAULT 1,
        available_copies INTEGER NOT NULL DEFAULT 1,
        shelf_location TEXT
    );
    """)

    # Members Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS members (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        member_id TEXT UNIQUE NOT NULL,
        name TEXT NOT NULL,
        phone TEXT NOT NULL,
        email TEXT,
        member_type TEXT DEFAULT 'Student',
        join_date TEXT NOT NULL
    );
    """)

    # Issued Books Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS issued_books (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        book_id INTEGER NOT NULL,
        member_id INTEGER NOT NULL,
        issue_date TEXT NOT NULL,
        due_date TEXT NOT NULL,
        return_date TEXT,
        status TEXT NOT NULL DEFAULT 'Issued',
        fine_amount REAL DEFAULT 0.0,
        fine_paid INTEGER DEFAULT 0,
        notes TEXT,
        FOREIGN KEY (book_id) REFERENCES books (id) ON DELETE CASCADE,
        FOREIGN KEY (member_id) REFERENCES members (id) ON DELETE CASCADE
    );
    """)

    # Settings Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS settings (
        key TEXT PRIMARY KEY,
        value TEXT
    );
    """)

    # Role-based account table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        full_name TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'Librarian'
    );
    """)

    # Default settings
    cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('fine_per_day', '5.0');")
    cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('default_loan_days', '14');")

    def password_hash(password):
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    cursor.execute("INSERT OR IGNORE INTO users (username, password_hash, full_name, role) VALUES (?, ?, ?, ?)",
                   ("admin", password_hash("admin123"), "System Administrator", "Admin"))
    cursor.execute("INSERT OR IGNORE INTO users (username, password_hash, full_name, role) VALUES (?, ?, ?, ?)",
                   ("librarian", password_hash("library123"), "Library Staff", "Librarian"))

    conn.commit()

    # Seed sample data if database is empty
    cursor.execute("SELECT COUNT(*) FROM books;")
    if cursor.fetchone()[0] == 0:
        seed_sample_data(conn)

    conn.close()


def get_setting(key, default=""):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT value FROM settings WHERE key = ?", (key,))
    row = cur.fetchone()
    conn.close()
    return row["value"] if row else default


def update_setting(key, value):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, str(value)))
    conn.commit()
    conn.close()


def seed_sample_data(conn):
    cursor = conn.cursor()

    sample_books = [
        ("978-0134685991", "Effective Java", "Joshua Bloch", "Computer Science", 5, 4, "Rack A-1"),
        ("978-0132350884", "Clean Code", "Robert C. Martin", "Software Engineering", 4, 3, "Rack A-2"),
        ("978-0262033848", "Introduction to Algorithms", "Thomas H. Cormen", "Computer Science", 3, 2, "Rack A-3"),
        ("978-1449355730", "Learning Python", "Mark Lutz", "Programming", 6, 5, "Rack B-1"),
        ("978-0596517748", "JavaScript: The Good Parts", "Douglas Crockford", "Web Development", 4, 4, "Rack B-2"),
        ("978-0073523323", "Database System Concepts", "Abraham Silberschatz", "Database", 3, 3, "Rack C-1"),
        ("978-0131103627", "The C Programming Language", "Brian W. Kernighan", "Programming", 5, 5, "Rack B-3"),
        ("978-0321751041", "Artificial Intelligence: A Modern Approach", "Stuart Russell", "AI & ML", 3, 3, "Rack C-2"),
        ("978-0743273565", "The Great Gatsby", "F. Scott Fitzgerald", "Literature", 4, 4, "Rack D-1"),
        ("978-0451524935", "1984", "George Orwell", "Fiction", 5, 5, "Rack D-2")
    ]

    cursor.executemany("""
    INSERT INTO books (isbn, title, author, category, total_copies, available_copies, shelf_location)
    VALUES (?, ?, ?, ?, ?, ?, ?);
    """, sample_books)

    sample_members = [
        ("MEM-101", "Aarav Sharma", "9876543210", "aarav.sharma@example.com", "Student", "2026-01-15"),
        ("MEM-102", "Priya Verma", "9812345678", "priya.verma@example.com", "Student", "2026-02-10"),
        ("MEM-103", "Dr. Rajesh Gupta", "9922334455", "r.gupta@college.edu", "Faculty", "2025-11-01"),
        ("MEM-104", "Sneha Patel", "9765432109", "sneha.patel@example.com", "Student", "2026-03-05"),
        ("MEM-105", "Rohan Mehta", "9834567890", "rohan.mehta@example.com", "Student", "2026-04-12")
    ]

    cursor.executemany("""
    INSERT INTO members (member_id, name, phone, email, member_type, join_date)
    VALUES (?, ?, ?, ?, ?, ?);
    """, sample_members)

    today = datetime.now()

    # 1 Active normal issue (not overdue)
    issue_date_1 = (today - timedelta(days=5)).strftime("%Y-%m-%d")
    due_date_1 = (today + timedelta(days=9)).strftime("%Y-%m-%d")

    # 1 Overdue issue (issued 25 days ago, due 11 days ago) -> 11 days overdue!
    issue_date_2 = (today - timedelta(days=25)).strftime("%Y-%m-%d")
    due_date_2 = (today - timedelta(days=11)).strftime("%Y-%m-%d")

    # 1 Returned book with fine paid
    issue_date_3 = (today - timedelta(days=30)).strftime("%Y-%m-%d")
    due_date_3 = (today - timedelta(days=16)).strftime("%Y-%m-%d")
    ret_date_3 = (today - timedelta(days=12)).strftime("%Y-%m-%d")  # 4 days late

    cursor.execute("""
    INSERT INTO issued_books (book_id, member_id, issue_date, due_date, status, notes)
    VALUES (1, 1, ?, ?, 'Issued', 'Midterm prep');
    """, (issue_date_1, due_date_1))

    cursor.execute("""
    INSERT INTO issued_books (book_id, member_id, issue_date, due_date, status, notes)
    VALUES (2, 2, ?, ?, 'Issued', 'Coding project');
    """, (issue_date_2, due_date_2))

    cursor.execute("""
    INSERT INTO issued_books (book_id, member_id, issue_date, due_date, return_date, status, fine_amount, fine_paid, notes)
    VALUES (3, 3, ?, ?, ?, 'Returned', 20.0, 1, 'Returned 4 days late, fine collected');
    """, (issue_date_3, due_date_3, ret_date_3))

    # Create demo user accounts
    def password_hash(password):
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    cursor.execute("INSERT OR IGNORE INTO users (username, password_hash, full_name, role) VALUES (?, ?, ?, ?)",
                   ("admin", password_hash("admin123"), "System Administrator", "Admin"))
    cursor.execute("INSERT OR IGNORE INTO users (username, password_hash, full_name, role) VALUES (?, ?, ?, ?)",
                   ("librarian", password_hash("library123"), "Library Staff", "Librarian"))

    conn.commit()


def get_all_users():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, username, full_name, role FROM users ORDER BY id ASC")
    users = [dict(row) for row in cur.fetchall()]
    conn.close()
    return users


def get_user_by_id(user_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def add_user(username, password, full_name, role="Librarian"):
    conn = get_connection()
    cur = conn.cursor()
    try:
        password_hashed = hashlib.sha256(password.encode("utf-8")).hexdigest()
        cur.execute("""
        INSERT INTO users (username, password_hash, full_name, role)
        VALUES (?, ?, ?, ?);
        """, (username.strip(), password_hashed, full_name.strip(), role.strip()))
        conn.commit()
        return True, "User added successfully!"
    except sqlite3.IntegrityError:
        return False, f"Username '{username}' already exists!"
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def update_user(user_id, username, password, full_name, role):
    conn = get_connection()
    cur = conn.cursor()
    try:
        password_hashed = hashlib.sha256(password.encode("utf-8")).hexdigest()
        cur.execute("""
        UPDATE users
        SET username = ?, password_hash = ?, full_name = ?, role = ?
        WHERE id = ?;
        """, (username.strip(), password_hashed, full_name.strip(), role.strip(), user_id))
        conn.commit()
        return True, "User updated successfully!"
    except sqlite3.IntegrityError:
        return False, f"Username '{username}' already exists!"
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def delete_user(user_id):
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("DELETE FROM users WHERE id = ?", (user_id,))
        conn.commit()
        return True, "User deleted successfully."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def get_all_books(search_query="", category_filter="All"):
    conn = get_connection()
    cur = conn.cursor()
    query = "SELECT * FROM books WHERE 1=1"
    params = []

    if category_filter and category_filter != "All":
        query += " AND category = ?"
        params.append(category_filter)

    if search_query:
        query += " AND (title LIKE ? OR author LIKE ? OR isbn LIKE ? OR category LIKE ?)"
        term = f"%{search_query}%"
        params.extend([term, term, term, term])

    query += " ORDER BY title ASC"
    cur.execute(query, params)
    books = [dict(row) for row in cur.fetchall()]
    conn.close()
    return books


def get_book_by_id(book_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM books WHERE id = ?", (book_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def add_book(isbn, title, author, category, total_copies, shelf_location=""):
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
        INSERT INTO books (isbn, title, author, category, total_copies, available_copies, shelf_location)
        VALUES (?, ?, ?, ?, ?, ?, ?);
        """, (isbn.strip(), title.strip(), author.strip(), category.strip(), int(total_copies), int(total_copies), shelf_location.strip()))
        conn.commit()
        return True, "Book added successfully!"
    except sqlite3.IntegrityError:
        return False, f"A book with ISBN '{isbn}' already exists!"
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def update_book(book_id, isbn, title, author, category, total_copies, shelf_location=""):
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("SELECT total_copies, available_copies FROM books WHERE id = ?", (book_id,))
        old = cur.fetchone()
        if not old:
            return False, "Book not found."

        old_total = old["total_copies"]
        old_avail = old["available_copies"]
        diff = int(total_copies) - old_total
        new_avail = old_avail + diff

        if new_avail < 0:
            return False, "Cannot reduce copies below currently issued count!"

        cur.execute("""
        UPDATE books
        SET isbn = ?, title = ?, author = ?, category = ?, total_copies = ?, available_copies = ?, shelf_location = ?
        WHERE id = ?;
        """, (isbn.strip(), title.strip(), author.strip(), category.strip(), int(total_copies), new_avail, shelf_location.strip(), book_id))
        conn.commit()
        return True, "Book updated successfully!"
    except sqlite3.IntegrityError:
        return False, f"A book with ISBN '{isbn}' already exists!"
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def delete_book(book_id):
    conn = get_connection()
    cur = conn.cursor()
    try:
        # Check if actively issued
        cur.execute("SELECT COUNT(*) FROM issued_books WHERE book_id = ? AND status = 'Issued'", (book_id,))
        count = cur.fetchone()[0]
        if count > 0:
            return False, "Cannot delete book! Copies are currently issued to members."

        cur.execute("DELETE FROM books WHERE id = ?", (book_id,))
        conn.commit()
        return True, "Book deleted successfully."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def get_categories():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT DISTINCT category FROM books ORDER BY category ASC")
    categories = [row["category"] for row in cur.fetchall() if row["category"]]
    conn.close()
    return categories


# ==================== MEMBER CRUD ====================

def get_all_members(search_query="", type_filter="All"):
    conn = get_connection()
    cur = conn.cursor()
    query = "SELECT * FROM members WHERE 1=1"
    params = []

    if type_filter and type_filter != "All":
        query += " AND member_type = ?"
        params.append(type_filter)

    if search_query:
        query += " AND (member_id LIKE ? OR name LIKE ? OR phone LIKE ? OR email LIKE ?)"
        term = f"%{search_query}%"
        params.extend([term, term, term, term])

    query += " ORDER BY name ASC"
    cur.execute(query, params)
    members = [dict(row) for row in cur.fetchall()]
    conn.close()
    return members


def get_member_by_id(member_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM members WHERE id = ?", (member_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def add_member(member_id, name, phone, email, member_type="Student", join_date=None):
    if not join_date:
        join_date = datetime.now().strftime("%Y-%m-%d")

    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
        INSERT INTO members (member_id, name, phone, email, member_type, join_date)
        VALUES (?, ?, ?, ?, ?, ?);
        """, (member_id.strip(), name.strip(), phone.strip(), email.strip(), member_type.strip(), join_date))
        conn.commit()
        return True, "Member added successfully!"
    except sqlite3.IntegrityError:
        return False, f"Member ID '{member_id}' already exists!"
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def update_member(id_pk, member_id, name, phone, email, member_type):
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
        UPDATE members
        SET member_id = ?, name = ?, phone = ?, email = ?, member_type = ?
        WHERE id = ?;
        """, (member_id.strip(), name.strip(), phone.strip(), email.strip(), member_type.strip(), id_pk))
        conn.commit()
        return True, "Member updated successfully!"
    except sqlite3.IntegrityError:
        return False, f"Member ID '{member_id}' already exists!"
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def delete_member(member_pk_id):
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("SELECT COUNT(*) FROM issued_books WHERE member_id = ? AND status = 'Issued'", (member_pk_id,))
        count = cur.fetchone()[0]
        if count > 0:
            return False, "Cannot delete member! They have currently issued books that must be returned first."

        cur.execute("DELETE FROM members WHERE id = ?", (member_pk_id,))
        conn.commit()
        return True, "Member deleted successfully."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


# ==================== ISSUE & RETURN LOGIC ====================

def issue_book(book_id, member_id, issue_date=None, due_date=None, notes=""):
    if not issue_date:
        issue_date = datetime.now().strftime("%Y-%m-%d")
    if not due_date:
        loan_days = int(get_setting("default_loan_days", "14"))
        due_date = (datetime.strptime(issue_date, "%Y-%m-%d") + timedelta(days=loan_days)).strftime("%Y-%m-%d")

    conn = get_connection()
    cur = conn.cursor()
    try:
        # Check book availability
        cur.execute("SELECT available_copies, title FROM books WHERE id = ?", (book_id,))
        book = cur.fetchone()
        if not book:
            return False, "Selected book does not exist!"
        if book["available_copies"] <= 0:
            return False, f"No copies available for '{book['title']}'!"

        # Check member
        cur.execute("SELECT id, name FROM members WHERE id = ?", (member_id,))
        member = cur.fetchone()
        if not member:
            return False, "Selected member does not exist!"

        # Check if member already has an active copy of this book
        cur.execute("""
        SELECT COUNT(*) FROM issued_books
        WHERE book_id = ? AND member_id = ? AND status = 'Issued'
        """, (book_id, member_id))
        if cur.fetchone()[0] > 0:
            return False, f"{member['name']} already has an active copy of this book!"

        # Insert issue record
        cur.execute("""
        INSERT INTO issued_books (book_id, member_id, issue_date, due_date, status, notes)
        VALUES (?, ?, ?, ?, 'Issued', ?);
        """, (book_id, member_id, issue_date, due_date, notes.strip()))

        # Decrement available copies
        cur.execute("""
        UPDATE books SET available_copies = available_copies - 1 WHERE id = ?;
        """, (book_id,))

        conn.commit()
        return True, "Book issued successfully!"
    except Exception as e:
        conn.rollback()
        return False, str(e)
    finally:
        conn.close()


def calculate_fine(due_date_str, return_date_str=None):
    """Calculates fine based on days overdue and fine_per_day setting."""
    try:
        due_date = datetime.strptime(due_date_str, "%Y-%m-%d").date()
        if return_date_str:
            ret_date = datetime.strptime(return_date_str, "%Y-%m-%d").date()
        else:
            ret_date = datetime.now().date()

        days_overdue = (ret_date - due_date).days
        if days_overdue > 0:
            fine_rate = float(get_setting("fine_per_day", "5.0"))
            return days_overdue, round(days_overdue * fine_rate, 2)
        else:
            return 0, 0.0
    except Exception:
        return 0, 0.0


def return_book(issue_id, return_date=None, fine_collected=0.0, notes=""):
    if not return_date:
        return_date = datetime.now().strftime("%Y-%m-%d")

    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("SELECT * FROM issued_books WHERE id = ?", (issue_id,))
        issue_rec = cur.fetchone()
        if not issue_rec:
            return False, "Issue record not found!"
        if issue_rec["status"] == "Returned":
            return False, "This book has already been marked as returned!"

        book_id = issue_rec["book_id"]
        due_date = issue_rec["due_date"]

        days_overdue, calculated_fine = calculate_fine(due_date, return_date)

        fine_amount = float(fine_collected) if fine_collected >= 0 else calculated_fine
        fine_paid = 1 if fine_amount > 0 else 0

        # Update issue record
        cur.execute("""
        UPDATE issued_books
        SET return_date = ?, status = 'Returned', fine_amount = ?, fine_paid = ?, notes = ?
        WHERE id = ?;
        """, (return_date, fine_amount, fine_paid, notes.strip(), issue_id))

        # Restore available copies
        cur.execute("UPDATE books SET available_copies = available_copies + 1 WHERE id = ?", (book_id,))

        conn.commit()
        return True, f"Book returned successfully! (Fine: ₹{fine_amount:.2f})"
    except Exception as e:
        conn.rollback()
        return False, str(e)
    finally:
        conn.close()


def get_all_transactions(status_filter="All", search_query=""):
    conn = get_connection()
    cur = conn.cursor()

    query = """
    SELECT 
        ib.id,
        b.id AS book_id,
        b.title AS book_title,
        b.isbn,
        m.id AS member_id_pk,
        m.member_id AS member_code,
        m.name AS member_name,
        m.phone AS member_phone,
        ib.issue_date,
        ib.due_date,
        ib.return_date,
        ib.status,
        ib.fine_amount,
        ib.fine_paid,
        ib.notes
    FROM issued_books ib
    JOIN books b ON ib.book_id = b.id
    JOIN members m ON ib.member_id = m.id
    WHERE 1=1
    """
    params = []

    today_str = datetime.now().strftime("%Y-%m-%d")

    if status_filter == "Issued":
        query += " AND ib.status = 'Issued' AND ib.due_date >= ?"
        params.append(today_str)
    elif status_filter == "Overdue":
        query += " AND ib.status = 'Issued' AND ib.due_date < ?"
        params.append(today_str)
    elif status_filter == "Returned":
        query += " AND ib.status = 'Returned'"

    if search_query:
        query += " AND (b.title LIKE ? OR m.name LIKE ? OR m.member_id LIKE ? OR b.isbn LIKE ?)"
        term = f"%{search_query}%"
        params.extend([term, term, term, term])

    query += " ORDER BY ib.id DESC"
    cur.execute(query, params)
    rows = [dict(row) for row in cur.fetchall()]
    conn.close()

    # Annotate overdue status & dynamic fine
    for r in rows:
        if r["status"] == "Issued":
            days, fine = calculate_fine(r["due_date"])
            r["days_overdue"] = days
            r["calculated_fine"] = fine
            r["is_overdue"] = days > 0
        else:
            r["days_overdue"] = 0
            r["calculated_fine"] = r["fine_amount"]
            r["is_overdue"] = False

    return rows


# ==================== DASHBOARD STATS ====================

def get_dashboard_stats():
    conn = get_connection()
    cur = conn.cursor()

    today_str = datetime.now().strftime("%Y-%m-%d")

    cur.execute("SELECT COUNT(*), COALESCE(SUM(total_copies), 0), COALESCE(SUM(available_copies), 0) FROM books;")
    total_titles, total_copies, available_copies = cur.fetchone()

    cur.execute("SELECT COUNT(*) FROM members;")
    total_members = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM issued_books WHERE status = 'Issued';")
    currently_issued = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM issued_books WHERE status = 'Issued' AND due_date < ?;", (today_str,))
    overdue_count = cur.fetchone()[0]

    cur.execute("SELECT COALESCE(SUM(fine_amount), 0.0) FROM issued_books WHERE status = 'Returned' AND fine_paid = 1;")
    total_fines_collected = cur.fetchone()[0]

    conn.close()

    return {
        "total_titles": total_titles,
        "total_copies": total_copies,
        "available_copies": available_copies,
        "total_members": total_members,
        "currently_issued": currently_issued,
        "overdue_count": overdue_count,
        "total_fines_collected": total_fines_collected
    }


# ==================== AUTHENTICATION & SMART FEATURES ====================

def authenticate_user(username, password):
    """Validate credentials and return a safe user profile."""
    conn = get_connection()
    cur = conn.cursor()
    password_hash = hashlib.sha256(password.encode("utf-8")).hexdigest()
    cur.execute("""
    SELECT id, username, full_name, role
    FROM users
    WHERE username = ? AND password_hash = ?
    """, (username.strip(), password_hash))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def get_smart_recommendations(limit=3):
    """Recommend available books using borrowing popularity and recency."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
    SELECT b.id, b.title, b.author, b.category, b.available_copies,
           COUNT(ib.id) AS borrow_count
    FROM books b
    LEFT JOIN issued_books ib ON ib.book_id = b.id
    WHERE b.available_copies > 0
    GROUP BY b.id
    ORDER BY borrow_count DESC, b.title ASC
    LIMIT ?
    """, (limit,))
    rows = [dict(row) for row in cur.fetchall()]
    conn.close()
    return rows
