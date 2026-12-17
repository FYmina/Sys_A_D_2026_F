from datetime import date, timedelta
from db import get_connection


# CREATE: Add a new book
def add_book(title: str, author: str, isbn: str, total_copies: int):
    if not title or not author:
        return False, "Title and Author are required"
    conn = get_connection()
    if not conn:
        return False, "Database connection failed"
    try:
        cursor = conn.cursor()
        sql = """
            INSERT INTO books (title, author, isbn, total_copies, available_copies)
            VALUES (%s, %s, %s, %s, %s)
        """
        cursor.execute(sql, (title, author, isbn or None, total_copies, total_copies))
        conn.commit()
        return True, f"Book added successfully (ID: {cursor.lastrowid})"
    except Exception as e:
        conn.rollback()
        return False, f"Error adding book: {e}"
    finally:
        conn.close()


# READ: Retrieve / search books
def get_books(keyword: str = ""):
    conn = get_connection()
    if not conn:
        return []
    try:
        cursor = conn.cursor(dictionary=True)
        if keyword.strip():
            like = f"%{keyword.strip()}%"
            cursor.execute(
                """
                SELECT * FROM books
                WHERE title LIKE %s OR author LIKE %s OR isbn LIKE %s
                ORDER BY book_id DESC
                """,
                (like, like, like),
            )
        else:
            cursor.execute("SELECT * FROM books ORDER BY book_id DESC")
        return cursor.fetchall()
    finally:
        conn.close()


# UPDATE: Update book details
def update_book(book_id: int, title: str, author: str, total_copies: int):
    conn = get_connection()
    if not conn:
        return False, "Database connection failed"
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT total_copies, available_copies FROM books WHERE book_id = %s", (book_id,))
        row = cursor.fetchone()
        if not row:
            return False, "Book not found"

        diff = total_copies - row["total_copies"]
        new_available = row["available_copies"] + diff
        if new_available < 0:
            return False, "Total copies cannot be less than currently borrowed copies"

        cursor.execute(
            """
            UPDATE books
            SET title = %s, author = %s, total_copies = %s, available_copies = %s
            WHERE book_id = %s
            """,
            (title, author, total_copies, new_available, book_id),
        )
        conn.commit()
        return True, "Book details updated successfully"
    except Exception as e:
        conn.rollback()
        return False, f"Error updating book: {e}"
    finally:
        conn.close()


# DELETE: Remove a book
def delete_book(book_id: int):
    conn = get_connection()
    if not conn:
        return False, "Database connection failed"
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM books WHERE book_id = %s", (book_id,))
        conn.commit()
        if cursor.rowcount == 0:
            return False, "Book not found"
        return True, "Book deleted successfully"
    except Exception as e:
        conn.rollback()
        return False, f"Error deleting book: {e}"
    finally:
        conn.close()


# MAIN FUNCTION 1: Borrow a book
def borrow_book(book_id: int, member_id: int, days: int = 14):
    conn = get_connection()
    if not conn:
        return False, "Database connection failed"
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT available_copies FROM books WHERE book_id = %s", (book_id,))
        book = cursor.fetchone()
        if not book or book["available_copies"] <= 0:
            return False, "No available copies for this book"

        cursor.execute("SELECT member_id FROM members WHERE member_id = %s", (member_id,))
        if not cursor.fetchone():
            return False, "Member not found"

        due = date.today() + timedelta(days=days)
        cursor.execute(
            """
            INSERT INTO loans (book_id, member_id, loan_date, due_date, status)
            VALUES (%s, %s, CURDATE(), %s, 'borrowed')
            """,
            (book_id, member_id, due),
        )
        cursor.execute(
            "UPDATE books SET available_copies = available_copies - 1 WHERE book_id = %s",
            (book_id,),
        )
        conn.commit()
        return True, f"Book borrowed until {due}"
    except Exception as e:
        conn.rollback()
        return False, f"Error borrowing book: {e}"
    finally:
        conn.close()


# MAIN FUNCTION 2: Return a book
def return_book(loan_id: int):
    conn = get_connection()
    if not conn:
        return False, "Database connection failed"
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT book_id, status FROM loans WHERE loan_id = %s",
            (loan_id,),
        )
        loan = cursor.fetchone()
        if not loan:
            return False, "Loan record not found"
        if loan["status"] == "returned":
            return False, "This book has already been returned"

        cursor.execute(
            """
            UPDATE loans
            SET status = 'returned', return_date = CURDATE()
            WHERE loan_id = %s
            """,
            (loan_id,),
        )
        cursor.execute(
            "UPDATE books SET available_copies = available_copies + 1 WHERE book_id = %s",
            (loan["book_id"],),
        )
        conn.commit()
        return True, "Book returned successfully"
    except Exception as e:
        conn.rollback()
        return False, f"Error returning book: {e}"
    finally:
        conn.close()


def get_active_loans():
    conn = get_connection()
    if not conn:
        return []
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT l.loan_id, b.title, m.full_name, l.loan_date, l.due_date, l.status
            FROM loans l
            JOIN books b ON l.book_id = b.book_id
            JOIN members m ON l.member_id = m.member_id
            ORDER BY l.loan_id DESC
            """
        )
        return cursor.fetchall()
    finally:
        conn.close()
# MEMBER REGISTRATION: Add a new library member
def register_member(full_name: str, email: str = "", phone: str = ""):
    if not full_name.strip():
        return False, "Full Name is required"
    conn = get_connection()
    if not conn:
        return False, "Database connection failed"
    try:
        cursor = conn.cursor()
        sql = """
            INSERT INTO members (full_name, email, phone)
            VALUES (%s, %s, %s)
        """
        cursor.execute(
            sql,
            (
                full_name.strip(),
                email.strip() or None,
                phone.strip() or None,
            ),
        )
        conn.commit()
        return True, f"Member registered successfully (Member ID: {cursor.lastrowid})"
    except Exception as e:
        conn.rollback()
        return False, f"Error registering member: {e}"
    finally:
        conn.close()


def get_members():
    conn = get_connection()
    if not conn:
        return []
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM members ORDER BY member_id DESC")
        return cursor.fetchall()
    finally:
        conn.close()