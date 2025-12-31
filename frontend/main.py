"""
Library Management System - Main Application
A comprehensive Tkinter-based GUI for managing library operations
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime, timedelta
import mysql.connector
from mysql.connector import Error
import sys
from pathlib import Path

# Import database configuration
try:
    from database_config import DB_CONFIG
except ImportError:
    messagebox.showerror("Configuration Error", 
                        "Could not find database_config.py. Please ensure it exists in the same directory.")
    sys.exit(1)


class LibraryManagementSystem:
    """Main Library Management System Application"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Library Management System")
        self.root.geometry("1200x700")
        self.root.configure(bg="#f0f0f0")
        
        # Database connection
        self.connection = None
        self.connect_to_database()
        
        # Create main UI
        self.create_menu_bar()
        self.create_main_interface()
        
        # Load initial data
        self.refresh_book_list()
        
    def connect_to_database(self):
        """Establish connection to MySQL database"""
        try:
            self.connection = mysql.connector.connect(
                host=DB_CONFIG.get('host', 'localhost'),
                user=DB_CONFIG['user'],
                password=DB_CONFIG['password'],
                database=DB_CONFIG['database'],
                port=DB_CONFIG.get('port', 3306)
            )
            if self.connection.is_connected():
                print("Successfully connected to MySQL database")
        except Error as e:
            messagebox.showerror("Database Connection Error",
                               f"Failed to connect to database:\n{str(e)}\n\n"
                               f"Please check your database configuration in database_config.py")
            sys.exit(1)
    
    def create_menu_bar(self):
        """Create application menu bar"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File Menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Refresh", command=self.refresh_book_list)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.on_closing)
        
        # Books Menu
        books_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Books", menu=books_menu)
        books_menu.add_command(label="Add New Book", command=self.add_book)
        books_menu.add_command(label="Update Book", command=self.update_book)
        books_menu.add_command(label="Delete Book", command=self.delete_book)
        
        # Operations Menu
        operations_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Operations", menu=operations_menu)
        operations_menu.add_command(label="Borrow Book", command=self.borrow_book)
        operations_menu.add_command(label="Return Book", command=self.return_book)
        
        # Help Menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self.show_about)
    
    def create_main_interface(self):
        """Create the main user interface"""
        # Title
        title_frame = tk.Frame(self.root, bg="#2c3e50", height=80)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)
        
        title_label = tk.Label(title_frame, text="📚 Library Management System",
                              font=("Arial", 24, "bold"), bg="#2c3e50", fg="white")
        title_label.pack(pady=20)
        
        # Main content area
        content_frame = tk.Frame(self.root, bg="#f0f0f0")
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Search and Filter Frame
        search_frame = tk.LabelFrame(content_frame, text="Search & Filter", 
                                    font=("Arial", 12, "bold"), bg="#f0f0f0", padx=10, pady=10)
        search_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(search_frame, text="Search:", font=("Arial", 10), bg="#f0f0f0").grid(row=0, column=0, padx=5)
        self.search_var = tk.StringVar()
        self.search_entry = tk.Entry(search_frame, textvariable=self.search_var, 
                                     font=("Arial", 10), width=30)
        self.search_entry.grid(row=0, column=1, padx=5)
        self.search_entry.bind('<KeyRelease>', lambda e: self.search_books())
        
        tk.Label(search_frame, text="Filter by Status:", font=("Arial", 10), bg="#f0f0f0").grid(row=0, column=2, padx=20)
        self.filter_var = tk.StringVar(value="All")
        filter_combo = ttk.Combobox(search_frame, textvariable=self.filter_var,
                                   values=["All", "Available", "Borrowed"], 
                                   state="readonly", width=15)
        filter_combo.grid(row=0, column=3, padx=5)
        filter_combo.bind('<<ComboboxSelected>>', lambda e: self.refresh_book_list())
        
        tk.Button(search_frame, text="🔄 Refresh", command=self.refresh_book_list,
                 bg="#3498db", fg="white", font=("Arial", 10), padx=15).grid(row=0, column=4, padx=20)
        
        # Action Buttons Frame
        button_frame = tk.Frame(content_frame, bg="#f0f0f0")
        button_frame.pack(fill=tk.X, pady=(0, 10))
        
        buttons = [
            ("➕ Add Book", self.add_book, "#27ae60"),
            ("✏️ Update Book", self.update_book, "#f39c12"),
            ("🗑️ Delete Book", self.delete_book, "#e74c3c"),
            ("📖 Borrow Book", self.borrow_book, "#3498db"),
            ("↩️ Return Book", self.return_book, "#9b59b6")
        ]
        
        for i, (text, command, color) in enumerate(buttons):
            tk.Button(button_frame, text=text, command=command, bg=color,
                     fg="white", font=("Arial", 11, "bold"), 
                     width=15, height=2).pack(side=tk.LEFT, padx=5)
        
        # Books Table Frame
        table_frame = tk.Frame(content_frame, bg="#f0f0f0")
        table_frame.pack(fill=tk.BOTH, expand=True)
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL)
        h_scrollbar = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL)
        
        # Treeview for displaying books
        columns = ("ID", "Title", "Author", "ISBN", "Status", "Borrower", "Borrow Date", "Return Date")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings",
                                yscrollcommand=v_scrollbar.set,
                                xscrollcommand=h_scrollbar.set)
        
        v_scrollbar.config(command=self.tree.yview)
        h_scrollbar.config(command=self.tree.xview)
        
        # Configure columns
        column_widths = {"ID": 80, "Title": 250, "Author": 180, "ISBN": 120, 
                        "Status": 100, "Borrower": 150, "Borrow Date": 100, "Return Date": 100}
        
        for col in columns:
            self.tree.heading(col, text=col, command=lambda c=col: self.sort_treeview(c))
            self.tree.column(col, width=column_widths.get(col, 100), anchor=tk.W)
        
        # Pack scrollbars and treeview
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        self.tree.pack(fill=tk.BOTH, expand=True)
        
        # Status bar
        self.status_var = tk.StringVar(value="Ready")
        status_bar = tk.Label(self.root, textvariable=self.status_var, 
                             relief=tk.SUNKEN, anchor=tk.W, bg="#ecf0f1")
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Configure treeview colors
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", background="#ffffff", foreground="black",
                       rowheight=25, fieldbackground="#ffffff")
        style.map('Treeview', background=[('selected', '#3498db')])
    
    def refresh_book_list(self):
        """Refresh the book list from database"""
        try:
            # Clear existing items
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            cursor = self.connection.cursor()
            
            # Build query based on filter
            filter_status = self.filter_var.get()
            if filter_status == "All":
                query = "SELECT * FROM books ORDER BY id"
                cursor.execute(query)
            else:
                query = "SELECT * FROM books WHERE status = %s ORDER BY id"
                cursor.execute(query, (filter_status,))
            
            books = cursor.fetchall()
            
            # Populate treeview
            for book in books:
                # Format dates
                borrow_date = book[6].strftime("%Y-%m-%d") if book[6] else ""
                return_date = book[7].strftime("%Y-%m-%d") if book[7] else ""
                
                self.tree.insert("", tk.END, values=(
                    book[0], book[1], book[2] or "", book[3] or "",
                    book[4], book[5] or "", borrow_date, return_date
                ))
            
            cursor.close()
            self.status_var.set(f"Loaded {len(books)} book(s)")
            
        except Error as e:
            messagebox.showerror("Database Error", f"Failed to fetch books:\n{str(e)}")
    
    def search_books(self):
        """Search books by title, author, or ID"""
        search_term = self.search_var.get().lower()
        
        if not search_term:
            self.refresh_book_list()
            return
        
        try:
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            cursor = self.connection.cursor()
            
            # Search query
            query = """
                SELECT * FROM books 
                WHERE LOWER(id) LIKE %s 
                   OR LOWER(title) LIKE %s 
                   OR LOWER(author) LIKE %s
                ORDER BY id
            """
            search_pattern = f"%{search_term}%"
            cursor.execute(query, (search_pattern, search_pattern, search_pattern))
            
            books = cursor.fetchall()
            
            for book in books:
                borrow_date = book[6].strftime("%Y-%m-%d") if book[6] else ""
                return_date = book[7].strftime("%Y-%m-%d") if book[7] else ""
                
                self.tree.insert("", tk.END, values=(
                    book[0], book[1], book[2] or "", book[3] or "",
                    book[4], book[5] or "", borrow_date, return_date
                ))
            
            cursor.close()
            self.status_var.set(f"Found {len(books)} matching book(s)")
            
        except Error as e:
            messagebox.showerror("Search Error", f"Failed to search books:\n{str(e)}")
    
    def add_book(self):
        """Add a new book to the library"""
        AddBookDialog(self.root, self)
    
    def update_book(self):
        """Update selected book information"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a book to update")
            return
        
        book_id = self.tree.item(selected[0])['values'][0]
        UpdateBookDialog(self.root, self, book_id)
    
    def delete_book(self):
        """Delete selected book"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a book to delete")
            return
        
        book_data = self.tree.item(selected[0])['values']
        book_id = book_data[0]
        book_title = book_data[1]
        
        if messagebox.askyesno("Confirm Delete", 
                              f"Are you sure you want to delete:\n\n'{book_title}' (ID: {book_id})?"):
            try:
                cursor = self.connection.cursor()
                cursor.execute("DELETE FROM books WHERE id = %s", (book_id,))
                self.connection.commit()
                cursor.close()
                
                self.refresh_book_list()
                messagebox.showinfo("Success", f"Book '{book_title}' deleted successfully")
                
            except Error as e:
                messagebox.showerror("Delete Error", f"Failed to delete book:\n{str(e)}")
    
    def borrow_book(self):
        """Borrow selected book"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a book to borrow")
            return
        
        book_data = self.tree.item(selected[0])['values']
        book_id = book_data[0]
        book_status = book_data[4]
        
        if book_status != "Available":
            messagebox.showwarning("Book Not Available", 
                                 f"This book is currently {book_status}")
            return
        
        BorrowBookDialog(self.root, self, book_id, book_data[1])
    
    def return_book(self):
        """Return selected book"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a book to return")
            return
        
        book_data = self.tree.item(selected[0])['values']
        book_id = book_data[0]
        book_status = book_data[4]
        
        if book_status != "Borrowed":
            messagebox.showwarning("Book Not Borrowed", 
                                 "This book is not currently borrowed")
            return
        
        if messagebox.askyesno("Confirm Return", 
                              f"Return book:\n\n'{book_data[1]}'?"):
            try:
                cursor = self.connection.cursor()
                query = """
                    UPDATE books 
                    SET status = 'Available', 
                        borrower_name = NULL, 
                        borrow_date = NULL, 
                        return_date = NULL 
                    WHERE id = %s
                """
                cursor.execute(query, (book_id,))
                self.connection.commit()
                cursor.close()
                
                self.refresh_book_list()
                messagebox.showinfo("Success", "Book returned successfully")
                
            except Error as e:
                messagebox.showerror("Return Error", f"Failed to return book:\n{str(e)}")
    
    def sort_treeview(self, column):
        """Sort treeview by column"""
        items = [(self.tree.set(item, column), item) for item in self.tree.get_children('')]
        items.sort()
        
        for index, (val, item) in enumerate(items):
            self.tree.move(item, '', index)
    
    def show_about(self):
        """Show about dialog"""
        about_text = """
