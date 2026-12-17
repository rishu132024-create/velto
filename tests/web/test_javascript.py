from pathlib import Path
import unittest

class JavaScriptTests(unittest.TestCase):
    def test_javascript_file_exists(self):
        path = Path("examples/web/first_website/public/script.js")
        self.assertTrue(path.is_file())

    def test_javascript_uses_fetch(self):
        path = Path("examples/web/first_website/public/script.js")
        content = path.read_text(encoding="utf-8")
        self.assertIn("fetch(", content)

    def test_javascript_uses_json(self):
        path = Path("examples/web/first_website/public/script.js")
        content = path.read_text(encoding="utf-8")
        self.assertIn("response.json()", content)

if __name__ == "__main__":
    unittest.main()
