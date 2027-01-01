"""shelf import FILE"""

from __future__ import annotations

import argparse
import csv

from shelf.models import Book
from shelf.store import ShelfError, Store

COLUMNS = ("title", "author")


def register(subparsers) -> None:
    parser = subparsers.add_parser("import", help="add the books in a CSV file to your shelf")
    parser.add_argument("file", metavar="FILE", help="a CSV file with title and author columns")
    parser.set_defaults(handler=run)


def read_rows(path: str) -> list[dict[str, str]]:
    """The title and author of every row of a CSV file, in file order.

    Columns are read by name, so the file may have more columns than title
    and author, in any order. The whole file is read before anything is
    written, so a file that cannot be read changes nothing.
    """
    try:
        with open(path, encoding="utf-8", newline="") as source:
            reader = csv.DictReader(source)
            header = reader.fieldnames or []
            missing = [column for column in COLUMNS if column not in header]
            if missing:
                raise ShelfError(f"{path} has no {missing[0]} column: expected a header with title and author")
            rows = []
            for row in reader:
                title, author = row.get("title"), row.get("author")
                if not title or not author:
                    raise ShelfError(f"{path} line {reader.line_num}: title and author are required")
                rows.append({"title": title, "author": author})
    except OSError as error:
        raise ShelfError(f"cannot read {path}: {error.strerror or error}") from None
    except csv.Error as error:
        raise ShelfError(f"cannot read {path}: {error}") from None
    except UnicodeDecodeError:
        raise ShelfError(f"cannot read {path}: the file is not UTF-8") from None
    return rows


def run(args: argparse.Namespace, store: Store) -> int:
    books = store.load()
    # Title and author of a book already on the shelf, mapped to that book.
    # The shelf can hold several copies of a book, so the first one is kept:
    # it is the one reported for a duplicate row.
    known: dict[tuple[str, str], Book] = {}
    for book in books:
        known.setdefault((book.title, book.author), book)
    next_id = max((book.id for book in books), default=0) + 1

    lines = []
    imported = False
    for row in read_rows(args.file):
        key = (row["title"], row["author"])
        existing = known.get(key)
        if existing is not None:
            lines.append(f"Skipped, already on the shelf: {existing}")
            continue
        book = Book(id=next_id, title=row["title"], author=row["author"])
        books.append(book)
        known[key] = book
        lines.append(f"Added {book}")
        imported = True
        next_id += 1

    if imported:
        # One save for the whole file, not one per book.
        store.save(books)
    # Printed after the save, in file order, so nothing is announced unless
    # the whole file was stored.
    for line in lines:
        print(line)
    return 0
