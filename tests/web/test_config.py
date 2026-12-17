import unittest

from velto_web.config import WebConfig


class ConfigTests(unittest.TestCase):
    def test_default_config(self):
        config = WebConfig()

        self.assertEqual(config.host, "127.0.0.1")
        self.assertEqual(config.port, 8000)
        self.assertEqual(config.max_request_size, 1024 * 1024)

    def test_custom_config(self):
        config = WebConfig(
            host="127.0.0.1",
            port=9000,
            public_dir="website",
            max_request_size=2048
        )

        self.assertEqual(config.port, 9000)
        self.assertEqual(config.public_dir, "website")
        self.assertEqual(config.max_request_size, 2048)

    def test_invalid_port(self):
        with self.assertRaises(ValueError):
            WebConfig(port=70000)

    def test_invalid_request_size(self):
        with self.assertRaises(ValueError):
            WebConfig(max_request_size=0)


if __name__ == "__main__":
    unittest.main()
