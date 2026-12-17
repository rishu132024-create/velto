from pathlib import Path
import tempfile
import unittest

from velto_web.static import StaticFiles

class StaticTests(unittest.TestCase):
    def test_css_file(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "style.css").write_text("body {}", encoding="utf-8")

            static = StaticFiles(directory)

            self.assertEqual(static.read("style.css"), b"body {}")

    def test_css_content_type(self):
        with tempfile.TemporaryDirectory() as directory:
            static = StaticFiles(directory)

            self.assertEqual(
                static.content_type(Path("style.css")),
                "text/css; charset=utf-8"
            )

    def test_missing_file(self):
        with tempfile.TemporaryDirectory() as directory:
            static = StaticFiles(directory)

            self.assertIsNone(static.read("missing.css"))

    def test_path_traversal(self):
        with tempfile.TemporaryDirectory() as directory:
            static = StaticFiles(directory)

            self.assertIsNone(static.get_file("../secret.txt"))

if __name__ == "__main__":
    unittest.main()
