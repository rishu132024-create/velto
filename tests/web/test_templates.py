import unittest
import tempfile
from pathlib import Path

from velto_web.templates import TemplateEngine, TemplateError


class TemplateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.engine = TemplateEngine(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def write_template(self, name, content):
        path = Path(self.temp.name) / name
        path.write_text(content, encoding="utf-8")

    def test_dynamic_values(self):
        self.write_template("test.html", "Hello {{ name }}")
        result = self.engine.render("test.html", {"name": "Velto"})
        self.assertEqual(result, "Hello Velto")

    def test_html_escaping(self):
        self.write_template("test.html", "{{ name }}")
        result = self.engine.render(
            "test.html",
            {"name": "<script>"}
        )
        self.assertEqual(result, "&lt;script&gt;")

    def test_missing_template(self):
        with self.assertRaises(TemplateError):
            self.engine.render("missing.html")


if __name__ == "__main__":
    unittest.main()
