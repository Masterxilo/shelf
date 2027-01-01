"""shelf export"""

from __future__ import annotations

import argparse
import csv
import io
import sys

from shelf.store import Store

COLUMNS = ("id", "title", "author", "status", "added_at", "finished_at")


def register(subparsers) -> None:
    parser = subparsers.add_parser("export", help="write the shelf as CSV to standard output")
    parser.set_defaults(handler=run)


def run(args: argparse.Namespace, store: Store) -> int:
    books = store.load()
    if isinstance(sys.stdout, io.TextIOWrapper):
        # Let csv handle line endings, including when redirected on Windows.
        sys.stdout.reconfigure(encoding="utf-8", newline="")
    writer = csv.DictWriter(sys.stdout, fieldnames=COLUMNS)
    writer.writeheader()
    writer.writerows(book.to_dict() for book in books)
    return 0
