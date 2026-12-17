import unittest

from velto_web.validation import (
    required,
    min_length,
    max_length,
    valid_email,
    validate
)


class ValidationTests(unittest.TestCase):

    def test_required(self):
        self.assertEqual(required("Velto", "name"), "Velto")

    def test_required_empty(self):
        with self.assertRaises(ValueError):
            required("", "name")

    def test_min_length(self):
        self.assertEqual(min_length("Hello", 3, "name"), "Hello")

    def test_max_length(self):
        with self.assertRaises(ValueError):
            max_length("Velto", 3, "name")

    def test_valid_email(self):
        self.assertEqual(
            valid_email("test@example.com"),
            "test@example.com"
        )

    def test_invalid_email(self):
        with self.assertRaises(ValueError):
            valid_email("invalid-email")

    def test_validate(self):
        cleaned, errors = validate(
            {
                "name": "Velto",
                "email": "test@example.com"
            },
            {
                "name": [("required",), ("min", 2)],
                "email": [("required",), ("email",)]
            }
        )

        self.assertEqual(cleaned["name"], "Velto")
        self.assertEqual(errors, {})


if __name__ == "__main__":
    unittest.main()