Library Management System
Version 2.0

A comprehensive library management application
built with Python and Tkinter.

Features:
• Book Management
• Borrowing System
• Search & Filter
• Real-time Status Updates

© 2025 - Abinesh B
        """
        messagebox.showinfo("About", about_text)
    
    def on_closing(self):
        """Handle application closing"""
        if messagebox.askokcancel("Quit", "Do you want to quit?"):
            if self.connection and self.connection.is_connected():
                self.connection.close()
            self.root.destroy()


class AddBookDialog:
    """Dialog for adding a new book"""
    
    def __init__(self, parent, app):
        self.app = app
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Add New Book")
        self.dialog.geometry("500x400")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.create_widgets()
        self.dialog.focus_set()
    
    def create_widgets(self):
        """Create dialog widgets"""
        # Title
        title_label = tk.Label(self.dialog, text="Add New Book", 
                              font=("Arial", 16, "bold"), bg="#3498db", fg="white")
        title_label.pack(fill=tk.X, pady=(0, 20))
        
        # Form frame
        form_frame = tk.Frame(self.dialog, padx=20, pady=10)
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        # Fields
        fields = [
            ("Book ID:", "id"),
            ("Title:", "title"),
            ("Author:", "author"),
            ("ISBN:", "isbn")
        ]
        
        self.entries = {}
        
        for i, (label_text, field_name) in enumerate(fields):
            tk.Label(form_frame, text=label_text, font=("Arial", 11)).grid(
                row=i, column=0, sticky=tk.W, pady=10, padx=(0, 10))
            
            entry = tk.Entry(form_frame, font=("Arial", 11), width=30)
            entry.grid(row=i, column=1, pady=10)
            self.entries[field_name] = entry
        
        # Buttons
        button_frame = tk.Frame(self.dialog)
        button_frame.pack(pady=20)
        
        tk.Button(button_frame, text="Add Book", command=self.add_book,
                 bg="#27ae60", fg="white", font=("Arial", 11, "bold"),
                 width=12).pack(side=tk.LEFT, padx=10)
        
        tk.Button(button_frame, text="Cancel", command=self.dialog.destroy,
                 bg="#e74c3c", fg="white", font=("Arial", 11, "bold"),
                 width=12).pack(side=tk.LEFT, padx=10)
    
    def add_book(self):
        """Add the book to database"""
        book_id = self.entries['id'].get().strip()
        title = self.entries['title'].get().strip()
        author = self.entries['author'].get().strip()
        isbn = self.entries['isbn'].get().strip()
        
        if not book_id or not title:
            messagebox.showwarning("Validation Error", 
                                 "Book ID and Title are required!")
            return
        
        try:
            cursor = self.app.connection.cursor()
            query = """
                INSERT INTO books (id, title, author, isbn, status) 
                VALUES (%s, %s, %s, %s, 'Available')
            """
            cursor.execute(query, (book_id, title, author or None, isbn or None))
            self.app.connection.commit()
            cursor.close()
            
            self.app.refresh_book_list()
            messagebox.showinfo("Success", f"Book '{title}' added successfully!")
            self.dialog.destroy()
            
        except mysql.connector.IntegrityError:
            messagebox.showerror("Error", f"Book ID '{book_id}' already exists!")
        except Error as e:
            messagebox.showerror("Database Error", f"Failed to add book:\n{str(e)}")


class UpdateBookDialog:
    """Dialog for updating a book"""
    
    def __init__(self, parent, app, book_id):
        self.app = app
        self.book_id = book_id
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Update Book")
        self.dialog.geometry("500x400")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.load_book_data()
        self.create_widgets()
        self.dialog.focus_set()
    
    def load_book_data(self):
        """Load existing book data"""
        try:
            cursor = self.app.connection.cursor()
            cursor.execute("SELECT * FROM books WHERE id = %s", (self.book_id,))
            self.book_data = cursor.fetchone()
            cursor.close()
        except Error as e:
            messagebox.showerror("Database Error", f"Failed to load book data:\n{str(e)}")
            self.dialog.destroy()
    
    def create_widgets(self):
        """Create dialog widgets"""
        title_label = tk.Label(self.dialog, text="Update Book Information", 
                              font=("Arial", 16, "bold"), bg="#f39c12", fg="white")
        title_label.pack(fill=tk.X, pady=(0, 20))
        
        form_frame = tk.Frame(self.dialog, padx=20, pady=10)
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        fields = [
            ("Book ID:", "id", self.book_data[0], True),
            ("Title:", "title", self.book_data[1], False),
            ("Author:", "author", self.book_data[2], False),
            ("ISBN:", "isbn", self.book_data[3], False)
        ]
        
        self.entries = {}
        
        for i, (label_text, field_name, value, disabled) in enumerate(fields):
            tk.Label(form_frame, text=label_text, font=("Arial", 11)).grid(
                row=i, column=0, sticky=tk.W, pady=10, padx=(0, 10))
            
            entry = tk.Entry(form_frame, font=("Arial", 11), width=30)
            entry.grid(row=i, column=1, pady=10)
            entry.insert(0, value or "")
            if disabled:
                entry.config(state='disabled', bg='#e0e0e0')
            self.entries[field_name] = entry
        
        button_frame = tk.Frame(self.dialog)
        button_frame.pack(pady=20)
        
        tk.Button(button_frame, text="Update", command=self.update_book,
                 bg="#f39c12", fg="white", font=("Arial", 11, "bold"),
                 width=12).pack(side=tk.LEFT, padx=10)
        
        tk.Button(button_frame, text="Cancel", command=self.dialog.destroy,
                 bg="#e74c3c", fg="white", font=("Arial", 11, "bold"),
                 width=12).pack(side=tk.LEFT, padx=10)
    
    def update_book(self):
        """Update the book in database"""
        title = self.entries['title'].get().strip()
        author = self.entries['author'].get().strip()
        isbn = self.entries['isbn'].get().strip()
        
        if not title:
            messagebox.showwarning("Validation Error", "Title is required!")
            return
        
        try:
            cursor = self.app.connection.cursor()
            query = """
                UPDATE books 
                SET title = %s, author = %s, isbn = %s 
                WHERE id = %s
            """
            cursor.execute(query, (title, author or None, isbn or None, self.book_id))
            self.app.connection.commit()
            cursor.close()
            
            self.app.refresh_book_list()
            messagebox.showinfo("Success", "Book updated successfully!")
            self.dialog.destroy()
            
        except Error as e:
            messagebox.showerror("Database Error", f"Failed to update book:\n{str(e)}")


class BorrowBookDialog:
    """Dialog for borrowing a book"""
    
    def __init__(self, parent, app, book_id, book_title):
        self.app = app
        self.book_id = book_id
        self.book_title = book_title
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Borrow Book")
        self.dialog.geometry("450x300")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.create_widgets()
        self.dialog.focus_set()
    
    def create_widgets(self):
        """Create dialog widgets"""
        title_label = tk.Label(self.dialog, text="Borrow Book", 
                              font=("Arial", 16, "bold"), bg="#3498db", fg="white")
        title_label.pack(fill=tk.X, pady=(0, 20))
        
        form_frame = tk.Frame(self.dialog, padx=20, pady=10)
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(form_frame, text=f"Book: {self.book_title}", 
                font=("Arial", 11, "bold")).pack(pady=10)
        
        tk.Label(form_frame, text="Borrower Name:", font=("Arial", 11)).pack(pady=(20, 5))
        self.borrower_entry = tk.Entry(form_frame, font=("Arial", 11), width=30)
        self.borrower_entry.pack(pady=5)
        
        tk.Label(form_frame, text="Return Date (Days from today):", 
                font=("Arial", 11)).pack(pady=(20, 5))
        self.days_entry = tk.Entry(form_frame, font=("Arial", 11), width=15)
        self.days_entry.insert(0, "14")
        self.days_entry.pack(pady=5)
        
        button_frame = tk.Frame(self.dialog)
        button_frame.pack(pady=20)
        
        tk.Button(button_frame, text="Borrow", command=self.borrow_book,
                 bg="#3498db", fg="white", font=("Arial", 11, "bold"),
                 width=12).pack(side=tk.LEFT, padx=10)
        
        tk.Button(button_frame, text="Cancel", command=self.dialog.destroy,
                 bg="#e74c3c", fg="white", font=("Arial", 11, "bold"),
                 width=12).pack(side=tk.LEFT, padx=10)
    
    def borrow_book(self):
        """Borrow the book"""
        borrower_name = self.borrower_entry.get().strip()
        days_str = self.days_entry.get().strip()
        
        if not borrower_name:
            messagebox.showwarning("Validation Error", "Borrower name is required!")
            return
        
        try:
            days = int(days_str)
            if days <= 0:
                raise ValueError()
        except ValueError:
            messagebox.showwarning("Validation Error", "Please enter a valid number of days!")
            return
        
        try:
            cursor = self.app.connection.cursor()
            borrow_date = datetime.now().date()
            return_date = borrow_date + timedelta(days=days)
            
            query = """
                UPDATE books 
                SET status = 'Borrowed', 
                    borrower_name = %s, 
                    borrow_date = %s, 
                    return_date = %s 
                WHERE id = %s
            """
            cursor.execute(query, (borrower_name, borrow_date, return_date, self.book_id))
            self.app.connection.commit()
            cursor.close()
            
            self.app.refresh_book_list()
            messagebox.showinfo("Success", 
                              f"Book borrowed successfully!\n\n"
                              f"Borrower: {borrower_name}\n"
                              f"Return by: {return_date.strftime('%Y-%m-%d')}")
            self.dialog.destroy()
            
        except Error as e:
            messagebox.showerror("Database Error", f"Failed to borrow book:\n{str(e)}")


def main():
    """Main application entry point"""
    root = tk.Tk()
    app = LibraryManagementSystem(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()


if __name__ == "__main__":
    main()
