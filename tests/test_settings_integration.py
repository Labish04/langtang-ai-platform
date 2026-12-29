import os
import runpy
import shutil
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SETTINGS_FILE = ROOT / "configs" / "settings.py"


class TestSettingsIntegration(unittest.TestCase):

    def setUp(self):
        """Prepare an isolated configuration environment."""

        self.temp_dir = TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.temp_root = Path(self.temp_dir.name)

        self.config_dir = self.temp_root / "configs"
        self.config_dir.mkdir()

        self.temp_settings = self.config_dir / "settings.py"

        shutil.copyfile(SETTINGS_FILE, self.temp_settings)

        self.env_file = self.temp_root / ".env"

    def load_settings(
        self,
        environment: dict[str, str] | None = None,
    ) -> dict:
        """Execute settings.py with controlled environment variables."""

        if environment is None:
            environment = {}

        with patch.dict(os.environ, environment, clear=True):
            return runpy.run_path(str(self.temp_settings))

    def test_load_environment_file(self):
        self.env_file.write_text(
            "APP_NAME=Langtang Test Platform\n"
            "APP_ENV=testing\n"
            "APP_DEBUG=false\n"
            "API_HOST=127.0.0.1\n"
            "API_PORT=9000\n"
            "POSTGRES_PORT=5433\n",
            encoding="utf-8",
        )

        settings = self.load_settings()

        self.assertEqual(
            settings["APP_NAME"],
            "Langtang Test Platform",
        )

        self.assertEqual(settings["APP_ENV"], "testing")
        self.assertIs(settings["APP_DEBUG"], False)
        self.assertEqual(settings["API_HOST"], "127.0.0.1")
        self.assertEqual(settings["API_PORT"], 9000)
        self.assertEqual(settings["POSTGRES_PORT"], 5433)

    def test_environment_variable_precedence(self):
        self.env_file.write_text(
            "APP_ENV=development\n"
            "API_PORT=8000\n",
            encoding="utf-8",
        )

        settings = self.load_settings({
            "APP_ENV": "production",
            "API_PORT": "9000",
        })

        self.assertEqual(settings["APP_ENV"], "production")
        self.assertEqual(settings["API_PORT"], 9000)

    def test_missing_environment_file(self):
        self.assertFalse(self.env_file.exists())

        settings = self.load_settings()

        self.assertEqual(settings["APP_ENV"], "development")
        self.assertIs(settings["APP_DEBUG"], False)
        self.assertEqual(settings["API_PORT"], 8000)
        self.assertEqual(settings["POSTGRES_PORT"], 5432)
        self.assertIsNone(settings["POSTGRES_PASSWORD"])

    def test_partial_environment_file(self):
        self.env_file.write_text(
            "APP_ENV=testing\n"
            "API_PORT=7000\n",
            encoding="utf-8",
        )

        settings = self.load_settings()

        self.assertEqual(settings["APP_ENV"], "testing")
        self.assertEqual(settings["API_PORT"], 7000)

        self.assertEqual(
            settings["APP_NAME"],
            "Langtang AI Platform",
        )

        self.assertIs(settings["APP_DEBUG"], False)
        self.assertEqual(settings["POSTGRES_HOST"], "localhost")
        self.assertEqual(settings["POSTGRES_PORT"], 5432)

    def test_invalid_debug_configuration(self):
        self.env_file.write_text(
            "APP_DEBUG=invalid\n",
            encoding="utf-8",
        )

        with self.assertRaisesRegex(ValueError, "APP_DEBUG"):
            self.load_settings()

    def test_invalid_api_port(self):
        invalid_ports = ["0", "-1", "65536", "abc", "8.5"]

        for port in invalid_ports:
            with self.subTest(port=port):
                self.env_file.write_text(
                    f"API_PORT={port}\n",
                    encoding="utf-8",
                )

                with self.assertRaisesRegex(
                    ValueError, "API_PORT"
                ):
                    self.load_settings()

    def test_invalid_postgres_port(self):
        invalid_ports = ["0", "-1", "65536", "abc", "5.5"]

        for port in invalid_ports:
            with self.subTest(port=port):
                self.env_file.write_text(
                    f"POSTGRES_PORT={port}\n",
                    encoding="utf-8",
                )

                with self.assertRaisesRegex(
                    ValueError, "POSTGRES_PORT"
                ):
                    self.load_settings()
