# Library Management System (Python)

A console-based project to manage books, members, issue/return, due dates and fines for a small library.

## Features
Book registration, book categories, member registration, book search, book issue, book return,
availability tracking, due date calculation (14 days), fine calculation (Rs. 2 per late day),
borrowing summary.

## Concepts used
Lists, dictionaries, functions, classes and objects, datetime module, exception handling, TXT file handling.

## Project structure
```
library_management_system/
├── main.py        # menu and user input (run this)
├── library.py     # Library class: all logic + file handling
├── book.py        # Book class
├── member.py      # Member class
├── data/
│   ├── books.txt    # book records (sample data included)
│   ├── members.txt  # member records (sample data included)
│   └── issues.txt   # issue/return records
└── README.md
```

## How to run
Needs Python 3.8 or newer. From the repository root:
```
cd library_management_system
python main.py
```
On Windows, `py main.py` also works.

## Short demonstration
Start with the sample data (`issues.txt` empty).

| Step | Input | Expected result |
|---|---|---|
| 1 | `4`, `B001`, `M001` | `Book issued. Due date:` today + 14 days |
| 2 | `6` | B001 shows `Available: 2/3` |
| 3 | `4`, `B005`, `M002` | Issued (the only copy) |
| 4 | `4`, `B005`, `M001` | `Error: No copies available right now.` |
| 5 | `4`, `B002`, `M001`, then `4`, `B003`, `M001` | Both issued; M001 holds 3 |
| 6 | `4`, `B004`, `M001` | `Error: Member already has 3 books.` |
| 7 | `5`, `B001`, `M001` | `Book returned on time. No fine.` |
| 8 | `6` | B001 shows `Available: 3/3` |
| 9 | `5`, `B001`, `M001` | `Error: No active issue found for this book and member.` |
| 10 | `9`, `M001` | 3 records, total fine Rs. 0 |
| 11 | `0` | `Thank you! Goodbye.` |

**Late fine:** exit, then in `data/issues.txt` change an unreturned loan's issue date to 24 days ago and its due date to 10 days ago. Run again and return that book: `Fine: Rs. 20`.

The demo changes the files in `data/`. To reset in a Git clone: `git restore data`.

## Rules
- Loan period: 14 days | Fine: Rs. 2 per day after due date | Max 3 books per member.
- A member cannot hold two copies of the same book.
- Title, author and name cannot be blank; phone is 10 digits; copies are at least 1.

## Data safety
- Records are checked at startup. A bad record stops the program with the file and line number, and nothing is overwritten.
- If saving fails, the change is undone.
- If power is lost between two file replacements, the next start reports the mismatch so you can fix it by hand.
