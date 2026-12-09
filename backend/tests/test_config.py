import unittest
from app.core.config import ConfigurationError, load_settings


class ConfigTests(unittest.TestCase):
    def setUp(self):
        self.env = {
            "APP_ENV": "development",
            "DATABASE_URL": "postgresql://fixture_user:fixture_password@localhost/tributaec_dev",
            "SESSION_SECRET": "synthetic-test-value-" * 3,
        }

    def test_valid_and_redacted(self):
        settings = load_settings(self.env)
        self.assertEqual(settings.app_env, "development")
        self.assertNotIn("fixture_password", repr(settings))
        self.assertNotIn(self.env["SESSION_SECRET"], repr(settings))

    def test_missing_variables(self):
        for key in self.env:
            with self.subTest(key=key):
                with self.assertRaises(ConfigurationError):
                    load_settings({k: v for k, v in self.env.items() if k != key})

    def test_invalid_mode(self):
        with self.assertRaises(ConfigurationError):
            load_settings(dict(self.env, APP_ENV="production"))

    def test_invalid_url_does_not_leak(self):
        with self.assertRaises(ConfigurationError) as exc:
            load_settings(dict(self.env, DATABASE_URL="invalid-secret-marker"))
        self.assertNotIn("invalid-secret-marker", str(exc.exception))

    def test_short_or_placeholder_secret(self):
        for value in ("short", "replace_me" * 5):
            with self.subTest(value=value):
                with self.assertRaises(ConfigurationError):
                    load_settings(dict(self.env, SESSION_SECRET=value))

    def test_test_database_isolation_guard(self):
        with self.assertRaises(ConfigurationError):
            load_settings(dict(self.env, APP_ENV="test"))
        settings = load_settings(dict(self.env, APP_ENV="test", DATABASE_URL=self.env["DATABASE_URL"] + "_test"))
        self.assertEqual(settings.app_env, "test")


if __name__ == "__main__":
    unittest.main()
