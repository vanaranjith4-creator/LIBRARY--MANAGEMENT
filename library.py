# library.py - Library class: all rules and file handling

import os
import re
from datetime import date, datetime, timedelta

from book import Book
from member import Member

LOAN_DAYS = 14
FINE_PER_DAY = 2
MAX_BOOKS = 3
DATE_FORMAT = "%Y-%m-%d"

# data/ is found next to this file, not in the folder you run Python from
BASE_FOLDER = os.path.dirname(os.path.abspath(__file__))
DATA_FOLDER = os.path.join(BASE_FOLDER, "data")

ISSUE_FIELDS = ("issue_id", "book_id", "member_id", "issue_date",
                "due_date", "return_date", "fine")


class LibraryError(Exception):
    """Our own exception for library rule problems."""


def clean_text(value, label):
    value = value.strip()
    if not value:
        raise LibraryError(label + " cannot be empty.")
    if "|" in value or len(value.splitlines()) != 1:
        raise LibraryError(label + " cannot contain '|' or line breaks.")
    return value


def check_phone(phone):
    if not re.fullmatch(r"[0-9]{10}", phone):
        raise LibraryError("Phone number must be 10 digits.")


def check_id(value, prefix):
    if not re.fullmatch(prefix + r"[0-9]{3,}", value):
        raise ValueError("invalid ID " + repr(value))


def next_id(prefix, existing):
    highest = max((int(i[1:]) for i in existing), default=0)
    return prefix + str(highest + 1).zfill(3)


def parse_date(text):
    return datetime.strptime(text, DATE_FORMAT).date()


