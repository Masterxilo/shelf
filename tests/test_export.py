import csv
import io

from shelf.store import Store
from tests.support import ShelfTestCase


class ExportCommandTest(ShelfTestCase):
    def test_empty_shelf_exports_only_the_header_without_creating_a_file(self):
        result = self.shelf("export")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "id,title,author,status,added_at,finished_at\n")
        self.assertFalse(self.shelf_path.exists())

    def test_export_preserves_book_fields_and_leaves_the_shelf_unchanged(self):
        store = Store(self.shelf_path)
        first = store.add('A "Title",\nin two lines', "Smith, A.")
        second = store.add("Kindred", "Octavia E. Butler", "done")
        original = self.shelf_path.read_bytes()

        result = self.shelf("export")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        self.assertEqual(list(csv.reader(io.StringIO(result.stdout))), [
            ["id", "title", "author", "status", "added_at", "finished_at"],
            ["1", first.title, first.author, "to-read", first.added_at, ""],
            ["2", second.title, second.author, "done", second.added_at, second.finished_at],
        ])
        self.assertEqual(self.shelf_path.read_bytes(), original)
