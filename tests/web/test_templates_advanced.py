import tempfile
import unittest
from pathlib import Path

from velto_web.templates import TemplateEngine, TemplateError


class AdvancedTemplateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.engine = TemplateEngine(self.root)

    def tearDown(self):
        self.temp.cleanup()

    def write(self, name, content):
        (self.root / name).write_text(content, encoding="utf-8")

    def test_if_else(self):
        self.write(
            "test.html",
            "{% if logged_in %}YES{% else %}NO{% endif %}"
        )
        self.assertEqual(
            self.engine.render("test.html", {"logged_in": True}),
            "YES"
        )

    def test_for_loop(self):
        self.write(
            "test.html",
            "{% for item in items %}{{ item }} {% endfor %}"
        )
        self.assertEqual(
            self.engine.render("test.html", {"items": ["A", "B"]}),
            "A B "
        )

    def test_inheritance(self):
        self.write(
            "base.html",
            "<h1>{% block content %}Base{% endblock %}</h1>"
        )
        self.write(
            "child.html",
            '{% extends "base.html" %}{% block content %}Child{% endblock %}'
        )
        self.assertEqual(
            self.engine.render("child.html"),
            "<h1>Child</h1>"
        )

    def test_html_escape(self):
        self.write("test.html", "{{ name }}")
        result = self.engine.render(
            "test.html",
            {"name": "<script>alert(1)</script>"}
        )
        self.assertEqual(
            result,
            "&lt;script&gt;alert(1)&lt;/script&gt;"
        )

    def test_missing_template(self):
        with self.assertRaises(TemplateError):
            self.engine.render("missing.html")


if __name__ == "__main__":
    unittest.main()

