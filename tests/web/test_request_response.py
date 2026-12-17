import unittest
from unittest.mock import Mock

from velto_web.request import Request
from velto_web.response import Response


class RequestResponseTests(unittest.TestCase):
    def make_request(self, url="/search?q=velto"):
        handler = Mock()
        handler.path = url
        handler.command = "GET"
        handler.headers = {}

        return Request(handler)

    def test_query_parameter(self):
        request = self.make_request()

        self.assertEqual(request.get_query("q"), "velto")

    def test_missing_query(self):
        request = self.make_request()

        self.assertEqual(request.get_query("missing", "default"), "default")

    def test_request_path(self):
        request = self.make_request("/users/25")

        self.assertEqual(request.path, "/users/25")

    def test_json_response(self):
        response = Response.json({"message": "Hello"})

        self.assertEqual(response.status, 200)
        self.assertIn("application/json", response.content_type)

    def test_html_response(self):
        response = Response.html("<h1>Hello</h1>")

        self.assertEqual(response.status, 200)
        self.assertIn("text/html", response.content_type)

    def test_redirect_response(self):
        response = Response.redirect("/home")

        self.assertEqual(response.status, 302)
        self.assertEqual(response.headers["Location"], "/home")


if __name__ == "__main__":
    unittest.main()
