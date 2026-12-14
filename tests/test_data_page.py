import base64
import gzip
import hashlib
import io
import logging
import os
import sys
import tempfile
import unittest
from datetime import UTC, datetime, timedelta
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import data_page
from data_page import DataPageError, data_opens, fix_lists, prepare, read_secret

REVEAL_AT = datetime(2026, 12, 16, 7, 0, tzinfo=UTC)
BEFORE = REVEAL_AT - timedelta(seconds=1)
AFTER = REVEAL_AT + timedelta(seconds=1)
# A README invented for the tests, with the kinds of content a real one has.
README = """# A synthetic README for the tests

Invented records, made up for these tests: [an address](https://example.org/).

## Contents

| Records | Count |
|---|---|
| Things | 12 |

Two kinds:
- one
  - inner
- two

```
code
```
"""
SECRET_LINE = "Invented records, made up for these tests"


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def as_secret(text: str) -> str:
    return base64.b64encode(gzip.compress(text.encode("utf-8"))).decode("ascii")


class PrepareTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.out = Path(self.tmp.name) / "build"

    def tearDown(self):
        self.tmp.cleanup()

    def prepare(self, readme=README, now=AFTER, **options):
        return prepare(self.out, readme, sha(README), now, REVEAL_AT, **options)

    def test_before_the_start_the_countdown(self):
        self.assertFalse(self.prepare(now=BEFORE))
        page = (self.out / "docs" / "data.md").read_text(encoding="utf-8")
        self.assertEqual(page, (ROOT / "docs" / "data.md").read_text(encoding="utf-8"))
        self.assertNotIn(SECRET_LINE, page)
        self.assertTrue((self.out / "docs" / "index.md").is_file())
        self.assertTrue((self.out / "theme" / "main.html").is_file())

    def test_from_the_start_the_readme_in_place_of_the_countdown(self):
        self.assertTrue(self.prepare(now=REVEAL_AT))
        page = (self.out / "docs" / "data.md").read_text(encoding="utf-8")
        self.assertTrue(page.startswith("# A synthetic README for the tests\n\nThe README that comes with the data"))
        self.assertNotIn('class="countdown"', page)
        self.assertIn("Two kinds:\n\n- one\n    - inner", page)
        config = (self.out / "mkdocs.yml").read_text(encoding="utf-8")
        self.assertEqual(config, (ROOT / "mkdocs.yml").read_text(encoding="utf-8"))

    def test_a_rehearsal_ignores_the_time(self):
        self.assertTrue(self.prepare(now=BEFORE, ignore_time=True))

    def test_without_a_readme_no_data_page(self):
        self.assertFalse(self.prepare(readme=None))

    def test_another_readme_refused_before_and_after(self):
        for now in (BEFORE, AFTER):
            with self.subTest(now=now), self.assertRaises(DataPageError):
                self.prepare(readme=README + "edited\n", now=now)

    def test_the_repository_itself_refused(self):
        with self.assertRaises(DataPageError):
            prepare(ROOT, README, sha(README), AFTER, REVEAL_AT)

    def test_a_folder_that_is_not_a_copy_refused(self):
        self.out.mkdir()
        (self.out / "keep.txt").write_text("mine", encoding="utf-8")
        with self.assertRaises(DataPageError):
            self.prepare()
        self.assertTrue((self.out / "keep.txt").exists())

    def test_the_repository_unchanged(self):
        before = (ROOT / "docs" / "data.md").read_text(encoding="utf-8")
        self.prepare()
        self.assertEqual((ROOT / "docs" / "data.md").read_text(encoding="utf-8"), before)
        self.assertNotIn(SECRET_LINE, before)


class SecretTest(unittest.TestCase):
    def test_the_secret_read(self):
        self.assertEqual(read_secret(as_secret(README)), README)

    def test_the_secret_with_line_breaks_read(self):
        secret = as_secret(README)
        wrapped = "\n".join(secret[i : i + 76] for i in range(0, len(secret), 76))
        self.assertEqual(read_secret(wrapped), README)

    def test_a_secret_that_is_not_gzip_refused(self):
        with self.assertRaises(DataPageError):
            read_secret(base64.b64encode(b"plain text").decode("ascii"))


