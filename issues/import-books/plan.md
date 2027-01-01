# Plan: `python3 -m shelf import FILE`

Task 1 and task 2 are finished, committed and pushed.

## Decisions

- **Duplicate handling** (decided by Paul): a row whose exact title and author are
  already on the shelf is skipped without any output in task 1. Task 2 adds a line
  that reports the existing book in its `__str__` form, the format `shelf list`
  prints, with a short explanation.
- **Assumptions**: the match is exact, case sensitive and does not trim spaces.
  Skipped rows are reported on standard output.

## Task 1: read the CSV header (`title,author`) and import the books that are new — DONE

- New command `shelf import FILE` in `shelf/commands/import_books.py`, found
  automatically by `shelf/commands/__init__.py`. The module cannot be called
  `import.py` because `import` is a keyword, so it is `import_books.py`, like
  `list_books.py` for `list`.
- The file is read with `csv.DictReader`, UTF-8 and `newline=""`, so columns are
  taken by name and a quoted title such as `"I, Robot"` parses correctly. A file
  written by `shelf export` (wider header) can be imported too.
- A missing file, or a header without `title` or `author`, raises `ShelfError`:
  `shelf: error: ...` and exit code 1.
- The shelf is loaded once; rows already on the shelf are skipped; new books are
  appended in file order with the next ids and status `to-read`; the shelf is saved
  once at the end.
- One `Added #id [to-read] Title by Author` line is printed per imported book.
- Tests: `ImportCommandTest` in `tests/test_cli.py` (10 tests).

**Finished:** commit `8964971 S2: Add shelf import for new books in a CSV file` on
branch `s2-import-books-from-csv` (`shelf/commands/import_books.py`,
`tests/test_cli.py`). Pushed to `origin/s2-import-books-from-csv` (`192a3c9..8964971`).

**Evidence:** `python -m unittest` ends in `Ran 28 tests ... OK`. Against a temporary
copy of the shelf, `python -m shelf import books.csv` added 5 books (ids 7-11) and
skipped the 2 repeated rows; a second run added nothing; a missing file exited 1;
the real `books.json` kept the same SHA-256.

**Added beyond the plan** (all covered by tests):

- A row with an empty title or author is an error naming the line, and nothing is
  written, so a null never reaches the shelf.
- An unreadable file (not found, malformed CSV, not UTF-8) reports `shelf: error: ...`
  instead of a traceback.
- The shelf is saved only when something was imported, so importing a file with
  nothing new leaves `books.json` byte identical.

## Task 2: report the book already on the shelf for a duplicate row — DONE

In `shelf/commands/import_books.py`, where the duplicate row hit a plain `continue`.

- For every skipped row, print one line with the existing book in its `__str__` form
  (`shelf/models.py`) plus explanatory text, for example:
  `Skipped, already on the shelf: #3 [to-read] Dune by Frank Herbert`
- The line goes to standard output, next to the `Added` lines, so the order of the
  file stays visible. It is information, not an error: the exit code stays 0.
- The book reported is the first one on the shelf whose title and author match, which
  matters because the shelf can hold several copies (Dune is ids 3, 5 and 6).
- A duplicate that comes from an earlier row of the same file reports the book this
  import just added.
- No `Added` line is printed for a skipped row.

**Tests:** extend `ImportCommandTest` in `tests/test_cli.py`.

- The skip line contains the existing book's id and status in `__str__` form.
- A duplicate inside the file reports the book imported moments earlier.
- Standard output has one `Added` line per new book and one `Skipped` line per
  duplicate, in file order, with exit code 0.
- Two existing tests assert the silent behaviour of task 1 and must be updated:
  `test_a_book_already_on_the_shelf_is_not_imported_again` (exact stdout) and
  `test_importing_nothing_new_leaves_the_shelf_file_untouched` (empty stdout).
  A third one asserts the same silence and was updated as well:
  `test_a_row_repeated_inside_the_file_is_imported_once`.

**Checks:** `python -m unittest`, then `python -m shelf import books.csv` with
`SHELF_PATH` pointing at a temporary copy: 5 `Added` and 2 `Skipped` lines.

**Finished:** commit `1558d01 S2: Report the book already on the shelf for skipped
import rows` on branch `s2-import-books-from-csv` (`shelf/commands/import_books.py`,
`tests/test_cli.py`), pushed.

- `run` keeps a dict from title and author to the first matching book, so the first
  copy is the one reported; the lines are collected in file order and printed after
  the single save, so nothing is announced unless the file was stored. The shelf is
  still saved only when something was imported.
- **Evidence:** `python -m unittest` ends in `Ran 32 tests ... OK`. Against a temporary
  copy of the shelf, `python -m shelf import books.csv` printed 5 `Added` and 2
  `Skipped` lines in file order; a second run printed 7 `Skipped` lines, left the copy
  at 11 books and exited 0; the real `books.json` kept the same SHA-256. With the task 1
  file restored in a temporary copy, `ImportCommandTest` ends in `FAILED (failures=7)`.
- **Tests:** three updated, four added.

**Added beyond the plan:**

- A regression test, `test_regression_a_duplicate_row_is_reported_instead_of_skipped_silently`,
  which fails on the behaviour of task 1.
- A test for a shelf that holds several copies of the book, and one for the status of
  the existing book in the reported line.

## Not done

Nothing in this plan. The branch is open as pull request #6,
https://github.com/Masterxilo/shelf/pull/6, `s2-import-books-from-csv` into `main`.
