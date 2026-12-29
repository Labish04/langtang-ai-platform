import os
import unittest
from unittest.mock import patch


with patch.dict(os.environ, {}, clear=True):
    with patch("dotenv.load_dotenv", return_value=False):
        from configs.settings import get_bool, get_int


class TestBooleanSettings(unittest.TestCase):

    def test_true_values(self):
        true_values = ["true", "TRUE", "True", "1", "yes", "on", "  true  "]

        for value in true_values:
            with self.subTest(value=value):
                with patch.dict(os.environ, {"TEST_BOOL": value}):
                    result = get_bool("TEST_BOOL")

                    self.assertIs(result, True)

    def test_false_values(self):
        false_values = ["false", "FALSE", "False", "0", "no", "off", "  false  "]

        for value in false_values:
            with self.subTest(value=value):
                with patch.dict(os.environ, {"TEST_BOOL": value}):
                    result = get_bool("TEST_BOOL")

                    self.assertIs(result, False)

    def test_missing_variable_default_false(self):
        with patch.dict(os.environ):
            os.environ.pop("TEST_BOOL", None)

            result = get_bool("TEST_BOOL")

            self.assertIs(result, False)

    def test_missing_variable_custom_default(self):
        with patch.dict(os.environ):
            os.environ.pop("TEST_BOOL", None)

            result = get_bool("TEST_BOOL", default=True)

            self.assertIs(result, True)

    def test_invalid_values(self):
        invalid_values = ["invalid", "maybe", "2", "", "   "]

        for value in invalid_values:
            with self.subTest(value=value):
                with patch.dict(os.environ, {"TEST_BOOL": value}):
                    with self.assertRaises(ValueError):
                        get_bool("TEST_BOOL")


class TestIntegerSettings(unittest.TestCase):

    def test_valid_integer(self):
        with patch.dict(os.environ, {"TEST_INT": "8000"}):
            result = get_int("TEST_INT", default=5000)

            self.assertEqual(result, 8000)
            self.assertIs(type(result), int)

    def test_missing_variable(self):
        with patch.dict(os.environ):
            os.environ.pop("TEST_INT", None)

            result = get_int("TEST_INT", default=5000)

            self.assertEqual(result, 5000)

    def test_whitespace(self):
        with patch.dict(os.environ, {"TEST_INT": "  5432  "}):
            result = get_int("TEST_INT", default=8000)

            self.assertEqual(result, 5432)

    def test_invalid_integer_values(self):
        invalid_values = ["hello", "12.5", "true", "", "   "]

        for value in invalid_values:
            with self.subTest(value=value):
                with patch.dict(os.environ, {"TEST_INT": value}):
                    with self.assertRaises(ValueError):
                        get_int("TEST_INT", default=8000)

    def test_valid_port_boundaries(self):
        valid_ports = [1, 2, 8000, 65534, 65535]

        for port in valid_ports:
            with self.subTest(port=port):
                with patch.dict(os.environ, {"TEST_PORT": str(port)}):
                    result = get_int(
                        "TEST_PORT",
                        default=8000,
                        min_value=1,
                        max_value=65535,
                    )

                    self.assertEqual(result, port)

    def test_invalid_port_boundaries(self):
        invalid_ports = [-1, 0, 65536, 70000]

        for port in invalid_ports:
            with self.subTest(port=port):
                with patch.dict(os.environ, {"TEST_PORT": str(port)}):
                    with self.assertRaises(ValueError):
                        get_int(
                            "TEST_PORT",
                            default=8000,
                            min_value=1,
                            max_value=65535,
                        )

    def test_invalid_default_value(self):
        with patch.dict(os.environ):
            os.environ.pop("TEST_PORT", None)

            with self.assertRaises(ValueError):
                get_int(
                    "TEST_PORT",
                    default=70000,
                    min_value=1,
                    max_value=65535,
                )