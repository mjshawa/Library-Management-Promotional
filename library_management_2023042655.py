import json
import os
from datetime import datetime

# --- Configuration ---
DATA_FILE = 'library_data.json' # File to store book records permanently

# =============================================================================
# 1. OOP: Book Class (Model)
# =============================================================================
class Book:
    """Represents a single book in the library."""
    def __init__(self, book_id, title, author, year_published, availability="Available", borrower_name="", date_borrowed=""):
        self.book_id = book_id
        self.title = title
        self.author = author
        self.year_published = year_published
        self.availability = availability  # "Available" or "Borrowed"
        self.borrower_name = borrower_name
        self.date_borrowed = date_borrowed

    def to_dict(self):
        """Converts the Book object to a dictionary for JSON serialization."""
        return {
            'book_id': self.book_id,
            'title': self.title,
            'author': self.author,
            'year_published': self.year_published,
            'availability': self.availability,
            'borrower_name': self.borrower_name,
            'date_borrowed': self.date_borrowed
        }

    @staticmethod
    def from_dict(data):
        """Creates a Book object from a dictionary loaded from JSON."""
        return Book(**data)

    def display_details(self):
        """Returns a formatted string of the book's details."""
        borrow_info = f", Borrower: {self.borrower_name} (Date: {self.date_borrowed})" if self.availability == "Borrowed" else ""
        return (f"ID: {self.book_id} | Title: {self.title:<30} | Author: {self.author:<20} | "
                f"Year: {self.year_published} | Status: {self.availability:<10}{borrow_info}")

# =============================================================================
# 2. OOP: Library Class (Controller/Manager)
# =============================================================================
class Library:
    """Manages the collection of books and file operations."""
    def __init__(self, data_file=DATA_FILE):
        self.data_file = data_file
        self.books = []
        self._load_books()

    # --- File Handling (Load & Save) ---
    def _load_books(self):
        """Loads book records from the JSON file."""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    data = json.load(f)
                    self.books = [Book.from_dict(item) for item in data]
                print(f"[{datetime.now().strftime('%H:%M:%S')}] Successfully loaded {len(self.books)} book records.")
            except json.JSONDecodeError:
                print("Error: Library data file is corrupted. Starting with an empty collection.")
                self.books = []
            except Exception as e:
                print(f"An unexpected error occurred while loading data: {e}")
                self.books = []
        else:
            print("No existing library data file found. Starting with an empty collection.")

    def _save_books(self):
        """Saves the current book records to the JSON file."""
        try:
            with open(self.data_file, 'w') as f:
                json.dump([book.to_dict() for book in self.books], f, indent=4)
            print(f"[{datetime.now().strftime('%H:%M:%S')}] Successfully saved {len(self.books)} book records.")
            return True
        except Exception as e:
            print(f"Error: Could not save data to file. {e}")
            return False

    # --- Core Functionality 1: Add Book Record ---
    def add_book(self, book_id, title, author, year_published):
        """Adds a new book record to the system."""
        # Check for duplicate ID
        if any(book.book_id == book_id for book in self.books):
            print(f"\n❌ Error: Book with ID {book_id} already exists.")
            return

        new_book = Book(book_id, title, author, year_published)
        self.books.append(new_book)
        self._save_books()
        print(f"\n✅ Book added successfully: {title} by {author}.")

    # --- Core Functionality 2: View All Books ---
    def view_all_books(self):
        """Displays all saved books in a formatted table."""
        if not self.books:
            print("\n⚠️ The library collection is currently empty.")
            return

        print("\n" + "="*110)
        print(f"| {'ID':<5} | {'Title':<30} | {'Author':<20} | {'Year':<6} | {'Status':<10} | {'Borrower/Date':<25} |")
        print("="*110)
        
        for book in self.books:
            borrow_display = f"{book.borrower_name} ({book.date_borrowed})" if book.availability == "Borrowed" else ""
            print(f"| {book.book_id:<5} | {book.title[:30]:<30} | {book.author[:20]:<20} | {book.year_published:<6} | {book.availability:<10} | {borrow_display:<25} |")
        
        print("="*110)
        print(f"Total books: {len(self.books)}")

    # --- Helper Function for Search/Update ---
    def _find_book(self, search_term):
        """Internal function to search for a book by ID or Title."""
        search_term = str(search_term).strip().lower()
        
        # Search by exact ID match first
        for book in self.books:
            if str(book.book_id) == search_term:
                return book
        
        # Search by partial Title match
        matches = [book for book in self.books if search_term in book.title.lower()]

        if not matches:
            return None
        elif len(matches) == 1:
            return matches[0]
        else:
            # Handle multiple title matches by returning the list
            return matches

    # --- Core Functionality 3: Search Book by ID or Title ---
    def search_book(self, search_term):
        """Allows the librarian to find a specific book by ID or title."""
        result = self._find_book(search_term)

        print("\n--- Search Results ---")
        if not result:
            print(f"❌ No book found matching '{search_term}'.")
        elif isinstance(result, list):
            print(f"⚠️ Multiple books found matching the title '{search_term}':")
            for book in result:
                print(" " + book.display_details())
        else:
            print(f"✅ Book Found:")
            print(" " + result.display_details())
        return result

    # --- Core Functionality 4: Borrow Book ---
    def borrow_book(self, search_term, borrower_name):
        """Changes a book's status to 'Borrowed' and records borrower details."""
        book = self._find_book(search_term)

        if not book or isinstance(book, list):
            print(f"\n❌ Could not uniquely identify book with ID/Title: '{search_term}'.")
            return
        
        if book.availability == "Available":
            book.availability = "Borrowed"
            book.borrower_name = borrower_name.strip()
            book.date_borrowed = datetime.now().strftime("%Y-%m-%d")
            self._save_books()
            print(f"\n✅ Book '{book.title}' successfully borrowed by {borrower_name} on {book.date_borrowed}.")
        else:
            print(f"\n⚠️ Book '{book.title}' is already **Borrowed** by {book.borrower_name}.")

    # --- Core Functionality 5: Return Book ---
    def return_book(self, search_term):
        """Updates a book's status back to 'Available' and clears borrower details."""
        book = self._find_book(search_term)

        if not book or isinstance(book, list):
            print(f"\n❌ Could not uniquely identify book with ID/Title: '{search_term}'.")
            return

        if book.availability == "Borrowed":
            book.availability = "Available"
            book.borrower_name = ""
            book.date_borrowed = ""
            self._save_books()
            print(f"\n✅ Book '{book.title}' successfully **Returned** and is now Available.")
        else:
            print(f"\n⚠️ Book '{book.title}' is already **Available**.")

    # --- Bonus Feature 6: Delete Book Record (Optional) ---
    def delete_book(self, search_term):
        """Deletes a book record by its ID or title (Bonus Feature)."""
        result = self._find_book(search_term)

        if not result or isinstance(result, list):
            print(f"\n❌ Could not uniquely identify book with ID/Title: '{search_term}'.")
            return

        confirm = input(f"❓ Are you sure you want to delete '{result.title}' (ID: {result.book_id})? (yes/no): ").lower()
        if confirm == 'yes':
            self.books.remove(result)
            self._save_books()
            print(f"\n🗑️ Book '{result.title}' successfully **Deleted**.")
        else:
            print("\nOperation cancelled.")

