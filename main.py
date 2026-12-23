# main.py - run this file to start the Library Management System
#   python main.py

from library import Library, LibraryError


def get_number(message):
    try:
        return int(input(message))
    except ValueError:
        raise LibraryError("Please enter a valid number.")


def show_books(books):
    if len(books) == 0:
        print("No books found.")
    for b in books:
        print(b)


def show_menu():
    print("\n===== LIBRARY MANAGEMENT SYSTEM =====")
    print("1. Register Book")
    print("2. Register Member")
    print("3. Search Book")
    print("4. Issue Book")
    print("5. Return Book")
    print("6. Show All Books (Availability)")
    print("7. Show Books by Category")
    print("8. Show Members")
    print("9. Borrowing Summary")
    print("0. Exit")


def main():
    try:
        lib = Library()
    except LibraryError as error:
        print("Cannot start:", error)
        print("Fix that record in the data folder and run again. No file was changed.")
        return
    while True:
        show_menu()
        choice = input("Enter your choice: ").strip()
        try:
            if choice == "1":
                title = input("Title: ").strip().replace("|", "/")
                author = input("Author: ").strip().replace("|", "/")
                category = input("Category: ").strip().replace("|", "/") or "General"
                copies = get_number("Number of copies: ")
                print("Book added with ID", lib.add_book(title, author, category, copies))

            elif choice == "2":
                name = input("Member name: ").strip().replace("|", "/")
                phone = input("Phone (10 digits): ").strip()
                print("Member added with ID", lib.add_member(name, phone))

            elif choice == "3":
                show_books(lib.search_books(input("Search by title/author/category: ").strip()))

            elif choice == "4":
                book_id = input("Book ID: ").strip().upper()
                member_id = input("Member ID: ").strip().upper()
                record = lib.issue_book(book_id, member_id)
                print("Book issued. Due date:", record["due_date"])

            elif choice == "5":
                book_id = input("Book ID: ").strip().upper()
                member_id = input("Member ID: ").strip().upper()
                record = lib.return_book(book_id, member_id)
                if record["fine"] > 0:
                    print("Book returned late. Fine: Rs.", record["fine"])
                else:
                    print("Book returned on time. No fine.")

            elif choice == "6":
                show_books(list(lib.books.values()))

            elif choice == "7":
                groups = lib.books_by_category()
                for category in groups:
                    print("\n[" + category + "]")
                    show_books(groups[category])

            elif choice == "8":
                for m in lib.members.values():
                    print(m)
                if len(lib.members) == 0:
                    print("No members yet.")

            elif choice == "9":
                member, records = lib.borrowing_summary(input("Member ID: ").strip().upper())
                print("\nBorrowing summary of", member.name)
                total_fine = 0
                for r in records:
                    title = lib.books[r["book_id"]].title
                    if r["return_date"] == "-":
                        status = "Not returned"
                        fine = lib.calculate_fine(r["due_date"])
                    else:
                        status = "Returned on " + r["return_date"]
                        fine = r["fine"]
                    total_fine += fine
                    print(title, "| Issued:", r["issue_date"], "| Due:", r["due_date"],
                          "|", status, "| Fine: Rs.", fine)
                if len(records) == 0:
                    print("No borrowing history.")
                print("Total books borrowed:", len(records), "| Total fine: Rs.", total_fine)

            elif choice == "0":
                print("Thank you! Goodbye.")
                break
            else:
                print("Invalid choice. Try again.")

        except LibraryError as error:
            print("Error:", error)


if __name__ == "__main__":
    main()
