import unittest

from velto_web.router import Router


class RouterTests(unittest.TestCase):
    def setUp(self):
        self.router = Router()

    def test_static_route(self):
        handler = lambda request: "Home"
        self.router.get("/", handler)

        result = self.router.resolve("GET", "/")

        self.assertIsNotNone(result)
        self.assertIs(result[0], handler)
        self.assertEqual(result[1], {})

    def test_dynamic_route(self):
        handler = lambda request: "User"
        self.router.get("/users/{user_id}", handler)

        result = self.router.resolve("GET", "/users/25")

        self.assertIsNotNone(result)
        self.assertIs(result[0], handler)
        self.assertEqual(result[1], {"user_id": "25"})

    def test_post_route(self):
        handler = lambda request: "Created"
        self.router.post("/users/{user_id}", handler)

        result = self.router.resolve("POST", "/users/10")

        self.assertIsNotNone(result)
        self.assertEqual(result[1], {"user_id": "10"})

    def test_method_not_allowed(self):
        self.router.post("/users/{user_id}", lambda request: "OK")

        result = self.router.resolve("GET", "/users/10")

        self.assertIsNone(result)
        self.assertEqual(
            self.router.allowed_methods("/users/10"),
            ["POST"]
        )

    def test_missing_route(self):
        self.assertIsNone(
            self.router.resolve("GET", "/missing")
        )

    def test_duplicate_parameter(self):
        with self.assertRaises(ValueError):
            self.router.get(
                "/users/{user_id}/posts/{user_id}",
                lambda request: "OK"
            )


if __name__ == "__main__":
    unittest.main()
