# book.py - Book class

class Book:
    def __init__(self, book_id, title, author, category, total, available):
        self.book_id = book_id
        self.title = title
        self.author = author
        self.category = category
        self.total = int(total)
        self.available = int(available)

    def to_line(self):
        return f"{self.book_id}|{self.title}|{self.author}|{self.category}|{self.total}|{self.available}"

    def __str__(self):
        return f"{self.book_id} | {self.title} | {self.author} | {self.category} | Available: {self.available}/{self.total}"
