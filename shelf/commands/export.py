"""shelf export"""

from __future__ import annotations

import argparse
import csv
import sys
from dataclasses import fields
from io import TextIOWrapper

from shelf.models import Book
from shelf.store import Store


def register(subparsers) -> None:
    parser = subparsers.add_parser("export", help="write all books to standard output as CSV")
    parser.set_defaults(handler=run)


def run(args: argparse.Namespace, store: Store) -> int:
    books = store.load()
    if isinstance(sys.stdout, TextIOWrapper):
        # Let csv handle line endings, including on Windows.
        sys.stdout.reconfigure(encoding="utf-8", newline="")
    writer = csv.DictWriter(sys.stdout, fieldnames=[field.name for field in fields(Book)])
    writer.writeheader()
    writer.writerows(book.to_dict() for book in books)
    return 0