class Library:
    def __init__(self, data_folder=DATA_FOLDER):
        self.data_folder = data_folder
        self.books_file = os.path.join(data_folder, "books.txt")
        self.members_file = os.path.join(data_folder, "members.txt")
        self.issues_file = os.path.join(data_folder, "issues.txt")
        self.books = {}
        self.members = {}
        self.issues = []
        self.load_data()

    # ---------- loading (never writes to disk) ----------

    def read_records(self, path, field_count, parse):
        """Call parse(fields) for every non-blank line; stop on a bad one."""
        if not os.path.exists(path):
            return
        name = os.path.basename(path)
        try:
            with open(path, "r", encoding="utf-8-sig") as f:
                lines = f.read().split("\n")
        except (OSError, UnicodeError) as error:
            raise LibraryError(f"Cannot read {name}: {error}")
        for number, line in enumerate(lines, 1):
            if not line.strip():
                continue
            try:
                fields = line.strip().split("|")
                if len(fields) != field_count:
                    raise ValueError(f"expected {field_count} fields")
                parse(fields)
            except (ValueError, LibraryError) as error:
                raise LibraryError(f"{name}, line {number}: {error}")

    def load_data(self):
        self.books, self.members, self.issues = {}, {}, []
        self.read_records(self.books_file, 6, self.load_book)
        self.read_records(self.members_file, 3, self.load_member)
        self.read_records(self.issues_file, 7, self.load_issue)

        # copies that are out must match the unreturned loans
        for book in self.books.values():
            out = sum(1 for i in self.issues
                      if i["book_id"] == book.book_id and i["return_date"] == "-")
            if book.total - book.available != out:
                raise LibraryError(
                    f"{book.book_id}: availability {book.available}/{book.total} "
                    f"does not match {out} unreturned loan(s) in issues.txt.")

    def load_book(self, p):
        book = Book(*p)
        check_id(book.book_id, "B")
        if book.book_id in self.books:
            raise ValueError("duplicate ID " + book.book_id)
        clean_text(book.title, "Title")
        clean_text(book.author, "Author")
        clean_text(book.category, "Category")
        if book.total < 1 or not 0 <= book.available <= book.total:
            raise ValueError("need total >= 1 and 0 <= available <= total")
        self.books[book.book_id] = book

    def load_member(self, p):
        member = Member(*p)
        check_id(member.member_id, "M")
        if member.member_id in self.members:
            raise ValueError("duplicate ID " + member.member_id)
        clean_text(member.name, "Name")
        check_phone(member.phone)
        self.members[member.member_id] = member

    def load_issue(self, p):
        record = dict(zip(ISSUE_FIELDS, p))
        check_id(record["issue_id"], "I")
        if any(i["issue_id"] == record["issue_id"] for i in self.issues):
            raise ValueError("duplicate ID " + record["issue_id"])
        if record["book_id"] not in self.books:
            raise ValueError("unknown book " + record["book_id"])
        if record["member_id"] not in self.members:
            raise ValueError("unknown member " + record["member_id"])
        issued = parse_date(record["issue_date"])
        if parse_date(record["due_date"]) != issued + timedelta(days=LOAN_DAYS):
            raise ValueError(f"due date must be {LOAN_DAYS} days after issue date")
        record["fine"] = int(record["fine"])
        if record["fine"] < 0:
            raise ValueError("fine cannot be negative")
        if record["return_date"] == "-":
            current = self.active_issues_of(record["member_id"])
            if len(current) >= MAX_BOOKS:
                raise ValueError(f"member holds more than {MAX_BOOKS} books")
            if any(i["book_id"] == record["book_id"] for i in current):
                raise ValueError("member holds the same book twice")
        elif parse_date(record["return_date"]) < issued:
            raise ValueError("return date is before issue date")
        self.issues.append(record)

    # ---------- saving ----------

    def save_data(self, *paths):
        """Replace the given files together; put the old ones back on failure."""
        contents = {
            self.books_file: [b.to_line() for b in self.books.values()],
            self.members_file: [m.to_line() for m in self.members.values()],
            self.issues_file: ["|".join(str(i[k]) for k in ISSUE_FIELDS)
                               for i in self.issues],
        }
        old, replaced = {}, []
        try:
            os.makedirs(self.data_folder, exist_ok=True)
            # 1. write every new file in full before touching the real ones
            for path in paths:
                old[path] = None
                if os.path.exists(path):
                    with open(path, "rb") as f:
                        old[path] = f.read()
                with open(path + ".tmp", "w", encoding="utf-8") as f:
                    f.write("".join(line + "\n" for line in contents[path]))
                    f.flush()
                    os.fsync(f.fileno())
            # 2. swap them in
            for path in paths:
                os.replace(path + ".tmp", path)
                replaced.append(path)
        except BaseException as error:
            for path in replaced:
                if old[path] is None:
                    os.remove(path)
                else:
                    with open(path, "wb") as f:
                        f.write(old[path])
            if isinstance(error, OSError):
                raise LibraryError(f"Could not save, nothing was changed: {error}")
            raise
        finally:
            for path in paths:
                if os.path.exists(path + ".tmp"):
                    os.remove(path + ".tmp")

    # ---------- menu operations ----------

    def add_book(self, title, author, category, copies):
        title = clean_text(title, "Title")
        author = clean_text(author, "Author")
        category = clean_text(category.strip() or "General", "Category").title()
        if copies < 1:
            raise LibraryError("Copies must be at least 1.")
        book_id = next_id("B", self.books)
        self.books[book_id] = Book(book_id, title, author, category, copies, copies)
        try:
            self.save_data(self.books_file)
        except BaseException:
            del self.books[book_id]
            raise
        return book_id

    def add_member(self, name, phone):
        name = clean_text(name, "Name")
        phone = phone.strip()
        check_phone(phone)
        member_id = next_id("M", self.members)
        self.members[member_id] = Member(member_id, name, phone)
        try:
            self.save_data(self.members_file)
        except BaseException:
            del self.members[member_id]
            raise
        return member_id

    def search_books(self, keyword):
        keyword = keyword.strip().lower()
        return [b for b in self.books.values()
                if keyword in b.title.lower()
                or keyword in b.author.lower()
                or keyword in b.category.lower()]

    def books_by_category(self):
        groups = {}
        for book in self.books.values():
            groups.setdefault(book.category, []).append(book)
        return groups

    def active_issues_of(self, member_id):
        return [i for i in self.issues
                if i["member_id"] == member_id and i["return_date"] == "-"]

    def issue_book(self, book_id, member_id):
        if book_id not in self.books:
            raise LibraryError("Book ID not found.")
        if member_id not in self.members:
            raise LibraryError("Member ID not found.")
        book = self.books[book_id]
        if book.available < 1:
            raise LibraryError("No copies available right now.")
        current = self.active_issues_of(member_id)
        if len(current) >= MAX_BOOKS:
            raise LibraryError(f"Member already has {MAX_BOOKS} books.")
        if any(i["book_id"] == book_id for i in current):
            raise LibraryError("Member already has this book.")

        today = date.today()
        record = {
            "issue_id": next_id("I", [i["issue_id"] for i in self.issues]),
            "book_id": book_id,
            "member_id": member_id,
            "issue_date": today.strftime(DATE_FORMAT),
            "due_date": (today + timedelta(days=LOAN_DAYS)).strftime(DATE_FORMAT),
            "return_date": "-",
            "fine": 0,
        }
        self.issues.append(record)
        book.available -= 1
        try:
            self.save_data(self.books_file, self.issues_file)
        except BaseException:
            self.issues.remove(record)
            book.available += 1
            raise
        return record

    def calculate_fine(self, due_date_text):
        late_days = (date.today() - parse_date(due_date_text)).days
        return max(late_days, 0) * FINE_PER_DAY

    def return_book(self, book_id, member_id):
        for record in self.active_issues_of(member_id):
            if record["book_id"] != book_id:
                continue
            book = self.books[book_id]
            record["fine"] = self.calculate_fine(record["due_date"])
            record["return_date"] = date.today().strftime(DATE_FORMAT)
            book.available += 1
            try:
                self.save_data(self.books_file, self.issues_file)
            except BaseException:
                record["fine"], record["return_date"] = 0, "-"
                book.available -= 1
                raise
            return record
        raise LibraryError("No active issue found for this book and member.")

    def borrowing_summary(self, member_id):
        if member_id not in self.members:
            raise LibraryError("Member ID not found.")
        records = [i for i in self.issues if i["member_id"] == member_id]
        return self.members[member_id], records
