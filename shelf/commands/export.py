"""shelf export"""

from __future__ import annotations

import argparse
import csv
import sys
from dataclasses import astuple, fields

from shelf.models import Book
from shelf.store import Store


def register(subparsers) -> None:
    parser = subparsers.add_parser("export", help="write the shelf as CSV to standard output")
    parser.set_defaults(handler=run)


def run(args: argparse.Namespace, store: Store) -> int:
    books = store.load()
    if hasattr(sys.stdout, "reconfigure"):
        # Let csv handle line endings, including when redirected on Windows.
        sys.stdout.reconfigure(encoding="utf-8", newline="")
    writer = csv.writer(sys.stdout)
    writer.writerow(field.name for field in fields(Book))
    writer.writerows(map(astuple, books))
    return 0