class FixListsTest(unittest.TestCase):
    def test_a_blank_line_before_a_list_after_a_paragraph(self):
        self.assertEqual(fix_lists(["Two things:", "- one", "- two"]), ["Two things:", "", "- one", "- two"])

    def test_nested_items_indented_by_four(self):
        self.assertEqual(fix_lists(["- one", "  - inner"]), ["- one", "    - inner"])

    def test_code_blocks_left_alone(self):
        lines = ["```", "text", "- not an item", "```"]
        self.assertEqual(fix_lists(lines), lines)


class CommandTest(unittest.TestCase):
    """The command's output never holds the README's text."""

    def run_main(self, argv, secret):
        stream = io.StringIO()
        handler = logging.StreamHandler(stream)
        root = logging.getLogger()
        level = root.level
        root.addHandler(handler)
        root.setLevel(logging.INFO)
        try:
            with (
                mock.patch.dict(os.environ, {"DATA_README": secret}),
                mock.patch.object(data_page, "ROOT", self.root),
                mock.patch("sys.stdout", stream),
                mock.patch("sys.stderr", stream),
            ):
                code = data_page.main(argv)
        finally:
            root.removeHandler(handler)
            root.setLevel(level)
        return code, stream.getvalue()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "site"
        (self.root / "docs").mkdir(parents=True)
        (self.root / "theme").mkdir()
        (self.root / "docs" / "index.md").write_text("# Task\n", encoding="utf-8")
        (self.root / "docs" / "data.md").write_text("# Data\n", encoding="utf-8")
        (self.root / "mkdocs.yml").write_text(
            'nav:\n  - Task: index.md\nextra:\n  data_opens: "2026-12-16T07:00:00Z"\n', encoding="utf-8"
        )
        (self.root / "data_readme.sha256").write_text(sha(README) + "\n", encoding="utf-8")
        self.out = str(Path(self.tmp.name) / "build")

    def tearDown(self):
        self.tmp.cleanup()

    def test_after_the_start_from_the_secret(self):
        code, output = self.run_main(
            ["--out", self.out, "--reveal-at", "2026-12-16T07:00:00Z", "--now", "2026-12-16T07:00:01Z"],
            as_secret(README),
        )
        self.assertEqual(code, 0)
        self.assertIn("SHA-256 matches", output)
        self.assertNotIn(SECRET_LINE, output)
        self.assertTrue((Path(self.out) / "docs" / "data.md").exists())

    def test_a_mismatch_says_so_without_the_text(self):
        code, output = self.run_main(
            ["--out", self.out, "--reveal-at", "2026-12-16T07:00:00Z", "--now", "2026-12-15T07:00:00Z"],
            as_secret(README.replace("12", "13")),
        )
        self.assertEqual(code, 1)
        self.assertIn("SHA-256", output)
        self.assertNotIn(SECRET_LINE, output)

    def test_the_time_from_mkdocs_yml(self):
        self.assertEqual(data_opens(self.root), REVEAL_AT)
        code, _ = self.run_main(["--out", self.out, "--now", "2026-12-16T06:59:59Z", "--require"], as_secret(README))
        self.assertEqual(code, 1)
        code, _ = self.run_main(["--out", self.out, "--now", "2026-12-16T07:00:00Z", "--require"], as_secret(README))
        self.assertEqual(code, 0)

    def test_required_but_before_the_start(self):
        code, _ = self.run_main(
            ["--out", self.out, "--reveal-at", "2026-12-16T07:00:00Z", "--now", "2026-12-15T07:00:00Z", "--require"],
            as_secret(README),
        )
        self.assertEqual(code, 1)


if __name__ == "__main__":
    unittest.main()
