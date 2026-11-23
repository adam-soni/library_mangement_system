"""
Library Management System (LMS)
Academic Edition - Pure Python Tkinter & SQLite
Built with Tkinter, ttk, messagebox, and standard library modules.
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime, timedelta
import os
import sys
import csv

# Ensure current directory is in path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import database


# ==================== COLOR PALETTE & STYLES ====================
THEME = {
    "bg_main": "#F1F5F9",        # Light slate background
    "bg_card": "#FFFFFF",        # White cards
    "sidebar": "#0F172A",        # Deep dark slate
    "sidebar_hover": "#1E293B",  # Slightly lighter slate
    "sidebar_active": "#2563EB", # Primary blue highlight
    "primary": "#2563EB",        # Vibrant modern blue
    "primary_dark": "#1D4ED8",
    "text_light": "#F8FAFC",     # Near white for dark bg
    "text_muted": "#64748B",     # Muted gray text
    "text_dark": "#0F172A",      # Main dark text
    "border": "#E2E8F0",         # Subtle border line
    "success": "#10B981",        # Emerald green
    "warning": "#F59E0B",        # Amber orange
    "danger": "#EF4444",         # Red
    "danger_light": "#FEE2E2",   # Soft red background
    "success_light": "#DCFCE7",  # Soft green background
    "info_light": "#DBEAFE"      # Soft blue background
}


class LibraryApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Library Management System — Academic Edition")
        self.geometry("1180x740")
        self.minsize(1000, 650)
        self.configure(bg=THEME["bg_main"])

        # Center window on screen
        self.center_window(1180, 740)

        # Initialize database
        database.init_db()

        # State tracking
        self.current_page = None
        self.nav_buttons = {}

        # Setup modern TTK styles
        self.setup_styles()

        # Build main layout
        self.build_shell()

        # Default to Dashboard
        self.navigate_to("dashboard")

    def center_window(self, width, height):
        self.update_idletasks()
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x = (screen_width // 2) - (width // 2)
        y = (screen_height // 2) - (height // 2) - 20
        self.geometry(f"{width}x{height}+{max(0, x)}+{max(0, y)}")

    def setup_styles(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except Exception:
            pass

        # Configure Treeview
        style.configure(
            "Treeview",
            background="#FFFFFF",
            foreground=THEME["text_dark"],
            rowheight=32,
            fieldbackground="#FFFFFF",
            font=("Segoe UI", 10)
        )
        style.configure(
            "Treeview.Heading",
            background="#F8FAFC",
            foreground=THEME["text_dark"],
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padding=(8, 6)
        )
        style.map("Treeview", background=[("selected", "#DBEAFE")], foreground=[("selected", "#1E3A8A")])

        # Configure Scrollbar
        style.configure("Vertical.TScrollbar", gripcount=0, background="#CBD5E1", troughcolor="#F1F5F9", borderwidth=0)

    def build_shell(self):
        # Master grid layout: column 0 = Sidebar, column 1 = Content
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        # ==================== SIDEBAR ====================
        sidebar = tk.Frame(self, bg=THEME["sidebar"], width=230)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)

        # App Brand Header
        brand_frame = tk.Frame(sidebar, bg=THEME["sidebar"], pady=24, padx=16)
        brand_frame.pack(fill="x")

        lbl_logo = tk.Label(
            brand_frame,
            text="📚 LIBRAFLOW",
            font=("Segoe UI", 14, "bold"),
            fg=THEME["text_light"],
            bg=THEME["sidebar"]
        )
        lbl_logo.pack(anchor="w")

        lbl_sub = tk.Label(
            brand_frame,
            text="Library Management System",
            font=("Segoe UI", 8),
            fg="#94A3B8",
            bg=THEME["sidebar"]
        )
        lbl_sub.pack(anchor="w", pady=(2, 0))

        # Divider
        tk.Frame(sidebar, bg="#1E293B", height=1).pack(fill="x", padx=12, pady=(0, 16))

        # Navigation menu items
        nav_items = [
            ("dashboard", "📊  Dashboard"),
            ("books", "📖  Book Catalog"),
            ("members", "👥  Members"),
            ("issue", "🔄  Issue Book"),
            ("return", "📥  Return Book"),
            ("transactions", "📜  Transactions & Fines"),
            ("settings", "⚙️  Settings")
        ]

        self.nav_container = tk.Frame(sidebar, bg=THEME["sidebar"])
        self.nav_container.pack(fill="x", padx=10)

        for page_id, label_text in nav_items:
            btn = tk.Button(
                self.nav_container,
                text=label_text,
                font=("Segoe UI", 10, "bold"),
                fg="#CBD5E1",
                bg=THEME["sidebar"],
                activebackground=THEME["sidebar_hover"],
                activeforeground=THEME["text_light"],
                bd=0,
                padx=14,
                pady=10,
                anchor="w",
                cursor="hand2",
                command=lambda p=page_id: self.navigate_to(p)
            )
            btn.pack(fill="x", pady=2)
            self.nav_buttons[page_id] = btn

        # Sidebar Footer with live clock & info
        footer_frame = tk.Frame(sidebar, bg=THEME["sidebar"], pady=16, padx=16)
        footer_frame.pack(side="bottom", fill="x")

        self.lbl_clock = tk.Label(
            footer_frame,
            text="",
            font=("Segoe UI", 9),
            fg="#94A3B8",
            bg=THEME["sidebar"]
        )
        self.lbl_clock.pack(anchor="w")
        self.update_clock()

        lbl_author = tk.Label(
            footer_frame,
            text="Pure Python + Tkinter",
            font=("Segoe UI", 8, "italic"),
            fg="#64748B",
            bg=THEME["sidebar"]
        )
        lbl_author.pack(anchor="w", pady=(4, 0))

        # ==================== MAIN CONTENT AREA ====================
        self.content_frame = tk.Frame(self, bg=THEME["bg_main"])
        self.content_frame.grid(row=0, column=1, sticky="nsew", padx=24, pady=20)
        self.content_frame.grid_rowconfigure(0, weight=1)
        self.content_frame.grid_columnconfigure(0, weight=1)

    def update_clock(self):
        now_str = datetime.now().strftime("%a, %d %b %Y | %H:%M")
        self.lbl_clock.config(text=now_str)
        self.after(30000, self.update_clock)

    def navigate_to(self, page_name):
        # Update button visual active state
        for name, btn in self.nav_buttons.items():
            if name == page_name:
                btn.config(bg=THEME["sidebar_active"], fg=THEME["text_light"])
            else:
                btn.config(bg=THEME["sidebar"], fg="#CBD5E1")

        # Clear existing content
        for child in self.content_frame.winfo_children():
            child.destroy()

        self.current_page = page_name

        # Route to respective view
        if page_name == "dashboard":
            DashboardView(self.content_frame, self)
        elif page_name == "books":
            BooksView(self.content_frame, self)
        elif page_name == "members":
            MembersView(self.content_frame, self)
        elif page_name == "issue":
            IssueBookView(self.content_frame, self)
        elif page_name == "return":
            ReturnBookView(self.content_frame, self)
        elif page_name == "transactions":
            TransactionsView(self.content_frame, self)
        elif page_name == "settings":
            SettingsView(self.content_frame, self)


# ==================== 1. DASHBOARD VIEW ====================
class DashboardView(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=THEME["bg_main"])
        self.controller = controller
        self.pack(fill="both", expand=True)
        self.build_ui()

    def build_ui(self):
        stats = database.get_dashboard_stats()

        # Header Title
        hdr = tk.Frame(self, bg=THEME["bg_main"])
        hdr.pack(fill="x", pady=(0, 16))

        tk.Label(
            hdr,
            text="Library Overview & Analytics",
            font=("Segoe UI", 18, "bold"),
            fg=THEME["text_dark"],
            bg=THEME["bg_main"]
        ).pack(side="left")

        btn_refresh = tk.Button(
            hdr,
            text="🔄 Refresh Data",
            font=("Segoe UI", 9, "bold"),
            bg="#E2E8F0",
            fg=THEME["text_dark"],
            bd=0,
            padx=12,
            pady=6,
            cursor="hand2",
            command=lambda: self.controller.navigate_to("dashboard")
        )
        btn_refresh.pack(side="right")

        # ==================== STATS CARDS ====================
        cards_frame = tk.Frame(self, bg=THEME["bg_main"])
        cards_frame.pack(fill="x", pady=(0, 20))

        # 4 Responsive stat cards
        cards_data = [
            ("Total Book Titles", f"{stats['total_titles']} Titles", f"{stats['available_copies']}/{stats['total_copies']} copies available", "#2563EB", "#DBEAFE"),
            ("Registered Members", f"{stats['total_members']} Members", "Students & Faculty", "#059669", "#DCFCE7"),
            ("Currently Issued", f"{stats['currently_issued']} Books", "Active on loan", "#D97706", "#FEF3C7"),
            ("Overdue Books", f"{stats['overdue_count']} Overdue", f"Total Fines: ₹{stats['total_fines_collected']:.2f}", "#DC2626", "#FEE2E2")
        ]

        for i, (title, main_val, sub_val, accent_color, pill_bg) in enumerate(cards_data):
            card = tk.Frame(cards_frame, bg=THEME["bg_card"], bd=1, relief="solid", highlightthickness=0)
            card.configure(highlightbackground=THEME["border"])
            card.pack(side="left", fill="both", expand=True, padx=(0 if i == 0 else 10, 0))

            inner = tk.Frame(card, bg=THEME["bg_card"], padx=16, pady=14)
            inner.pack(fill="both", expand=True)

            tk.Label(inner, text=title, font=("Segoe UI", 9, "bold"), fg=THEME["text_muted"], bg=THEME["bg_card"]).pack(anchor="w")
            tk.Label(inner, text=main_val, font=("Segoe UI", 18, "bold"), fg=accent_color, bg=THEME["bg_card"]).pack(anchor="w", pady=(4, 2))

            sub_lbl = tk.Label(inner, text=sub_val, font=("Segoe UI", 8), fg="#475569", bg=pill_bg, padx=6, pady=2)
            sub_lbl.pack(anchor="w", pady=(4, 0))

        # ==================== QUICK SHORTCUTS & ACTIONS ====================
        action_bar = tk.Frame(self, bg=THEME["bg_card"], bd=1, relief="solid")
        action_bar.configure(highlightbackground=THEME["border"])
        action_bar.pack(fill="x", pady=(0, 20), ipady=10, ipadx=14)

        tk.Label(
            action_bar,
            text="⚡ Quick Actions:",
            font=("Segoe UI", 10, "bold"),
            fg=THEME["text_dark"],
            bg=THEME["bg_card"]
        ).pack(side="left", padx=(10, 16))

        btn_issue = tk.Button(
            action_bar,
            text="➕ Issue a Book",
            font=("Segoe UI", 9, "bold"),
            bg=THEME["primary"],
            fg="white",
            bd=0,
            padx=14,
            pady=6,
            cursor="hand2",
            command=lambda: self.controller.navigate_to("issue")
        )
        btn_issue.pack(side="left", padx=6)

        btn_ret = tk.Button(
            action_bar,
            text="📥 Return a Book",
            font=("Segoe UI", 9, "bold"),
            bg=THEME["success"],
            fg="white",
            bd=0,
            padx=14,
            pady=6,
            cursor="hand2",
            command=lambda: self.controller.navigate_to("return")
        )
        btn_ret.pack(side="left", padx=6)

        btn_add_b = tk.Button(
            action_bar,
            text="📚 Add Book",
            font=("Segoe UI", 9),
            bg="#E2E8F0",
            fg=THEME["text_dark"],
            bd=0,
            padx=12,
            pady=6,
            cursor="hand2",
            command=lambda: self.controller.navigate_to("books")
        )
        btn_add_b.pack(side="left", padx=6)

        btn_add_m = tk.Button(
            action_bar,
            text="👥 Add Member",
            font=("Segoe UI", 9),
            bg="#E2E8F0",
            fg=THEME["text_dark"],
            bd=0,
            padx=12,
            pady=6,
            cursor="hand2",
            command=lambda: self.controller.navigate_to("members")
        )
        btn_add_m.pack(side="left", padx=6)

        # ==================== ACTIVE & OVERDUE LIST ====================
        table_container = tk.Frame(self, bg=THEME["bg_card"], bd=1, relief="solid")
        table_container.configure(highlightbackground=THEME["border"])
        table_container.pack(fill="both", expand=True)

        tbl_hdr = tk.Frame(table_container, bg=THEME["bg_card"], padx=16, pady=12)
        tbl_hdr.pack(fill="x")

        tk.Label(
            tbl_hdr,
            text="⚠️ Currently Borrowed Books & Overdue Alerts",
            font=("Segoe UI", 12, "bold"),
            fg=THEME["text_dark"],
            bg=THEME["bg_card"]
        ).pack(side="left")

        tk.Label(
            tbl_hdr,
            text="Double-click an overdue item to quickly process return",
            font=("Segoe UI", 8, "italic"),
            fg=THEME["text_muted"],
            bg=THEME["bg_card"]
        ).pack(side="right")

        # Treeview for currently issued books
        columns = ("id", "book_title", "member_name", "issue_date", "due_date", "status_text", "fine_est")
        self.tree = ttk.Treeview(table_container, columns=columns, show="headings", selectmode="browse")

        self.tree.heading("id", text="# ID")
        self.tree.heading("book_title", text="Book Title")
        self.tree.heading("member_name", text="Member Name")
        self.tree.heading("issue_date", text="Issue Date")
        self.tree.heading("due_date", text="Due Date")
        self.tree.heading("status_text", text="Loan Status")
        self.tree.heading("fine_est", text="Overdue Fine")

        self.tree.column("id", width=60, anchor="center")
        self.tree.column("book_title", width=260, anchor="w")
        self.tree.column("member_name", width=180, anchor="w")
        self.tree.column("issue_date", width=110, anchor="center")
        self.tree.column("due_date", width=110, anchor="center")
        self.tree.column("status_text", width=130, anchor="center")
        self.tree.column("fine_est", width=120, anchor="center")

        scrollbar = ttk.Scrollbar(table_container, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True, padx=(12, 0), pady=(0, 12))
        scrollbar.pack(side="right", fill="y", padx=(0, 12), pady=(0, 12))

        # Tag styles for overdue vs active
        self.tree.tag_configure("overdue_row", background="#FEE2E2", foreground="#991B1B")
        self.tree.tag_configure("normal_row", background="#FFFFFF", foreground=THEME["text_dark"])

        self.tree.bind("<Double-1>", self.on_double_click_row)

        self.load_borrowed_records()

    def load_borrowed_records(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        records = database.get_all_transactions(status_filter="All")
        # Keep only currently active/issued records
        active = [r for r in records if r["status"] == "Issued"]

        for r in active:
            if r["is_overdue"]:
                status_str = f"⚠️ {r['days_overdue']} Days Overdue"
                fine_str = f"₹ {r['calculated_fine']:.2f}"
                tag = "overdue_row"
            else:
                status_str = "🟢 Active (On Time)"
                fine_str = "₹ 0.00"
                tag = "normal_row"

            self.tree.insert(
                "",
                "end",
                values=(
                    r["id"],
                    r["book_title"],
                    f"{r['member_name']} ({r['member_code']})",
                    r["issue_date"],
                    r["due_date"],
                    status_str,
                    fine_str
                ),
                tags=(tag,)
            )

    def on_double_click_row(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        item_vals = self.tree.item(selected[0], "values")
        issue_id = int(item_vals[0])
        # Open Return Modal directly
        open_return_dialog(self, issue_id, on_success=lambda: self.controller.navigate_to("dashboard"))


# ==================== 2. BOOKS MANAGEMENT VIEW ====================
class BooksView(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=THEME["bg_main"])
        self.controller = controller
        self.pack(fill="both", expand=True)
        self.build_ui()

    def build_ui(self):
        # Header & Action Toolbar
        hdr = tk.Frame(self, bg=THEME["bg_main"])
        hdr.pack(fill="x", pady=(0, 14))

        tk.Label(
            hdr,
            text="📖 Book Catalog & Inventory",
            font=("Segoe UI", 18, "bold"),
            fg=THEME["text_dark"],
            bg=THEME["bg_main"]
        ).pack(side="left")

        btn_add = tk.Button(
            hdr,
            text="➕ Add New Book",
            font=("Segoe UI", 9, "bold"),
            bg=THEME["primary"],
            fg="white",
            bd=0,
            padx=14,
            pady=7,
            cursor="hand2",
            command=self.open_add_book_dialog
        )
        btn_add.pack(side="right")

        btn_export = tk.Button(
            hdr,
            text="📄 Export to CSV",
            font=("Segoe UI", 9),
            bg="#E2E8F0",
            fg=THEME["text_dark"],
            bd=0,
            padx=12,
            pady=7,
            cursor="hand2",
            command=self.export_books_csv
        )
        btn_export.pack(side="right", padx=(0, 8))

        # Filter and Search Bar
        filter_bar = tk.Frame(self, bg=THEME["bg_card"], bd=1, relief="solid")
        filter_bar.configure(highlightbackground=THEME["border"])
        filter_bar.pack(fill="x", pady=(0, 14), padx=0, ipady=8, ipadx=12)

        tk.Label(filter_bar, text="🔍 Search:", font=("Segoe UI", 9, "bold"), bg=THEME["bg_card"]).pack(side="left", padx=(8, 4))
        self.ent_search = tk.Entry(filter_bar, font=("Segoe UI", 10), width=28)
        self.ent_search.pack(side="left", padx=4)
        self.ent_search.bind("<KeyRelease>", lambda e: self.load_books())

        tk.Label(filter_bar, text="Category:", font=("Segoe UI", 9, "bold"), bg=THEME["bg_card"]).pack(side="left", padx=(16, 4))
        categories = ["All"] + database.get_categories()
        self.cmb_category = ttk.Combobox(filter_bar, values=categories, state="readonly", width=18, font=("Segoe UI", 9))
        self.cmb_category.current(0)
        self.cmb_category.pack(side="left", padx=4)
        self.cmb_category.bind("<<ComboboxSelected>>", lambda e: self.load_books())

        btn_clear = tk.Button(
            filter_bar,
            text="Reset Filter",
            font=("Segoe UI", 8),
            bg="#F1F5F9",
            fg=THEME["text_muted"],
            bd=0,
            padx=8,
            pady=4,
            command=self.reset_filters
        )
        btn_clear.pack(side="left", padx=8)

        # Right side operations for selected row
        btn_del = tk.Button(
            filter_bar,
            text="🗑️ Delete",
            font=("Segoe UI", 9),
            bg="#FEE2E2",
            fg="#991B1B",
            bd=0,
            padx=10,
            pady=4,
            cursor="hand2",
            command=self.delete_selected_book
        )
        btn_del.pack(side="right", padx=6)

        btn_edit = tk.Button(
            filter_bar,
            text="✏️ Edit Book",
            font=("Segoe UI", 9),
            bg="#E0E7FF",
            fg="#3730A3",
            bd=0,
            padx=10,
            pady=4,
            cursor="hand2",
            command=self.open_edit_book_dialog
        )
        btn_edit.pack(side="right", padx=6)

        # Main Table Container
        table_card = tk.Frame(self, bg=THEME["bg_card"], bd=1, relief="solid")
        table_card.configure(highlightbackground=THEME["border"])
        table_card.pack(fill="both", expand=True)

        cols = ("id", "isbn", "title", "author", "category", "copies", "shelf", "status")
        self.tree = ttk.Treeview(table_card, columns=cols, show="headings", selectmode="browse")

        self.tree.heading("id", text="#")
        self.tree.heading("isbn", text="ISBN")
        self.tree.heading("title", text="Book Title")
        self.tree.heading("author", text="Author")
        self.tree.heading("category", text="Category")
        self.tree.heading("copies", text="Copies (Avail / Total)")
        self.tree.heading("shelf", text="Shelf / Rack")
        self.tree.heading("status", text="Availability")

        self.tree.column("id", width=40, anchor="center")
        self.tree.column("isbn", width=130, anchor="w")
        self.tree.column("title", width=250, anchor="w")
        self.tree.column("author", width=180, anchor="w")
        self.tree.column("category", width=140, anchor="w")
        self.tree.column("copies", width=130, anchor="center")
        self.tree.column("shelf", width=100, anchor="center")
        self.tree.column("status", width=110, anchor="center")

        sb = ttk.Scrollbar(table_card, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)

        self.tree.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=10)
        sb.pack(side="right", fill="y", padx=(0, 10), pady=10)

        self.tree.tag_configure("out_of_stock", background="#FEF2F2", foreground="#991B1B")
        self.tree.tag_configure("in_stock", background="#FFFFFF", foreground=THEME["text_dark"])

        self.tree.bind("<Double-1>", lambda e: self.open_edit_book_dialog())

        self.load_books()

    def reset_filters(self):
        self.ent_search.delete(0, "end")
        self.cmb_category.current(0)
        self.load_books()

    def load_books(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        search = self.ent_search.get().strip()
        cat = self.cmb_category.get()
        books = database.get_all_books(search_query=search, category_filter=cat)

        for b in books:
            avail = b["available_copies"]
            total = b["total_copies"]
            copies_text = f"{avail} / {total}"

            if avail > 0:
                status_text = "🟢 In Stock"
                tag = "in_stock"
            else:
                status_text = "🔴 Out of Stock"
                tag = "out_of_stock"

            self.tree.insert(
                "",
                "end",
                values=(
                    b["id"],
                    b["isbn"],
                    b["title"],
                    b["author"],
                    b["category"],
                    copies_text,
                    b["shelf_location"] or "—",
                    status_text
                ),
                tags=(tag,)
            )

    def open_add_book_dialog(self):
        BookFormModal(self, title="Add New Book", on_save=self.load_books)

    def open_edit_book_dialog(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Select Book", "Please select a book from the table to edit.")
            return
        book_id = int(self.tree.item(selected[0], "values")[0])
        book = database.get_book_by_id(book_id)
        if book:
            BookFormModal(self, title="Edit Book Details", book_data=book, on_save=self.load_books)

    def delete_selected_book(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Select Book", "Please select a book to delete.")
            return

        book_id = int(self.tree.item(selected[0], "values")[0])
        book_title = self.tree.item(selected[0], "values")[2]

        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete '{book_title}'?\nThis cannot be undone."
        )
        if confirm:
            success, msg = database.delete_book(book_id)
            if success:
                messagebox.showinfo("Deleted", msg)
                self.load_books()
            else:
                messagebox.showerror("Error", msg)

    def export_books_csv(self):
        books = database.get_all_books()
        export_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "books_inventory.csv")
        try:
            with open(export_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["ID", "ISBN", "Title", "Author", "Category", "Total Copies", "Available Copies", "Shelf Location"])
                for b in books:
                    writer.writerow([b["id"], b["isbn"], b["title"], b["author"], b["category"], b["total_copies"], b["available_copies"], b["shelf_location"]])
            messagebox.showinfo("Export Successful", f"Book catalog exported to:\n{export_path}")
        except Exception as e:
            messagebox.showerror("Export Failed", str(e))


class BookFormModal(tk.Toplevel):
    def __init__(self, parent, title="Book Form", book_data=None, on_save=None):
        super().__init__(parent)
        self.title(title)
        self.geometry("480x520")
        self.resizable(False, False)
        self.configure(bg="#FFFFFF")
        self.transient(parent)
        self.grab_set()

        self.book_data = book_data
        self.on_save = on_save

        # Center relative to parent
        self.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() // 2) - 240
        y = parent.winfo_rooty() + (parent.winfo_height() // 2) - 260
        self.geometry(f"+{max(0, x)}+{max(0, y)}")

        self.build_form()

    def build_form(self):
        container = tk.Frame(self, bg="#FFFFFF", padx=24, pady=20)
        container.pack(fill="both", expand=True)

        header_txt = "Edit Book Details" if self.book_data else "Add New Book to Catalog"
        tk.Label(container, text=header_txt, font=("Segoe UI", 14, "bold"), fg=THEME["text_dark"], bg="#FFFFFF").pack(anchor="w", pady=(0, 16))

        fields = [
            ("ISBN / Barcode *", "isbn"),
            ("Book Title *", "title"),
            ("Author *", "author"),
            ("Category / Subject *", "category"),
            ("Total Copies *", "total_copies"),
            ("Shelf / Rack Location", "shelf_location")
        ]

        self.entries = {}

        for label_text, key in fields:
            f_group = tk.Frame(container, bg="#FFFFFF")
            f_group.pack(fill="x", pady=5)

            tk.Label(f_group, text=label_text, font=("Segoe UI", 9, "bold"), fg="#334155", bg="#FFFFFF").pack(anchor="w")
            ent = tk.Entry(f_group, font=("Segoe UI", 10), bd=1, relief="solid")
            ent.pack(fill="x", pady=(2, 0), ipady=3)
            self.entries[key] = ent

        # Populate if editing
        if self.book_data:
            self.entries["isbn"].insert(0, self.book_data["isbn"])
            self.entries["title"].insert(0, self.book_data["title"])
            self.entries["author"].insert(0, self.book_data["author"])
            self.entries["category"].insert(0, self.book_data["category"])
            self.entries["total_copies"].insert(0, str(self.book_data["total_copies"]))
            self.entries["shelf_location"].insert(0, self.book_data["shelf_location"] or "")
        else:
            self.entries["total_copies"].insert(0, "3")

        # Buttons
        btn_frame = tk.Frame(container, bg="#FFFFFF", pady=16)
        btn_frame.pack(fill="x", side="bottom")

        btn_cancel = tk.Button(
            btn_frame,
            text="Cancel",
            font=("Segoe UI", 9),
            bg="#F1F5F9",
            fg=THEME["text_muted"],
            bd=0,
            padx=14,
            pady=7,
            command=self.destroy
        )
        btn_cancel.pack(side="right", padx=(8, 0))

        btn_save = tk.Button(
            btn_frame,
            text="Save Book" if not self.book_data else "Update Book",
            font=("Segoe UI", 9, "bold"),
            bg=THEME["primary"],
            fg="white",
            bd=0,
            padx=16,
            pady=7,
            cursor="hand2",
            command=self.save_book
        )
        btn_save.pack(side="right")

    def save_book(self):
        isbn = self.entries["isbn"].get().strip()
        title = self.entries["title"].get().strip()
        author = self.entries["author"].get().strip()
        category = self.entries["category"].get().strip()
        total_copies_str = self.entries["total_copies"].get().strip()
        shelf = self.entries["shelf_location"].get().strip()

        if not isbn or not title or not author or not category or not total_copies_str:
            messagebox.showwarning("Validation Error", "Please fill in all required fields (*).")
            return

        try:
            total_copies = int(total_copies_str)
            if total_copies <= 0:
                raise ValueError()
        except ValueError:
            messagebox.showwarning("Invalid Input", "Total copies must be a positive integer.")
            return

        if self.book_data:
            success, msg = database.update_book(
                self.book_data["id"], isbn, title, author, category, total_copies, shelf
            )
        else:
            success, msg = database.add_book(isbn, title, author, category, total_copies, shelf)

        if success:
            messagebox.showinfo("Success", msg)
            if self.on_save:
                self.on_save()
            self.destroy()
        else:
            messagebox.showerror("Error", msg)


# ==================== 3. MEMBERS MANAGEMENT VIEW ====================
class MembersView(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=THEME["bg_main"])
        self.controller = controller
        self.pack(fill="both", expand=True)
        self.build_ui()

    def build_ui(self):
        hdr = tk.Frame(self, bg=THEME["bg_main"])
        hdr.pack(fill="x", pady=(0, 14))

        tk.Label(
            hdr,
            text="👥 Member Directory",
            font=("Segoe UI", 18, "bold"),
            fg=THEME["text_dark"],
            bg=THEME["bg_main"]
        ).pack(side="left")

        btn_add = tk.Button(
            hdr,
            text="➕ Add New Member",
            font=("Segoe UI", 9, "bold"),
            bg=THEME["primary"],
            fg="white",
            bd=0,
            padx=14,
            pady=7,
            cursor="hand2",
            command=self.open_add_member_dialog
        )
        btn_add.pack(side="right")

        btn_export = tk.Button(
            hdr,
            text="📄 Export Members",
            font=("Segoe UI", 9),
            bg="#E2E8F0",
            fg=THEME["text_dark"],
            bd=0,
            padx=12,
            pady=7,
            cursor="hand2",
            command=self.export_members_csv
        )
        btn_export.pack(side="right", padx=(0, 8))

        # Filter bar
        filter_bar = tk.Frame(self, bg=THEME["bg_card"], bd=1, relief="solid")
        filter_bar.configure(highlightbackground=THEME["border"])
        filter_bar.pack(fill="x", pady=(0, 14), ipady=8, ipadx=12)

        tk.Label(filter_bar, text="🔍 Search:", font=("Segoe UI", 9, "bold"), bg=THEME["bg_card"]).pack(side="left", padx=(8, 4))
        self.ent_search = tk.Entry(filter_bar, font=("Segoe UI", 10), width=28)
        self.ent_search.pack(side="left", padx=4)
        self.ent_search.bind("<KeyRelease>", lambda e: self.load_members())

        tk.Label(filter_bar, text="Type:", font=("Segoe UI", 9, "bold"), bg=THEME["bg_card"]).pack(side="left", padx=(16, 4))
        self.cmb_type = ttk.Combobox(filter_bar, values=["All", "Student", "Faculty"], state="readonly", width=14, font=("Segoe UI", 9))
        self.cmb_type.current(0)
        self.cmb_type.pack(side="left", padx=4)
        self.cmb_type.bind("<<ComboboxSelected>>", lambda e: self.load_members())

        btn_del = tk.Button(
            filter_bar,
            text="🗑️ Delete",
            font=("Segoe UI", 9),
            bg="#FEE2E2",
            fg="#991B1B",
            bd=0,
            padx=10,
            pady=4,
            cursor="hand2",
            command=self.delete_selected_member
        )
        btn_del.pack(side="right", padx=6)

        btn_edit = tk.Button(
            filter_bar,
            text="✏️ Edit Member",
            font=("Segoe UI", 9),
            bg="#E0E7FF",
            fg="#3730A3",
            bd=0,
            padx=10,
            pady=4,
            cursor="hand2",
            command=self.open_edit_member_dialog
        )
        btn_edit.pack(side="right", padx=6)

        # Table
        table_card = tk.Frame(self, bg=THEME["bg_card"], bd=1, relief="solid")
        table_card.configure(highlightbackground=THEME["border"])
        table_card.pack(fill="both", expand=True)

        cols = ("id", "member_id", "name", "type", "phone", "email", "join_date")
        self.tree = ttk.Treeview(table_card, columns=cols, show="headings", selectmode="browse")

        self.tree.heading("id", text="#")
        self.tree.heading("member_id", text="Member ID")
        self.tree.heading("name", text="Full Name")
        self.tree.heading("type", text="Role / Type")
        self.tree.heading("phone", text="Phone Number")
        self.tree.heading("email", text="Email Address")
        self.tree.heading("join_date", text="Registration Date")

        self.tree.column("id", width=40, anchor="center")
        self.tree.column("member_id", width=120, anchor="center")
        self.tree.column("name", width=220, anchor="w")
        self.tree.column("type", width=110, anchor="center")
        self.tree.column("phone", width=140, anchor="center")
        self.tree.column("email", width=220, anchor="w")
        self.tree.column("join_date", width=130, anchor="center")

        sb = ttk.Scrollbar(table_card, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)

        self.tree.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=10)
        sb.pack(side="right", fill="y", padx=(0, 10), pady=10)

        self.tree.bind("<Double-1>", lambda e: self.open_edit_member_dialog())

        self.load_members()

    def load_members(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        search = self.ent_search.get().strip()
        m_type = self.cmb_type.get()
        members = database.get_all_members(search_query=search, type_filter=m_type)

        for m in members:
            self.tree.insert(
                "",
                "end",
                values=(
                    m["id"],
                    m["member_id"],
                    m["name"],
                    m["member_type"],
                    m["phone"],
                    m["email"] or "—",
                    m["join_date"]
                )
            )

    def open_add_member_dialog(self):
        MemberFormModal(self, title="Add New Member", on_save=self.load_members)

    def open_edit_member_dialog(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Select Member", "Please select a member from the table to edit.")
            return
        m_id = int(self.tree.item(selected[0], "values")[0])
        member = database.get_member_by_id(m_id)
        if member:
            MemberFormModal(self, title="Edit Member Details", member_data=member, on_save=self.load_members)

    def delete_selected_member(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Select Member", "Please select a member to delete.")
            return

        m_id = int(self.tree.item(selected[0], "values")[0])
        m_name = self.tree.item(selected[0], "values")[2]

        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete member '{m_name}'?\nThis will check if any books are currently borrowed."
        )
        if confirm:
            success, msg = database.delete_member(m_id)
            if success:
                messagebox.showinfo("Deleted", msg)
                self.load_members()
            else:
                messagebox.showerror("Cannot Delete", msg)

    def export_members_csv(self):
        members = database.get_all_members()
        export_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "members_list.csv")
        try:
            with open(export_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["ID", "Member ID", "Name", "Role", "Phone", "Email", "Join Date"])
                for m in members:
                    writer.writerow([m["id"], m["member_id"], m["name"], m["member_type"], m["phone"], m["email"], m["join_date"]])
            messagebox.showinfo("Export Successful", f"Members list exported to:\n{export_path}")
        except Exception as e:
            messagebox.showerror("Export Failed", str(e))


class MemberFormModal(tk.Toplevel):
    def __init__(self, parent, title="Member Form", member_data=None, on_save=None):
        super().__init__(parent)
        self.title(title)
        self.geometry("450x460")
        self.resizable(False, False)
        self.configure(bg="#FFFFFF")
        self.transient(parent)
        self.grab_set()

        self.member_data = member_data
        self.on_save = on_save

        # Center relative to parent
        self.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() // 2) - 225
        y = parent.winfo_rooty() + (parent.winfo_height() // 2) - 230
        self.geometry(f"+{max(0, x)}+{max(0, y)}")

        self.build_form()

    def build_form(self):
        container = tk.Frame(self, bg="#FFFFFF", padx=24, pady=20)
        container.pack(fill="both", expand=True)

        header_txt = "Edit Member Information" if self.member_data else "Register New Member"
        tk.Label(container, text=header_txt, font=("Segoe UI", 14, "bold"), fg=THEME["text_dark"], bg="#FFFFFF").pack(anchor="w", pady=(0, 16))

        # Member ID
        tk.Label(container, text="Member ID / Roll No *", font=("Segoe UI", 9, "bold"), fg="#334155", bg="#FFFFFF").pack(anchor="w")
        self.ent_mid = tk.Entry(container, font=("Segoe UI", 10), bd=1, relief="solid")
        self.ent_mid.pack(fill="x", pady=(2, 8), ipady=3)

        # Full Name
        tk.Label(container, text="Full Name *", font=("Segoe UI", 9, "bold"), fg="#334155", bg="#FFFFFF").pack(anchor="w")
        self.ent_name = tk.Entry(container, font=("Segoe UI", 10), bd=1, relief="solid")
        self.ent_name.pack(fill="x", pady=(2, 8), ipady=3)

        # Phone
        tk.Label(container, text="Phone Number *", font=("Segoe UI", 9, "bold"), fg="#334155", bg="#FFFFFF").pack(anchor="w")
        self.ent_phone = tk.Entry(container, font=("Segoe UI", 10), bd=1, relief="solid")
        self.ent_phone.pack(fill="x", pady=(2, 8), ipady=3)

        # Email
        tk.Label(container, text="Email Address", font=("Segoe UI", 9, "bold"), fg="#334155", bg="#FFFFFF").pack(anchor="w")
        self.ent_email = tk.Entry(container, font=("Segoe UI", 10), bd=1, relief="solid")
        self.ent_email.pack(fill="x", pady=(2, 8), ipady=3)

        # Member Type
        tk.Label(container, text="Membership Type", font=("Segoe UI", 9, "bold"), fg="#334155", bg="#FFFFFF").pack(anchor="w")
        self.cmb_mtype = ttk.Combobox(container, values=["Student", "Faculty", "Staff", "Guest"], state="readonly", font=("Segoe UI", 9))
        self.cmb_mtype.current(0)
        self.cmb_mtype.pack(fill="x", pady=(2, 16), ipady=2)

        if self.member_data:
            self.ent_mid.insert(0, self.member_data["member_id"])
            self.ent_name.insert(0, self.member_data["name"])
            self.ent_phone.insert(0, self.member_data["phone"])
            self.ent_email.insert(0, self.member_data["email"] or "")
            if self.member_data["member_type"] in ["Student", "Faculty", "Staff", "Guest"]:
                self.cmb_mtype.set(self.member_data["member_type"])
        else:
            # Generate suggested ID like MEM-106
            all_m = database.get_all_members()
            self.ent_mid.insert(0, f"MEM-{101 + len(all_m)}")

        # Action Buttons
        btn_frame = tk.Frame(container, bg="#FFFFFF")
        btn_frame.pack(fill="x", side="bottom")

        btn_cancel = tk.Button(
            btn_frame,
            text="Cancel",
            font=("Segoe UI", 9),
            bg="#F1F5F9",
            fg=THEME["text_muted"],
            bd=0,
            padx=14,
            pady=7,
            command=self.destroy
        )
        btn_cancel.pack(side="right", padx=(8, 0))

        btn_save = tk.Button(
            btn_frame,
            text="Save Member" if not self.member_data else "Update Details",
            font=("Segoe UI", 9, "bold"),
            bg=THEME["primary"],
            fg="white",
            bd=0,
            padx=16,
            pady=7,
            cursor="hand2",
            command=self.save_member
        )
        btn_save.pack(side="right")

    def save_member(self):
        mid = self.ent_mid.get().strip()
        name = self.ent_name.get().strip()
        phone = self.ent_phone.get().strip()
        email = self.ent_email.get().strip()
        mtype = self.cmb_mtype.get().strip()

        if not mid or not name or not phone:
            messagebox.showwarning("Validation Error", "Please fill Member ID, Full Name, and Phone Number.")
            return

        if self.member_data:
            success, msg = database.update_member(self.member_data["id"], mid, name, phone, email, mtype)
        else:
            success, msg = database.add_member(mid, name, phone, email, mtype)

        if success:
            messagebox.showinfo("Success", msg)
            if self.on_save:
                self.on_save()
            self.destroy()
        else:
            messagebox.showerror("Error", msg)


# ==================== 4. ISSUE BOOK VIEW ====================
class IssueBookView(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=THEME["bg_main"])
        self.controller = controller
        self.pack(fill="both", expand=True)
        self.books = []
        self.members = []
        self.build_ui()

    def build_ui(self):
        hdr = tk.Frame(self, bg=THEME["bg_main"])
        hdr.pack(fill="x", pady=(0, 16))

        tk.Label(
            hdr,
            text="🔄 Issue Book to Member",
            font=("Segoe UI", 18, "bold"),
            fg=THEME["text_dark"],
            bg=THEME["bg_main"]
        ).pack(side="left")

        # Two-column layout: Left form (450px), Right helper/preview table
        content_box = tk.Frame(self, bg=THEME["bg_main"])
        content_box.pack(fill="both", expand=True)
        content_box.grid_columnconfigure(0, weight=1)
        content_box.grid_columnconfigure(1, weight=1)
        content_box.grid_rowconfigure(0, weight=1)

        # ==================== LEFT: ISSUE FORM ====================
        form_card = tk.Frame(content_box, bg=THEME["bg_card"], bd=1, relief="solid")
        form_card.configure(highlightbackground=THEME["border"])
        form_card.grid(row=0, column=0, sticky="nsew", padx=(0, 12), ipadx=16, ipady=16)

        tk.Label(
            form_card,
            text="Issue Details",
            font=("Segoe UI", 13, "bold"),
            fg=THEME["text_dark"],
            bg=THEME["bg_card"]
        ).pack(anchor="w", padx=16, pady=(12, 16))

        # Select Book
        tk.Label(form_card, text="1. Select Book *", font=("Segoe UI", 9, "bold"), fg="#334155", bg=THEME["bg_card"]).pack(anchor="w", padx=16)
        self.cmb_book = ttk.Combobox(form_card, state="readonly", font=("Segoe UI", 9))
        self.cmb_book.pack(fill="x", padx=16, pady=(3, 12), ipady=3)
        self.cmb_book.bind("<<ComboboxSelected>>", self.on_book_selected)

        self.lbl_book_info = tk.Label(form_card, text="Available Copies: -", font=("Segoe UI", 8, "italic"), fg=THEME["text_muted"], bg=THEME["bg_card"])
        self.lbl_book_info.pack(anchor="w", padx=16, pady=(0, 10))

        # Select Member
        tk.Label(form_card, text="2. Select Member *", font=("Segoe UI", 9, "bold"), fg="#334155", bg=THEME["bg_card"]).pack(anchor="w", padx=16)
        self.cmb_member = ttk.Combobox(form_card, state="readonly", font=("Segoe UI", 9))
        self.cmb_member.pack(fill="x", padx=16, pady=(3, 12), ipady=3)

        # Issue Date & Due Date
        date_frame = tk.Frame(form_card, bg=THEME["bg_card"])
        date_frame.pack(fill="x", padx=16, pady=(0, 12))
        date_frame.grid_columnconfigure(0, weight=1)
        date_frame.grid_columnconfigure(1, weight=1)

        today_str = datetime.now().strftime("%Y-%m-%d")
        loan_days = int(database.get_setting("default_loan_days", "14"))
        due_str = (datetime.now() + timedelta(days=loan_days)).strftime("%Y-%m-%d")

        # Issue Date
        f_idate = tk.Frame(date_frame, bg=THEME["bg_card"])
        f_idate.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        tk.Label(f_idate, text="Issue Date (YYYY-MM-DD)", font=("Segoe UI", 9, "bold"), fg="#334155", bg=THEME["bg_card"]).pack(anchor="w")
        self.ent_issue_date = tk.Entry(f_idate, font=("Segoe UI", 9), bd=1, relief="solid")
        self.ent_issue_date.insert(0, today_str)
        self.ent_issue_date.pack(fill="x", pady=(2, 0), ipady=3)

        # Due Date
        f_ddate = tk.Frame(date_frame, bg=THEME["bg_card"])
        f_ddate.grid(row=0, column=1, sticky="ew", padx=(6, 0))
        tk.Label(f_ddate, text="Due Date (YYYY-MM-DD)", font=("Segoe UI", 9, "bold"), fg="#334155", bg=THEME["bg_card"]).pack(anchor="w")
        self.ent_due_date = tk.Entry(f_ddate, font=("Segoe UI", 9), bd=1, relief="solid")
        self.ent_due_date.insert(0, due_str)
        self.ent_due_date.pack(fill="x", pady=(2, 0), ipady=3)

        # Remarks / Notes
        tk.Label(form_card, text="Remarks / Notes (Optional)", font=("Segoe UI", 9, "bold"), fg="#334155", bg=THEME["bg_card"]).pack(anchor="w", padx=16)
        self.ent_notes = tk.Entry(form_card, font=("Segoe UI", 9), bd=1, relief="solid")
        self.ent_notes.pack(fill="x", padx=16, pady=(3, 16), ipady=3)

        # Submit Button
        btn_submit = tk.Button(
            form_card,
            text="✅ Confirm & Issue Book",
            font=("Segoe UI", 10, "bold"),
            bg=THEME["primary"],
            fg="white",
            bd=0,
            padx=16,
            pady=10,
            cursor="hand2",
            command=self.submit_issue
        )
        btn_submit.pack(fill="x", padx=16, pady=(10, 0))

        # ==================== RIGHT: RECENT ISSUED PREVIEW ====================
        preview_card = tk.Frame(content_box, bg=THEME["bg_card"], bd=1, relief="solid")
        preview_card.configure(highlightbackground=THEME["border"])
        preview_card.grid(row=0, column=1, sticky="nsew", padx=(12, 0))

        tk.Label(
            preview_card,
            text="Active Issued Books on Record",
            font=("Segoe UI", 12, "bold"),
            fg=THEME["text_dark"],
            bg=THEME["bg_card"]
        ).pack(anchor="w", padx=16, pady=(14, 10))

        p_cols = ("book", "member", "due", "status")
        self.tree_recent = ttk.Treeview(preview_card, columns=p_cols, show="headings", selectmode="browse")
        self.tree_recent.heading("book", text="Book")
        self.tree_recent.heading("member", text="Member")
        self.tree_recent.heading("due", text="Due Date")
        self.tree_recent.heading("status", text="Status")

        self.tree_recent.column("book", width=180, anchor="w")
        self.tree_recent.column("member", width=130, anchor="w")
        self.tree_recent.column("due", width=95, anchor="center")
        self.tree_recent.column("status", width=90, anchor="center")

        sb_p = ttk.Scrollbar(preview_card, orient="vertical", command=self.tree_recent.yview)
        self.tree_recent.configure(yscrollcommand=sb_p.set)

        self.tree_recent.pack(side="left", fill="both", expand=True, padx=(12, 0), pady=(0, 12))
        sb_p.pack(side="right", fill="y", padx=(0, 12), pady=(0, 12))

        self.tree_recent.tag_configure("due_alert", background="#FEE2E2", foreground="#991B1B")

        self.refresh_dropdowns()
        self.load_recent_issues()

    def refresh_dropdowns(self):
        # Load available books
        all_books = database.get_all_books()
        self.books = [b for b in all_books if b["available_copies"] > 0]
        book_options = [f"#{b['id']} | {b['title']} (Avail: {b['available_copies']})" for b in self.books]
        self.cmb_book["values"] = book_options
        if book_options:
            self.cmb_book.current(0)
            self.on_book_selected(None)

        # Load members
        self.members = database.get_all_members()
        member_options = [f"#{m['id']} | {m['name']} ({m['member_id']})" for m in self.members]
        self.cmb_member["values"] = member_options
        if member_options:
            self.cmb_member.current(0)

    def on_book_selected(self, event):
        idx = self.cmb_book.current()
        if idx >= 0 and idx < len(self.books):
            b = self.books[idx]
            self.lbl_book_info.config(
                text=f"Author: {b['author']} | Category: {b['category']} | Available: {b['available_copies']} of {b['total_copies']}",
                fg=THEME["success"]
            )

    def load_recent_issues(self):
        for item in self.tree_recent.get_children():
            self.tree_recent.delete(item)

        records = database.get_all_transactions(status_filter="All")
        active = [r for r in records if r["status"] == "Issued"]

        for r in active:
            status_text = "⚠️ Overdue" if r["is_overdue"] else "🟢 Active"
            tag = "due_alert" if r["is_overdue"] else ""
            self.tree_recent.insert(
                "",
                "end",
                values=(r["book_title"], r["member_name"], r["due_date"], status_text),
                tags=(tag,) if tag else ()
            )

    def submit_issue(self):
        book_idx = self.cmb_book.current()
        member_idx = self.cmb_member.current()

        if book_idx < 0:
            messagebox.showwarning("Selection Missing", "Please select an available book.")
            return
        if member_idx < 0:
            messagebox.showwarning("Selection Missing", "Please select a member.")
            return

        book = self.books[book_idx]
        member = self.members[member_idx]
        issue_d = self.ent_issue_date.get().strip()
        due_d = self.ent_due_date.get().strip()
        notes = self.ent_notes.get().strip()

        # Validate dates
        try:
            d1 = datetime.strptime(issue_d, "%Y-%m-%d")
            d2 = datetime.strptime(due_d, "%Y-%m-%d")
            if d2 <= d1:
                messagebox.showerror("Invalid Dates", "Due date must be after Issue date.")
                return
        except ValueError:
            messagebox.showerror("Date Format Error", "Dates must be in YYYY-MM-DD format.")
            return

        success, msg = database.issue_book(book["id"], member["id"], issue_d, due_d, notes)
        if success:
            messagebox.showinfo("Success", f"'{book['title']}' issued to {member['name']} successfully!\nDue date: {due_d}")
            self.refresh_dropdowns()
            self.load_recent_issues()
            self.ent_notes.delete(0, "end")
        else:
            messagebox.showerror("Issue Failed", msg)


# ==================== 5. RETURN BOOK VIEW & FINE CALCULATION ====================
class ReturnBookView(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=THEME["bg_main"])
        self.controller = controller
        self.pack(fill="both", expand=True)
        self.build_ui()

    def build_ui(self):
        hdr = tk.Frame(self, bg=THEME["bg_main"])
        hdr.pack(fill="x", pady=(0, 14))

        tk.Label(
            hdr,
            text="📥 Return Book & Calculate Fines",
            font=("Segoe UI", 18, "bold"),
            fg=THEME["text_dark"],
            bg=THEME["bg_main"]
        ).pack(side="left")

        btn_return_sel = tk.Button(
            hdr,
            text="📥 Process Return for Selected",
            font=("Segoe UI", 10, "bold"),
            bg=THEME["success"],
            fg="white",
            bd=0,
            padx=16,
            pady=7,
            cursor="hand2",
            command=self.process_selected_return
        )
        btn_return_sel.pack(side="right")

        # Instruction Banner
        fine_rate = database.get_setting("fine_per_day", "5.0")
        info_banner = tk.Frame(self, bg=THEME["info_light"], padx=14, pady=10)
        info_banner.pack(fill="x", pady=(0, 14))

        tk.Label(
            info_banner,
            text=f"💡 Policy: Late return fine is ₹{float(fine_rate):.2f} per day past the due date. The system automatically computes days overdue and displays the fine amount upon return.",
            font=("Segoe UI", 9),
            fg="#1E3A8A",
            bg=THEME["info_light"]
        ).pack(anchor="w")

        # Search Bar
        search_card = tk.Frame(self, bg=THEME["bg_card"], bd=1, relief="solid")
        search_card.configure(highlightbackground=THEME["border"])
        search_card.pack(fill="x", pady=(0, 12), ipady=6, ipadx=10)

        tk.Label(search_card, text="🔍 Search by Book or Member:", font=("Segoe UI", 9, "bold"), bg=THEME["bg_card"]).pack(side="left", padx=8)
        self.ent_search = tk.Entry(search_card, font=("Segoe UI", 10), width=32)
        self.ent_search.pack(side="left", padx=4)
        self.ent_search.bind("<KeyRelease>", lambda e: self.load_issued_books())

        # Table showing active loans
        table_card = tk.Frame(self, bg=THEME["bg_card"], bd=1, relief="solid")
        table_card.configure(highlightbackground=THEME["border"])
        table_card.pack(fill="both", expand=True)

        cols = ("id", "book", "member", "issue_d", "due_d", "overdue_d", "fine_est", "status")
        self.tree = ttk.Treeview(table_card, columns=cols, show="headings", selectmode="browse")

        self.tree.heading("id", text="Issue #")
        self.tree.heading("book", text="Book Title")
        self.tree.heading("member", text="Borrowed By")
        self.tree.heading("issue_d", text="Issued On")
        self.tree.heading("due_d", text="Due Date")
        self.tree.heading("overdue_d", text="Days Overdue")
        self.tree.heading("fine_est", text="Fine to Pay")
        self.tree.heading("status", text="Status")

        self.tree.column("id", width=60, anchor="center")
        self.tree.column("book", width=260, anchor="w")
        self.tree.column("member", width=190, anchor="w")
        self.tree.column("issue_d", width=110, anchor="center")
        self.tree.column("due_d", width=110, anchor="center")
        self.tree.column("overdue_d", width=110, anchor="center")
        self.tree.column("fine_est", width=110, anchor="center")
        self.tree.column("status", width=120, anchor="center")

        sb = ttk.Scrollbar(table_card, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)

        self.tree.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=10)
        sb.pack(side="right", fill="y", padx=(0, 10), pady=10)

        self.tree.tag_configure("late_row", background="#FEE2E2", foreground="#991B1B")
        self.tree.tag_configure("ok_row", background="#FFFFFF", foreground=THEME["text_dark"])

        self.tree.bind("<Double-1>", lambda e: self.process_selected_return())

        self.load_issued_books()

    def load_issued_books(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        search = self.ent_search.get().strip()
        records = database.get_all_transactions(status_filter="All", search_query=search)
        active = [r for r in records if r["status"] == "Issued"]

        for r in active:
            if r["is_overdue"]:
                overdue_str = f"{r['days_overdue']} Days Late"
                fine_str = f"₹ {r['calculated_fine']:.2f}"
                status_str = "⚠️ OVERDUE"
                tag = "late_row"
            else:
                overdue_str = "0 (On Time)"
                fine_str = "₹ 0.00"
                status_str = "🟢 Active"
                tag = "ok_row"

            self.tree.insert(
                "",
                "end",
                values=(
                    r["id"],
                    r["book_title"],
                    f"{r['member_name']} ({r['member_code']})",
                    r["issue_date"],
                    r["due_date"],
                    overdue_str,
                    fine_str,
                    status_str
                ),
                tags=(tag,)
            )

    def process_selected_return(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Select Record", "Please select an issued record to process its return.")
            return

        issue_id = int(self.tree.item(selected[0], "values")[0])
        open_return_dialog(self, issue_id, on_success=self.load_issued_books)


def open_return_dialog(parent, issue_id, on_success=None):
    """Modal dialog to return book with real-time fine calculation."""
    # Fetch transaction row
    records = database.get_all_transactions()
    target = next((r for r in records if r["id"] == issue_id), None)
    if not target:
        messagebox.showerror("Error", "Transaction record not found!")
        return

    dlg = tk.Toplevel(parent)
    dlg.title(f"Return Book - Issue #{issue_id}")
    dlg.geometry("480x480")
    dlg.resizable(False, False)
    dlg.configure(bg="#FFFFFF")
    dlg.transient(parent)
    dlg.grab_set()

    # Center relative to parent
    dlg.update_idletasks()
    x = parent.winfo_rootx() + (parent.winfo_width() // 2) - 240
    y = parent.winfo_rooty() + (parent.winfo_height() // 2) - 240
    dlg.geometry(f"+{max(0, x)}+{max(0, y)}")

    container = tk.Frame(dlg, bg="#FFFFFF", padx=24, pady=20)
    container.pack(fill="both", expand=True)

    tk.Label(container, text="Return Book & Fine Calculation", font=("Segoe UI", 14, "bold"), fg=THEME["text_dark"], bg="#FFFFFF").pack(anchor="w", pady=(0, 14))

    # Details Box
    box = tk.Frame(container, bg="#F8FAFC", bd=1, relief="solid", padx=14, pady=12)
    box.configure(highlightbackground="#E2E8F0")
    box.pack(fill="x", pady=(0, 14))

    def add_row(lbl, val, bold=False, color=THEME["text_dark"]):
        r = tk.Frame(box, bg="#F8FAFC")
        r.pack(fill="x", pady=2)
        tk.Label(r, text=lbl, font=("Segoe UI", 9, "bold"), fg=THEME["text_muted"], bg="#F8FAFC").pack(side="left")
        tk.Label(r, text=val, font=("Segoe UI", 9, "bold" if bold else "normal"), fg=color, bg="#F8FAFC").pack(side="right")

    add_row("Book Title:", target["book_title"])
    add_row("Member Name:", target["member_name"])
    add_row("Issue Date:", target["issue_date"])
    add_row("Due Date:", target["due_date"])

    # Overdue & Fine info
    days_late, fine_calc = database.calculate_fine(target["due_date"])
    if days_late > 0:
        add_row("Days Overdue:", f"{days_late} Days Late", bold=True, color="#DC2626")
        add_row("Computed Fine (₹):", f"₹ {fine_calc:.2f}", bold=True, color="#DC2626")
    else:
        add_row("Days Overdue:", "0 (Returned On Time)", bold=True, color="#059669")
        add_row("Computed Fine:", "₹ 0.00 (No fine)", bold=True, color="#059669")

    # Return Date
    tk.Label(container, text="Return Date (YYYY-MM-DD):", font=("Segoe UI", 9, "bold"), fg="#334155", bg="#FFFFFF").pack(anchor="w", pady=(8, 2))
    ent_ret_date = tk.Entry(container, font=("Segoe UI", 10), bd=1, relief="solid")
    ent_ret_date.insert(0, datetime.now().strftime("%Y-%m-%d"))
    ent_ret_date.pack(fill="x", ipady=3)

    # Fine Collected entry
    tk.Label(container, text="Fine Amount Collected (₹):", font=("Segoe UI", 9, "bold"), fg="#334155", bg="#FFFFFF").pack(anchor="w", pady=(10, 2))
    ent_fine = tk.Entry(container, font=("Segoe UI", 10), bd=1, relief="solid")
    ent_fine.insert(0, f"{fine_calc:.2f}")
    ent_fine.pack(fill="x", ipady=3)

    # Notes
    tk.Label(container, text="Return Notes / Book Condition:", font=("Segoe UI", 9, "bold"), fg="#334155", bg="#FFFFFF").pack(anchor="w", pady=(10, 2))
    ent_ret_notes = tk.Entry(container, font=("Segoe UI", 9), bd=1, relief="solid")
    ent_ret_notes.insert(0, "Returned in good condition" if days_late == 0 else f"Late return, fine ₹{fine_calc:.2f}")
    ent_ret_notes.pack(fill="x", ipady=3)

    # Action Buttons
    btn_frame = tk.Frame(container, bg="#FFFFFF")
    btn_frame.pack(fill="x", side="bottom", pady=(14, 0))

    btn_cancel = tk.Button(btn_frame, text="Cancel", font=("Segoe UI", 9), bg="#F1F5F9", fg=THEME["text_muted"], bd=0, padx=12, pady=7, command=dlg.destroy)
    btn_cancel.pack(side="right", padx=(8, 0))

    def confirm_return():
        ret_date = ent_ret_date.get().strip()
        notes = ent_ret_notes.get().strip()
        try:
            fine_paid_val = float(ent_fine.get().strip())
        except ValueError:
            messagebox.showerror("Invalid Fine", "Fine amount must be a valid number.")
            return

        success, msg = database.return_book(issue_id, ret_date, fine_paid_val, notes)
        if success:
            messagebox.showinfo("Return Complete", msg)
            if on_success:
                on_success()
            dlg.destroy()
        else:
            messagebox.showerror("Error", msg)

    btn_confirm = tk.Button(btn_frame, text="Confirm Return & Restore Book", font=("Segoe UI", 9, "bold"), bg=THEME["success"], fg="white", bd=0, padx=14, pady=7, cursor="hand2", command=confirm_return)
    btn_confirm.pack(side="right")


# ==================== 6. TRANSACTIONS & FINES LOG VIEW ====================
class TransactionsView(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=THEME["bg_main"])
        self.controller = controller
        self.pack(fill="both", expand=True)
        self.build_ui()

    def build_ui(self):
        hdr = tk.Frame(self, bg=THEME["bg_main"])
        hdr.pack(fill="x", pady=(0, 14))

        tk.Label(
            hdr,
            text="📜 Transaction History & Audit Log",
            font=("Segoe UI", 18, "bold"),
            fg=THEME["text_dark"],
            bg=THEME["bg_main"]
        ).pack(side="left")

        btn_export = tk.Button(
            hdr,
            text="📄 Export Audit Log",
            font=("Segoe UI", 9),
            bg="#E2E8F0",
            fg=THEME["text_dark"],
            bd=0,
            padx=12,
            pady=7,
            cursor="hand2",
            command=self.export_transactions_csv
        )
        btn_export.pack(side="right")

        # Filters
        filter_bar = tk.Frame(self, bg=THEME["bg_card"], bd=1, relief="solid")
        filter_bar.configure(highlightbackground=THEME["border"])
        filter_bar.pack(fill="x", pady=(0, 14), ipady=8, ipadx=12)

        tk.Label(filter_bar, text="🔍 Search:", font=("Segoe UI", 9, "bold"), bg=THEME["bg_card"]).pack(side="left", padx=(8, 4))
        self.ent_search = tk.Entry(filter_bar, font=("Segoe UI", 10), width=28)
        self.ent_search.pack(side="left", padx=4)
        self.ent_search.bind("<KeyRelease>", lambda e: self.load_transactions())

        tk.Label(filter_bar, text="Status Filter:", font=("Segoe UI", 9, "bold"), bg=THEME["bg_card"]).pack(side="left", padx=(16, 4))
        self.cmb_status = ttk.Combobox(filter_bar, values=["All", "Issued", "Overdue", "Returned"], state="readonly", width=14, font=("Segoe UI", 9))
        self.cmb_status.current(0)
        self.cmb_status.pack(side="left", padx=4)
        self.cmb_status.bind("<<ComboboxSelected>>", lambda e: self.load_transactions())

        # Table
        table_card = tk.Frame(self, bg=THEME["bg_card"], bd=1, relief="solid")
        table_card.configure(highlightbackground=THEME["border"])
        table_card.pack(fill="both", expand=True)

        cols = ("id", "book", "member", "issue_d", "due_d", "ret_d", "status", "fine", "notes")
        self.tree = ttk.Treeview(table_card, columns=cols, show="headings", selectmode="browse")

        self.tree.heading("id", text="#")
        self.tree.heading("book", text="Book Title")
        self.tree.heading("member", text="Member")
        self.tree.heading("issue_d", text="Issue Date")
        self.tree.heading("due_d", text="Due Date")
        self.tree.heading("ret_d", text="Returned Date")
        self.tree.heading("status", text="Status")
        self.tree.heading("fine", text="Fine (₹)")
        self.tree.heading("notes", text="Remarks")

        self.tree.column("id", width=45, anchor="center")
        self.tree.column("book", width=220, anchor="w")
        self.tree.column("member", width=150, anchor="w")
        self.tree.column("issue_d", width=95, anchor="center")
        self.tree.column("due_d", width=95, anchor="center")
        self.tree.column("ret_d", width=105, anchor="center")
        self.tree.column("status", width=95, anchor="center")
        self.tree.column("fine", width=80, anchor="center")
        self.tree.column("notes", width=160, anchor="w")

        sb = ttk.Scrollbar(table_card, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)

        self.tree.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=10)
        sb.pack(side="right", fill="y", padx=(0, 10), pady=10)

        self.tree.tag_configure("ret_tag", background="#F0FDF4", foreground="#166534")
        self.tree.tag_configure("overdue_tag", background="#FEF2F2", foreground="#991B1B")
        self.tree.tag_configure("active_tag", background="#FFFFFF", foreground=THEME["text_dark"])

        self.load_transactions()

    def load_transactions(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        search = self.ent_search.get().strip()
        status_f = self.cmb_status.get()
        records = database.get_all_transactions(status_filter=status_f, search_query=search)

        for r in records:
            if r["status"] == "Returned":
                tag = "ret_tag"
                st = "🟢 Returned"
            elif r["is_overdue"]:
                tag = "overdue_tag"
                st = "🔴 Overdue"
            else:
                tag = "active_tag"
                st = "🟡 Active"

            fine_display = f"₹ {r['fine_amount']:.2f}" if r["status"] == "Returned" else (f"₹ {r['calculated_fine']:.2f}" if r["is_overdue"] else "—")

            self.tree.insert(
                "",
                "end",
                values=(
                    r["id"],
                    r["book_title"],
                    f"{r['member_name']} ({r['member_code']})",
                    r["issue_date"],
                    r["due_date"],
                    r["return_date"] or "Active",
                    st,
                    fine_display,
                    r["notes"] or "—"
                ),
                tags=(tag,)
            )

    def export_transactions_csv(self):
        records = database.get_all_transactions()
        export_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "transactions_audit_log.csv")
        try:
            with open(export_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["ID", "Book Title", "ISBN", "Member Code", "Member Name", "Phone", "Issue Date", "Due Date", "Return Date", "Status", "Fine Amount", "Fine Paid", "Notes"])
                for r in records:
                    writer.writerow([r["id"], r["book_title"], r["isbn"], r["member_code"], r["member_name"], r["member_phone"], r["issue_date"], r["due_date"], r["return_date"], r["status"], r["fine_amount"], r["fine_paid"], r["notes"]])
            messagebox.showinfo("Export Successful", f"Transactions history exported to:\n{export_path}")
        except Exception as e:
            messagebox.showerror("Export Failed", str(e))


# ==================== 7. SETTINGS VIEW ====================
class SettingsView(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=THEME["bg_main"])
        self.controller = controller
        self.pack(fill="both", expand=True)
        self.build_ui()

    def build_ui(self):
        hdr = tk.Frame(self, bg=THEME["bg_main"])
        hdr.pack(fill="x", pady=(0, 16))

        tk.Label(
            hdr,
            text="⚙️ System Configuration & Policies",
            font=("Segoe UI", 18, "bold"),
            fg=THEME["text_dark"],
            bg=THEME["bg_main"]
        ).pack(side="left")

        card = tk.Frame(self, bg=THEME["bg_card"], bd=1, relief="solid", padx=24, pady=24)
        card.configure(highlightbackground=THEME["border"])
        card.pack(fill="both", expand=True)

        tk.Label(
            card,
            text="Fine & Loan Duration Rules",
            font=("Segoe UI", 13, "bold"),
            fg=THEME["text_dark"],
            bg=THEME["bg_card"]
        ).pack(anchor="w", pady=(0, 16))

        # Fine per day setting
        f1 = tk.Frame(card, bg=THEME["bg_card"])
        f1.pack(fill="x", pady=8)
        tk.Label(f1, text="Overdue Fine Rate (₹ per day):", font=("Segoe UI", 10, "bold"), fg="#334155", bg=THEME["bg_card"], width=28, anchor="w").pack(side="left")
        self.ent_fine_rate = tk.Entry(f1, font=("Segoe UI", 10), width=15, bd=1, relief="solid")
        self.ent_fine_rate.insert(0, database.get_setting("fine_per_day", "5.0"))
        self.ent_fine_rate.pack(side="left", padx=8, ipady=3)

        # Loan period setting
        f2 = tk.Frame(card, bg=THEME["bg_card"])
        f2.pack(fill="x", pady=8)
        tk.Label(f2, text="Default Loan Period (in days):", font=("Segoe UI", 10, "bold"), fg="#334155", bg=THEME["bg_card"], width=28, anchor="w").pack(side="left")
        self.ent_loan_days = tk.Entry(f2, font=("Segoe UI", 10), width=15, bd=1, relief="solid")
        self.ent_loan_days.insert(0, database.get_setting("default_loan_days", "14"))
        self.ent_loan_days.pack(side="left", padx=8, ipady=3)

        btn_save = tk.Button(
            card,
            text="💾 Save Configuration",
            font=("Segoe UI", 9, "bold"),
            bg=THEME["primary"],
            fg="white",
            bd=0,
            padx=16,
            pady=8,
            cursor="hand2",
            command=self.save_settings
        )
        btn_save.pack(anchor="w", pady=(16, 24))

        tk.Frame(card, bg=THEME["border"], height=1).pack(fill="x", pady=16)

        # Project Info & Viva section
        tk.Label(
            card,
            text="Project & Tech Stack Info",
            font=("Segoe UI", 13, "bold"),
            fg=THEME["text_dark"],
            bg=THEME["bg_card"]
        ).pack(anchor="w", pady=(0, 8))

        info_text = (
            "• GUI Framework: Python Tkinter & ttk (No external pip dependencies required)\n"
            "• Database: SQLite 3 relational database (library.db)\n"
            "• Schema: Books, Members, Issued Books, Settings\n"
            "• Automatic Fine Calculation: (Return Date - Due Date) * Daily Fine Rate\n"
            "• Features: Book Issuing, Returning, Live Search, Dynamic Stock Tracking, Export to CSV"
        )
        tk.Label(
            card,
            text=info_text,
            font=("Segoe UI", 9),
            justify="left",
            fg="#475569",
            bg=THEME["bg_card"]
        ).pack(anchor="w")

    def save_settings(self):
        f_rate = self.ent_fine_rate.get().strip()
        l_days = self.ent_loan_days.get().strip()

        try:
            float(f_rate)
            int(l_days)
        except ValueError:
            messagebox.showerror("Invalid Input", "Please enter valid numeric values.")
            return

        database.update_setting("fine_per_day", f_rate)
        database.update_setting("default_loan_days", l_days)
        messagebox.showinfo("Saved", "Settings updated successfully!")


# ==================== APPLICATION ENTRYPOINT ====================
if __name__ == "__main__":
    app = LibraryApp()
    app.mainloop()