# =============================================================================
# 3. Frontend/UI Functions (Optional Bonus)
# =============================================================================

def get_valid_input(prompt, data_type, validation_func=None):
    """Handles common input validation and error handling."""
    while True:
        try:
            value = input(prompt).strip()
            if not value:
                print("❌ Input cannot be empty. Please try again.")
                continue

            if data_type == int:
                value = int(value)
            
            if validation_func and not validation_func(value):
                print("❌ Invalid input format. Please check and re-enter.")
                continue

            return value
        except ValueError:
            print(f"❌ Invalid input. Expected a number (integer) but got '{value}'. Please try again.")
        except Exception as e:
            print(f"An unexpected input error occurred: {e}")

def menu_add_book(library):
    """User interface for adding a new book."""
    print("\n--- Add New Book ---")
    book_id = get_valid_input("Enter Book ID (e.g., 101): ", int, lambda x: x > 0)
    title = get_valid_input("Enter Title: ", str)
    author = get_valid_input("Enter Author: ", str)
    year_published = get_valid_input("Enter Year Published (e.g., 2023): ", int, lambda x: 1000 <= x <= datetime.now().year)

    library.add_book(book_id, title, author, year_published)

def menu_borrow_book(library):
    """User interface for borrowing a book."""
    print("\n--- Borrow Book ---")
    search_term = get_valid_input("Enter Book ID or Title to borrow: ", str)
    borrower_name = get_valid_input("Enter Borrower's Name: ", str)
    library.borrow_book(search_term, borrower_name)

def menu_return_book(library):
    """User interface for returning a book."""
    print("\n--- Return Book ---")
    search_term = get_valid_input("Enter Book ID or Title to return: ", str)
    library.return_book(search_term)

def menu_search_book(library):
    """User interface for searching a book."""
    print("\n--- Search Book ---")
    search_term = get_valid_input("Enter Book ID or Title to search: ", str)
    library.search_book(search_term)

def menu_delete_book(library):
    """User interface for deleting a book."""
    print("\n--- Delete Book (Bonus) ---")
    search_term = get_valid_input("Enter Book ID or Title to delete: ", str)
    library.delete_book(search_term)

# =============================================================================
# 4. Main Program Loop
# =============================================================================

def main():
    """The main function to run the Library Management System."""
    library = Library()

    while True:
        print("\n" + "="*40)
        print("==== ROCKVIEW LIBRARY MANAGEMENT SYSTEM ====")
        print("="*40)
        print("1. Add Book")
        print("2. View All Books")
        print("3. Search Book")
        print("4. Borrow Book")
        print("5. Return Book")
        print("6. Delete Book")
        print("7. Exit")
        print("-"*40)

        choice = get_valid_input("Enter your choice (1-7): ", int)

        if choice == 1:
            menu_add_book(library)
        elif choice == 2:
            library.view_all_books()
        elif choice == 3:
            menu_search_book(library)
        elif choice == 4:
            menu_borrow_book(library)
        elif choice == 5:
            menu_return_book(library)
        elif choice == 6:
            menu_delete_book(library)
        elif choice == 7:
            print("\nGoodbye! Thank you for using the Rockview Library Management System.")
            break
        else:
            print("\n❌ Invalid choice. Please enter a number between 1 and 7.")

if __name__ == "__main__":
    main()
