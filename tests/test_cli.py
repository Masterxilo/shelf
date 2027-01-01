import csv
import io

from shelf.store import Store
from tests.support import ShelfTestCase


class AddCommandTest(ShelfTestCase):
    def test_add_prints_the_new_book(self):
        result = self.shelf("add", "Dune", "Frank Herbert")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "Added #1 [to-read] Dune by Frank Herbert\n")

    def test_add_writes_to_shelf_path_and_not_to_home(self):
        self.shelf("add", "Dune", "Frank Herbert")

        self.assertTrue(self.shelf_path.exists())
        self.assertFalse((self.home / ".shelf.json").exists())


class ListCommandTest(ShelfTestCase):
    def test_an_empty_shelf_explains_how_to_add_a_book(self):
        result = self.shelf("list")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Your shelf is empty", result.stdout)

    def test_list_shows_every_book_in_id_order(self):
        self.shelf("add", "Dune", "Frank Herbert")
        self.shelf("add", "Kindred", "Octavia E. Butler", "--status", "reading")

        result = self.shelf("list")

        self.assertEqual(result.stdout.splitlines(), [
            "#1 [to-read] Dune by Frank Herbert",
            "#2 [reading] Kindred by Octavia E. Butler",
        ])

    def test_list_by_status_preserves_book_format_and_order(self):
        self.shelf("add", "Kindred", "Octavia E. Butler", "--status", "reading")
        self.shelf("add", "Dune", "Frank Herbert")
        self.shelf("add", "Emma", "Jane Austen", "--status", "done")
        self.shelf("add", "Beloved", "Toni Morrison", "--status", "reading")

        for status, expected in {
            "to-read": ["#2 [to-read] Dune by Frank Herbert"],
            "reading": [
                "#1 [reading] Kindred by Octavia E. Butler",
                "#4 [reading] Beloved by Toni Morrison",
            ],
            "done": ["#3 [done] Emma by Jane Austen"],
        }.items():
            with self.subTest(status=status):
                result = self.shelf("list", "--status", status)

                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout.splitlines(), expected)

    def test_list_reports_the_requested_status_when_nothing_matches(self):
        empty = self.shelf("list", "--status", "reading")
        self.assertEqual(empty.returncode, 0, empty.stderr)
        self.assertEqual(empty.stdout, "No books with status reading.\n")

        self.shelf("add", "Dune", "Frank Herbert")
        result = self.shelf("list", "--status", "done")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "No books with status done.\n")

    def test_list_rejects_invalid_status_and_shows_valid_values(self):
        result = self.shelf("list", "--status", "paused")

        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        for status in ("to-read", "reading", "done"):
            self.assertIn(status, result.stderr)


class ExportCommandTest(ShelfTestCase):
    def test_empty_shelf_exports_only_the_header(self):
        result = self.shelf("export")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "id,title,author,status,added_at,finished_at\n")
        self.assertFalse(self.shelf_path.exists())

    def test_export_preserves_book_data_and_leaves_the_shelf_unchanged(self):
        store = Store(self.shelf_path)
        first = store.add('Part "One",\nPart Two', "Butler, Octavia E.", "reading")
        second = store.add("Dune", "Frank Herbert", "done")
        before = self.shelf_path.read_bytes()

        result = self.shelf("export")

        self.assertEqual(result.returncode, 0, result.stderr)
        rows = list(csv.reader(io.StringIO(result.stdout)))
        self.assertEqual(rows[1:], [
            ["1", first.title, first.author, "reading", first.added_at, ""],
            ["2", "Dune", "Frank Herbert", "done", second.added_at, second.finished_at],
        ])
        self.assertEqual(self.shelf_path.read_bytes(), before)


class StartAndFinishCommandTest(ShelfTestCase):
    def test_start_then_finish_a_book(self):
        self.shelf("add", "Dune", "Frank Herbert")

        started = self.shelf("start", "1")
        finished = self.shelf("finish", "1")

        self.assertEqual(started.stdout, "Started #1 [reading] Dune by Frank Herbert\n")
        self.assertEqual(finished.stdout, "Finished #1 [done] Dune by Frank Herbert\n")

    def test_an_unknown_id_is_an_error(self):
        result = self.shelf("finish", "42")

        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stderr, "shelf: error: no book with id 42\n")


class UsageTest(ShelfTestCase):
    def test_a_missing_command_is_a_usage_error(self):
        result = self.shelf()

        self.assertEqual(result.returncode, 2)
        self.assertIn("usage: shelf", result.stderr)
