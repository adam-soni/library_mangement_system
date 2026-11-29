# 📚 Library Management System (Academic Edition)

A desktop-based **Library Management System** built with **Pure Python (Tkinter & SQLite3)**.
Developed for college/school project submission matching **Project #5**:
> *"Book issuing, returning, fine calculation, search, member management"*

---

## 🌟 Key Features

1. **📊 Interactive Dashboard & Analytics**
   - Live metrics: Total Titles, Available vs Total Copies, Registered Members, Active Loans, Overdue Count, Fines Collected.
   - Real-time **Overdue Alerts** panel with quick one-click return.

2. **📖 Book Catalog & Inventory Management**
   - Add new books with ISBN, Title, Author, Category, Copies, and Shelf/Rack location.
   - Edit, delete, and view real-time availability status (*In Stock* / *Out of Stock*).
   - Live search by Title, Author, ISBN, or Category filter.
   - Export book inventory to CSV format.

3. **👥 Member Management**
   - Register students, faculty, and staff with unique Member IDs, phone numbers, and emails.
   - Edit and delete member records (with safety check preventing deletion of members with unreturned books).
   - Live search by Name, Member ID, or Phone.
   - Export member directory to CSV.

4. **🔄 Book Issuing Workflow**
   - Select available books (automatic validation ensures copies > 0).
   - Select registered member.
   - Automatic issue date and due date calculation (default 14 days loan period).
   - Automatically decrements available copies in database.

5. **📥 Book Returning & 💰 Automatic Fine Calculation**
   - Displays all actively issued books with live overdue indicators.
   - **Automatic Fine Calculation formula**:
     $$\text{Fine} = \max(0, \text{Return Date} - \text{Due Date}) \times \text{Daily Fine Rate}$$
   - Shows days overdue and computed fine (e.g., ₹5.00/day).
   - Automatically restores book stock upon return and updates audit log.

6. **📜 Transaction History & Audit Log**
   - Searchable history of every issue and return event.
   - Filter by status: *All*, *Issued*, *Overdue*, *Returned*.
   - Export full audit log to CSV for faculty review.

7. **⚙️ Configurable System Policies**
   - Change fine rate per day (e.g., ₹5.00, ₹10.00).
   - Change default loan duration (e.g., 7 days, 14 days, 30 days).

---

## 🛠️ Technology Stack (100% Standard Library)

| Component | Technology | Why Chosen? |
| :--- | :--- | :--- |
| **Language** | Python 3 (3.8+) | Universal, clean, easy to explain in viva |
| **GUI Framework** | `tkinter` & `tkinter.ttk` | Standard built-in Python GUI module; **No pip install needed** |
| **Database** | `sqlite3` | Built-in relational database, zero configuration, persistent file storage |
| **Data Export** | `csv` module | Built-in CSV support for generating reports |

> **Note for Teachers / Evaluators**: This project requires **NO external pip packages** (`pip install` is not required). It runs immediately on any computer with Python 3 installed.

---

## 🚀 How to Run the Project

### 1. Open Terminal / Command Prompt
Navigate to the project folder:
```bash
cd /Users/adamsoni/.gemini/antigravity/scratch/library_management_system
```

### 2. Run the Application
```bash
python3 main.py
```
*(On Windows, you can also type `python main.py`)*

---

## 📁 Project Structure

```
library_management_system/
├── main.py          # Main application with full Tkinter GUI (Dashboard, Books, Members, Issue, Return)
├── database.py      # SQLite database handler (CRUD operations, fine logic, preloaded sample data)
├── library.db       # SQLite database file (created automatically on first run)
├── README.md        # Complete documentation and viva guide
```

---

## 🗄️ Database Schema

### 1. `books`
- `id` (INTEGER PRIMARY KEY AUTOINCREMENT)
- `isbn` (TEXT UNIQUE)
- `title` (TEXT)
- `author` (TEXT)
- `category` (TEXT)
- `total_copies` (INTEGER)
- `available_copies` (INTEGER)
- `shelf_location` (TEXT)

### 2. `members`
- `id` (INTEGER PRIMARY KEY AUTOINCREMENT)
- `member_id` (TEXT UNIQUE) — e.g. `MEM-101`
- `name` (TEXT)
- `phone` (TEXT)
- `email` (TEXT)
- `member_type` (TEXT) — Student / Faculty / Staff
- `join_date` (TEXT)

### 3. `issued_books`
- `id` (INTEGER PRIMARY KEY AUTOINCREMENT)
- `book_id` (FOREIGN KEY -> books.id)
- `member_id` (FOREIGN KEY -> members.id)
- `issue_date` (TEXT)
- `due_date` (TEXT)
- `return_date` (TEXT NULLABLE)
- `status` (TEXT) — 'Issued' or 'Returned'
- `fine_amount` (REAL)
- `fine_paid` (INTEGER)
- `notes` (TEXT)

### 4. `settings`
- `key` (TEXT PRIMARY KEY)
- `value` (TEXT) — fine_per_day, default_loan_days

---

## 🎓 Top Viva Questions & Answers (For Project Defense)

**Q1: Why did you choose Tkinter for this project?**
> *Answer:* Tkinter is Python's standard built-in GUI toolkit based on Tcl/Tk. It is lightweight, cross-platform (runs on Windows, macOS, Linux), and requires no external third-party packages, making it reliable for academic projects.

**Q2: How does the fine calculation logic work?**
> *Answer:* When a book is being returned, the system compares the return date with the scheduled due date using Python's `datetime` module. If `days_overdue > 0`, it multiplies `days_overdue * fine_per_day` (default ₹5.00/day). If returned on or before the due date, fine is ₹0.00.

**Q3: How is data consistency maintained when issuing or returning books?**
> *Answer:* We use relational transactions in SQLite. When a book is issued, the available copies in the `books` table are decremented by 1. When returned, available copies are incremented by 1. Foreign keys ensure referential integrity.

**Q4: Can a member be deleted if they currently hold a borrowed book?**
> *Answer:* No, the system checks the `issued_books` table for any active records (`status = 'Issued'`) associated with that member. If found, deletion is prevented to avoid data loss.

**Q5: What is `ttk` and how does it differ from standard Tkinter widgets?**
> *Answer:* `ttk` (Themed Tkinter) provides modern widgets like `Treeview`, `Combobox`, and styled progress bars with separation of widget behavior from appearance, allowing a clean and professional desktop interface.
# library_mangement_system_python
# library_mangement_system
