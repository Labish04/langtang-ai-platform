"""Automated tests for temperature statistics processing."""

import csv
import importlib.util
import io
import math
import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]

SCRIPT_PATH = (
    ROOT
    / "data-platform"
    / "processing"
    / "temperature_statistics.py"
)

spec = importlib.util.spec_from_file_location(
    "temperature_statistics",
    SCRIPT_PATH,
)

if spec is None or spec.loader is None:
    raise ImportError("Unable to load temperature statistics module.")

temperature_statistics = importlib.util.module_from_spec(spec)

spec.loader.exec_module(temperature_statistics)


class TestReadObservations(unittest.TestCase):
    """Test CSV reading and structural validation."""

    def setUp(self):
        """Create an isolated temporary directory."""

        self.temp_dir = TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.temp_path = Path(self.temp_dir.name)
        self.input_file = self.temp_path / "observations.csv"

    def test_valid_csv(self):
        """Verify that a valid CSV produces observation dictionaries."""

        self.input_file.write_text(
            "station,temperature_c\n"
            "Langtang,5\n"
            "Kyanjin,3\n"
            "Yala,1\n",
            encoding="utf-8",
        )

        observations = temperature_statistics.read_observations(
            self.input_file
        )

        expected = [
            {"station": "Langtang", "temperature_c": "5"},
            {"station": "Kyanjin", "temperature_c": "3"},
            {"station": "Yala", "temperature_c": "1"},
        ]

        self.assertEqual(observations, expected)

    def test_missing_file(self):
        """Reject a nonexistent input file."""

        with self.assertRaises(FileNotFoundError):
            temperature_statistics.read_observations(self.input_file)

    def test_empty_file(self):
        """Reject an empty CSV file."""

        self.input_file.write_text("", encoding="utf-8")

        with self.assertRaisesRegex(
            ValueError,
            "empty or missing headers",
        ):
            temperature_statistics.read_observations(self.input_file)

    def test_duplicate_headers(self):
        """Reject duplicate CSV column names."""

        self.input_file.write_text(
            "station,temperature_c,temperature_c\n"
            "Langtang,5,99\n",
            encoding="utf-8",
        )

        with self.assertRaisesRegex(
            ValueError,
            "Duplicate CSV columns",
        ):
            temperature_statistics.read_observations(self.input_file)

    def test_missing_required_columns(self):
        """Reject datasets missing required columns."""

        self.input_file.write_text(
            "location,temp\n"
            "Langtang,5\n",
            encoding="utf-8",
        )

        with self.assertRaisesRegex(
            ValueError,
            "Missing required CSV columns",
        ):
            temperature_statistics.read_observations(self.input_file)

    def test_empty_header(self):
        """Reject unnamed CSV columns."""

        self.input_file.write_text(
            "station,,temperature_c\n"
            "Langtang,100,5\n",
            encoding="utf-8",
        )

        with self.assertRaisesRegex(
            ValueError,
            "empty column names",
        ):
            temperature_statistics.read_observations(self.input_file)

    def test_duplicate_normalized_headers(self):
        """Reject duplicate headers after whitespace normalization."""

        self.input_file.write_text(
            "station,temperature_c, temperature_c \n"
            "Langtang,5,99\n",
            encoding="utf-8",
        )

        with self.assertRaisesRegex(
            ValueError,
            "Duplicate CSV columns",
        ):
            temperature_statistics.read_observations(self.input_file)

    def test_extra_fields(self):
        """Reject rows containing unexpected extra fields."""

        self.input_file.write_text(
            "station,temperature_c\n"
            "Langtang,5,unexpected\n",
            encoding="utf-8",
        )

        with self.assertRaisesRegex(
            ValueError,
            "CSV line 2: unexpected extra fields",
        ):
            temperature_statistics.read_observations(self.input_file)

    def test_missing_fields(self):
        """Reject rows containing fewer fields than the header."""

        self.input_file.write_text(
            "station,temperature_c\n"
            "Langtang\n",
            encoding="utf-8",
        )

        with self.assertRaisesRegex(
            ValueError,
            "CSV line 2: missing fields",
        ):
            temperature_statistics.read_observations(self.input_file)

    def test_whitespace_headers(self):
        """Normalize surrounding whitespace in CSV headers."""

        self.input_file.write_text(
            " station , temperature_c \n"
            "Langtang,5\n",
            encoding="utf-8",
        )

        observations = temperature_statistics.read_observations(
            self.input_file
        )

        expected = [
            {"station": "Langtang", "temperature_c": "5"},
        ]

        self.assertEqual(observations, expected)

    def test_utf8_bom(self):
        """Read CSV files containing a UTF-8 byte order mark."""

        self.input_file.write_text(
            "station,temperature_c\n"
            "Langtang,5\n",
            encoding="utf-8-sig",
        )

        observations = temperature_statistics.read_observations(
            self.input_file
        )

        expected = [
            {"station": "Langtang", "temperature_c": "5"},
        ]

        self.assertEqual(observations, expected)

    def test_malformed_csv(self):
        """Reject malformed CSV data containing an unclosed quote."""

        self.input_file.write_text(
            'station,temperature_c\n'
            'Langtang,"5\n',
            encoding="utf-8",
        )

        with self.assertRaises(csv.Error):
            temperature_statistics.read_observations(self.input_file)


class TestValidateObservations(unittest.TestCase):
    """Test observation content and numerical validation."""

    def test_valid_observations(self):
        """Convert valid temperature strings into floats."""

        observations = [
            {"station": "Langtang", "temperature_c": "5"},
            {"station": "Kyanjin", "temperature_c": "3"},
            {"station": "Yala", "temperature_c": "1"},
        ]

        temperatures = temperature_statistics.validate_observations(
            observations
        )

        self.assertEqual(temperatures, [5.0, 3.0, 1.0])

        self.assertTrue(
            all(isinstance(value, float) for value in temperatures)
        )

    def test_empty_observations(self):
        """Reject an empty collection of observations."""

        with self.assertRaisesRegex(
            ValueError,
            "Dataset contains no observations",
        ):
            temperature_statistics.validate_observations([])

    def test_missing_required_columns(self):
        """Reject observations missing required fields."""

        invalid_rows = [
            {"station": "Langtang"},
            {"temperature_c": "5"},
            {},
        ]

        for row in invalid_rows:
            with self.subTest(row=row):
                with self.assertRaisesRegex(
                    ValueError,
                    "missing required columns",
                ):
                    temperature_statistics.validate_observations([row])

    def test_missing_station(self):
        """Reject missing or blank station names."""

        invalid_stations = ["", "   ", None]

        for station in invalid_stations:
            with self.subTest(station=station):
                observations = [
                    {
                        "station": station,
                        "temperature_c": "5",
                    }
                ]

                with self.assertRaisesRegex(
                    ValueError,
                    "missing station name",
                ):
                    temperature_statistics.validate_observations(
                        observations
                    )

    def test_missing_temperature(self):
        """Reject missing or blank temperature values."""

        invalid_values = ["", "   ", None]

        for value in invalid_values:
            with self.subTest(value=value):
                observations = [
                    {
                        "station": "Langtang",
                        "temperature_c": value,
                    }
                ]

                with self.assertRaisesRegex(
                    ValueError,
                    "missing temperature",
                ):
                    temperature_statistics.validate_observations(
                        observations
                    )

    def test_invalid_temperature(self):
        """Reject temperature values that cannot be converted."""

        invalid_values = ["hello", "5C", "unknown", "1.2.3", "--5"]

        for value in invalid_values:
            with self.subTest(value=value):
                observations = [
                    {
                        "station": "Langtang",
                        "temperature_c": value,
                    }
                ]

                with self.assertRaisesRegex(
                    ValueError,
                    "invalid temperature",
                ):
                    temperature_statistics.validate_observations(
                        observations
                    )

    def test_non_finite_temperatures(self):
        """Reject NaN and infinite temperature values."""

        invalid_values = [
            "NaN",
            "nan",
            "inf",
            "-inf",
            "Infinity",
            "-Infinity",
        ]

        for value in invalid_values:
            with self.subTest(value=value):
                observations = [
                    {
                        "station": "Langtang",
                        "temperature_c": value,
                    }
                ]

                with self.assertRaisesRegex(
                    ValueError,
                    "temperature must be finite",
                ):
                    temperature_statistics.validate_observations(
                        observations
                    )

    def test_negative_and_decimal_temperatures(self):
        """Accept negative, decimal and zero temperatures."""

        observations = [
            {"station": "Langtang", "temperature_c": "-5.75"},
            {"station": "Kyanjin", "temperature_c": "-12.50"},
            {"station": "Yala", "temperature_c": "0.0"},
        ]

        temperatures = temperature_statistics.validate_observations(
            observations
        )

        self.assertEqual(temperatures, [-5.75, -12.5, 0.0])

    def test_temperature_whitespace(self):
        """Accept numeric temperatures surrounded by whitespace."""

        observations = [
            {"station": "Langtang", "temperature_c": "  5.25  "},
        ]

        temperatures = temperature_statistics.validate_observations(
            observations
        )

        self.assertEqual(temperatures, [5.25])

    def test_single_observation(self):
        """Allow one valid observation during validation."""

        observations = [
            {"station": "Langtang", "temperature_c": "5"},
        ]

        temperatures = temperature_statistics.validate_observations(
            observations
        )

        self.assertEqual(temperatures, [5.0])

    def test_original_observations_preserved(self):
        """Ensure validation does not modify input observations."""

        observations = [
            {"station": "Langtang", "temperature_c": "5"},
            {"station": "Kyanjin", "temperature_c": "3"},
        ]

        original = deepcopy(observations)

        temperature_statistics.validate_observations(observations)

        self.assertEqual(observations, original)

    def test_error_row_number(self):
        """Report the location of an invalid observation."""

        observations = [
            {"station": "Langtang", "temperature_c": "5"},
            {"station": "Kyanjin", "temperature_c": "invalid"},
            {"station": "Yala", "temperature_c": "1"},
        ]

        with self.assertRaisesRegex(
            ValueError,
            "CSV row 3: invalid temperature",
        ):
            temperature_statistics.validate_observations(observations)


class TestCalculateStatistics(unittest.TestCase):
    """Test descriptive statistical calculations."""

    def test_valid_statistics(self):
        """Calculate correct statistics for a known dataset."""

        temperatures = [5.0, 3.0, 1.0]

        result = temperature_statistics.calculate_statistics(
            temperatures
        )

        self.assertEqual(result["observation_count"], 3)

        self.assertAlmostEqual(
            result["mean_temperature_c"],
            3.0,
        )

        self.assertAlmostEqual(
            result["min_temperature_c"],
            1.0,
        )

        self.assertAlmostEqual(
            result["max_temperature_c"],
            5.0,
        )

        self.assertAlmostEqual(
            result["std_temperature_c"],
            2.0,
        )

    def test_output_schema(self):
        """Return the expected statistical fields."""

        result = temperature_statistics.calculate_statistics(
            [5.0, 3.0, 1.0]
        )

        expected_fields = {
            "observation_count",
            "mean_temperature_c",
            "min_temperature_c",
            "max_temperature_c",
            "std_temperature_c",
        }

        self.assertEqual(set(result.keys()), expected_fields)

    def test_output_types(self):
        """Return correctly typed statistical measurements."""

        result = temperature_statistics.calculate_statistics(
            [5.0, 3.0, 1.0]
        )

        self.assertIs(type(result["observation_count"]), int)

        float_fields = [
            "mean_temperature_c",
            "min_temperature_c",
            "max_temperature_c",
            "std_temperature_c",
        ]

        for field in float_fields:
            with self.subTest(field=field):
                self.assertIsInstance(result[field], float)

    def test_empty_temperatures(self):
        """Reject an empty temperature dataset."""

        with self.assertRaisesRegex(
            ValueError,
            "At least two temperature observations",
        ):
            temperature_statistics.calculate_statistics([])

    def test_single_temperature(self):
        """Reject a single observation for sample statistics."""

        with self.assertRaisesRegex(
            ValueError,
            "At least two temperature observations",
        ):
            temperature_statistics.calculate_statistics([5.0])

    def test_two_temperatures(self):
        """Calculate sample statistics for two observations."""

        result = temperature_statistics.calculate_statistics(
            [2.0, 4.0]
        )

        self.assertEqual(result["observation_count"], 2)

        self.assertAlmostEqual(
            result["mean_temperature_c"],
            3.0,
        )

        self.assertAlmostEqual(
            result["std_temperature_c"],
            math.sqrt(2),
        )

    def test_identical_temperatures(self):
        """Return zero standard deviation for constant values."""

        result = temperature_statistics.calculate_statistics(
            [5.0, 5.0, 5.0]
        )

        self.assertAlmostEqual(
            result["mean_temperature_c"],
            5.0,
        )

        self.assertAlmostEqual(
            result["std_temperature_c"],
            0.0,
        )

    def test_negative_temperatures(self):
        """Calculate statistics for below-freezing observations."""

        temperatures = [-10.0, -5.0, -15.0]

        result = temperature_statistics.calculate_statistics(
            temperatures
        )

        self.assertAlmostEqual(
            result["mean_temperature_c"],
            -10.0,
        )

        self.assertAlmostEqual(
            result["min_temperature_c"],
            -15.0,
        )

        self.assertAlmostEqual(
            result["max_temperature_c"],
            -5.0,
        )

        self.assertAlmostEqual(
            result["std_temperature_c"],
            5.0,
        )

    def test_mixed_temperatures(self):
        """Calculate statistics for temperatures crossing zero."""

        result = temperature_statistics.calculate_statistics(
            [-5.0, 0.0, 5.0]
        )

        self.assertAlmostEqual(
            result["mean_temperature_c"],
            0.0,
        )

        self.assertAlmostEqual(
            result["std_temperature_c"],
            5.0,
        )

    def test_decimal_temperatures(self):
        """Calculate statistics for fractional temperatures."""

        result = temperature_statistics.calculate_statistics(
            [0.1, 0.2, 0.3]
        )

        self.assertAlmostEqual(
            result["mean_temperature_c"],
            0.2,
            places=10,
        )

        self.assertAlmostEqual(
            result["std_temperature_c"],
            0.1,
            places=10,
        )

    def test_non_finite_temperatures(self):
        """Reject NaN and infinite numerical values."""

        invalid_values = [
            float("nan"),
            float("inf"),
            float("-inf"),
        ]

        for value in invalid_values:
            with self.subTest(value=value):
                temperatures = [5.0, value, 3.0]

                with self.assertRaisesRegex(
                    ValueError,
                    "must be finite",
                ):
                    temperature_statistics.calculate_statistics(
                        temperatures
                    )

    def test_original_temperatures_preserved(self):
        """Ensure statistical processing preserves input values."""

        temperatures = [5.0, 3.0, 1.0]

        original = temperatures.copy()

        temperature_statistics.calculate_statistics(temperatures)

        self.assertEqual(temperatures, original)


class TestWriteStatistics(unittest.TestCase):
    """Test CSV output generation and overwrite protection."""

    def setUp(self):
        """Create an isolated output directory and sample statistics."""

        self.temp_dir = TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.temp_path = Path(self.temp_dir.name)
        self.output_file = self.temp_path / "statistics.csv"

        self.summary = {
            "observation_count": 3,
            "mean_temperature_c": 3.0,
            "min_temperature_c": 1.0,
            "max_temperature_c": 5.0,
            "std_temperature_c": 2.0,
        }

    def test_output_file_created(self):
        """Create a CSV file at the requested location."""

        self.assertFalse(self.output_file.exists())

        temperature_statistics.write_statistics(
            self.output_file,
            self.summary,
        )

        self.assertTrue(self.output_file.exists())
        self.assertTrue(self.output_file.is_file())

    def test_parent_directories_created(self):
        """Create missing parent directories automatically."""

        output_file = (
            self.temp_path
            / "processed"
            / "temperature"
            / "statistics.csv"
        )

        self.assertFalse(output_file.parent.exists())

        temperature_statistics.write_statistics(
            output_file,
            self.summary,
        )

        self.assertTrue(output_file.parent.is_dir())
        self.assertTrue(output_file.is_file())

    def test_csv_headers(self):
        """Write the expected CSV headers in the correct order."""

        temperature_statistics.write_statistics(
            self.output_file,
            self.summary,
        )

        with self.output_file.open(
            "r",
            encoding="utf-8",
            newline="",
        ) as file:
            reader = csv.reader(file)
            headers = next(reader)

        expected_headers = [
            "observation_count",
            "mean_temperature_c",
            "min_temperature_c",
            "max_temperature_c",
            "std_temperature_c",
        ]

        self.assertEqual(headers, expected_headers)

    def test_csv_record_count(self):
        """Write exactly one statistical summary record."""

        temperature_statistics.write_statistics(
            self.output_file,
            self.summary,
        )

        with self.output_file.open(
            "r",
            encoding="utf-8",
            newline="",
        ) as file:
            records = list(csv.DictReader(file))

        self.assertEqual(len(records), 1)

    def test_csv_values(self):
        """Preserve statistical values during CSV serialization."""

        temperature_statistics.write_statistics(
            self.output_file,
            self.summary,
        )

        with self.output_file.open(
            "r",
            encoding="utf-8",
            newline="",
        ) as file:
            record = next(csv.DictReader(file))

        self.assertEqual(
            int(record["observation_count"]),
            3,
        )

        self.assertAlmostEqual(
            float(record["mean_temperature_c"]),
            3.0,
        )

        self.assertAlmostEqual(
            float(record["min_temperature_c"]),
            1.0,
        )

        self.assertAlmostEqual(
            float(record["max_temperature_c"]),
            5.0,
        )

        self.assertAlmostEqual(
            float(record["std_temperature_c"]),
            2.0,
        )

    def test_existing_file_rejected(self):
        """Prevent accidental replacement of an existing CSV."""

        self.output_file.write_text(
            "Existing research results\n",
            encoding="utf-8",
        )

        with self.assertRaises(FileExistsError):
            temperature_statistics.write_statistics(
                self.output_file,
                self.summary,
            )

    def test_existing_file_preserved(self):
        """Preserve existing contents when overwriting is disabled."""

        original_content = "Original research results\n"

        self.output_file.write_text(
            original_content,
            encoding="utf-8",
        )

        with self.assertRaises(FileExistsError):
            temperature_statistics.write_statistics(
                self.output_file,
                self.summary,
            )

        saved_content = self.output_file.read_text(
            encoding="utf-8"
        )

        self.assertEqual(saved_content, original_content)

    def test_explicit_overwrite(self):
        """Replace existing contents when explicitly permitted."""

        self.output_file.write_text(
            "Old results\n",
            encoding="utf-8",
        )

        temperature_statistics.write_statistics(
            self.output_file,
            self.summary,
            overwrite=True,
        )

        with self.output_file.open(
            "r",
            encoding="utf-8",
            newline="",
        ) as file:
            records = list(csv.DictReader(file))

        self.assertEqual(len(records), 1)

        self.assertAlmostEqual(
            float(records[0]["mean_temperature_c"]),
            3.0,
        )

        self.assertNotIn(
            "Old results",
            self.output_file.read_text(encoding="utf-8"),
        )

    def test_empty_summary_rejected(self):
        """Reject empty statistical summaries."""

        with self.assertRaisesRegex(
            ValueError,
            "Statistics summary cannot be empty",
        ):
            temperature_statistics.write_statistics(
                self.output_file,
                {},
            )

        self.assertFalse(self.output_file.exists())

    def test_overwrite_is_keyword_only(self):
        """Require overwrite permission as a keyword argument."""

        with self.assertRaises(TypeError):
            temperature_statistics.write_statistics(
                self.output_file,
                self.summary,
                True,
            )

        self.assertFalse(self.output_file.exists())

    def test_original_summary_preserved(self):
        """Ensure writing does not modify the statistics dictionary."""

        original = self.summary.copy()

        temperature_statistics.write_statistics(
            self.output_file,
            self.summary,
        )

        self.assertEqual(self.summary, original)

    def test_output_file_not_empty(self):
        """Ensure the generated CSV contains data."""

        temperature_statistics.write_statistics(
            self.output_file,
            self.summary,
        )

        self.assertGreater(
            self.output_file.stat().st_size,
            0,
        )


class TestParseArguments(unittest.TestCase):
    """Test command-line argument parsing."""

    def test_valid_arguments(self):
        """Verify valid input and output arguments."""

        args = temperature_statistics.parse_arguments([
            "--input",
            "observations.csv",
            "--output",
            "statistics.csv",
        ])

        self.assertEqual(args.input, Path("observations.csv"))
        self.assertEqual(args.output, Path("statistics.csv"))

        self.assertIsInstance(args.input, Path)
        self.assertIsInstance(args.output, Path)

    def test_default_overwrite(self):
        """Verify that overwriting is disabled by default."""

        args = temperature_statistics.parse_arguments([
            "--input",
            "observations.csv",
            "--output",
            "statistics.csv",
        ])

        self.assertIs(args.overwrite, False)

    def test_explicit_overwrite(self):
        """Verify that the overwrite flag enables overwriting."""

        args = temperature_statistics.parse_arguments([
            "--input",
            "observations.csv",
            "--output",
            "statistics.csv",
            "--overwrite",
        ])

        self.assertIs(args.overwrite, True)

    def test_paths_with_spaces(self):
        """Verify that paths containing spaces are supported."""

        args = temperature_statistics.parse_arguments([
            "--input",
            "raw data/temperature observations.csv",
            "--output",
            "processed data/temperature statistics.csv",
        ])

        self.assertEqual(
            args.input,
            Path("raw data/temperature observations.csv"),
        )

        self.assertEqual(
            args.output,
            Path("processed data/temperature statistics.csv"),
        )

    def test_invalid_arguments(self):
        """Verify that invalid arguments produce exit code 2."""

        invalid_arguments = {
            "no arguments": [],
            "missing input": [
                "--output", "output.csv",
            ],
            "missing output": [
                "--input", "input.csv",
            ],
            "missing input value": [
                "--input",
                "--output", "output.csv",
            ],
            "missing output value": [
                "--input", "input.csv",
                "--output",
            ],
            "unknown argument": [
                "--input", "input.csv",
                "--output", "output.csv",
                "--unknown",
            ],
            "abbreviated argument": [
                "--inp", "input.csv",
                "--output", "output.csv",
            ],
            "overwrite with value": [
                "--input", "input.csv",
                "--output", "output.csv",
                "--overwrite", "True",
            ],
        }

        for scenario, arguments in invalid_arguments.items():
            with self.subTest(scenario=scenario):
                stderr = io.StringIO()

                with redirect_stderr(stderr):
                    with self.assertRaises(SystemExit) as caught:
                        temperature_statistics.parse_arguments(
                            arguments
                        )

                self.assertEqual(caught.exception.code, 2)
                self.assertTrue(stderr.getvalue().strip())

    def test_help(self):
        """Verify that help displays usage information."""

        for flag in ("-h", "--help"):
            with self.subTest(flag=flag):
                stdout = io.StringIO()

                with redirect_stdout(stdout):
                    with self.assertRaises(SystemExit) as caught:
                        temperature_statistics.parse_arguments(
                            [flag]
                        )

                self.assertEqual(caught.exception.code, 0)

                help_text = stdout.getvalue()

                self.assertIn("--input", help_text)
                self.assertIn("--output", help_text)
                self.assertIn("--overwrite", help_text)


class TestProcessingPipeline(unittest.TestCase):
    """Test the complete temperature processing workflow."""

    def setUp(self):
        """Create isolated input and output paths."""

        self.temp_dir = TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.temp_path = Path(self.temp_dir.name)

        self.input_file = self.temp_path / "observations.csv"
        self.output_file = self.temp_path / "statistics.csv"

        self.input_file.write_text(
            "station,temperature_c\n"
            "Langtang,5\n"
            "Kyanjin,3\n"
            "Yala,1\n",
            encoding="utf-8",
        )

    def run_pipeline(
        self,
        input_file: Path,
        output_file: Path,
        *,
        overwrite: bool = False,
    ) -> tuple[int, str, str]:
        """Run the pipeline and capture its output."""

        arguments = [
            "--input",
            str(input_file),
            "--output",
            str(output_file),
        ]

        if overwrite:
            arguments.append("--overwrite")

        stdout = io.StringIO()
        stderr = io.StringIO()

        with redirect_stdout(stdout), redirect_stderr(stderr):
            exit_code = temperature_statistics.main(arguments)

        return (
            exit_code,
            stdout.getvalue(),
            stderr.getvalue(),
        )

    def test_successful_processing(self):
        """Verify the complete processing workflow."""

        stdout = io.StringIO()
        stderr = io.StringIO()

        with redirect_stdout(stdout), redirect_stderr(stderr):
            exit_code = temperature_statistics.main([
                "--input",
                str(self.input_file),
                "--output",
                str(self.output_file),
            ])

        self.assertEqual(exit_code, 0)
        self.assertEqual(stderr.getvalue(), "")

        self.assertTrue(self.output_file.is_file())

        with self.output_file.open(
            "r",
            encoding="utf-8",
            newline="",
        ) as file:
            reader = csv.DictReader(file)
            rows = list(reader)

        self.assertEqual(len(rows), 1)

        result = rows[0]

        self.assertEqual(
            int(result["observation_count"]),
            3,
        )

        self.assertAlmostEqual(
            float(result["mean_temperature_c"]),
            3.0,
        )

        self.assertAlmostEqual(
            float(result["min_temperature_c"]),
            1.0,
        )

        self.assertAlmostEqual(
            float(result["max_temperature_c"]),
            5.0,
        )

        self.assertAlmostEqual(
            float(result["std_temperature_c"]),
            2.0,
        )

        self.assertIn(
            "Temperature processing completed successfully.",
            stdout.getvalue(),
        )

    def test_missing_input_file(self):
        """Reject a nonexistent input file."""

        missing_file = self.temp_path / "missing.csv"

        exit_code, _, stderr = self.run_pipeline(
            missing_file,
            self.output_file,
        )

        self.assertEqual(exit_code, 1)
        self.assertIn("Input file does not exist", stderr)
        self.assertFalse(self.output_file.exists())

    def test_invalid_temperature(self):
        """Reject invalid temperatures without creating output."""

        self.input_file.write_text(
            "station,temperature_c\n"
            "Langtang,5\n"
            "Kyanjin,invalid\n"
            "Yala,1\n",
            encoding="utf-8",
        )

        exit_code, _, stderr = self.run_pipeline(
            self.input_file,
            self.output_file,
        )

        self.assertEqual(exit_code, 1)
        self.assertIn("invalid temperature", stderr.lower())
        self.assertFalse(self.output_file.exists())

    def test_identical_input_and_output(self):
        """Prevent the pipeline from overwriting raw data."""

        original_data = self.input_file.read_bytes()

        exit_code, _, stderr = self.run_pipeline(
            self.input_file,
            self.input_file,
            overwrite=True,
        )

        self.assertEqual(exit_code, 1)
        self.assertIn("different files", stderr)
        self.assertEqual(
            self.input_file.read_bytes(),
            original_data,
        )

    def test_existing_output_without_overwrite(self):
        """Preserve existing output when overwrite is disabled."""

        original_output = b"Existing research results\n"

        self.output_file.write_bytes(original_output)

        exit_code, _, stderr = self.run_pipeline(
            self.input_file,
            self.output_file,
        )

        self.assertEqual(exit_code, 1)
        self.assertTrue(stderr.strip())

        self.assertEqual(
            self.output_file.read_bytes(),
            original_output,
        )

    def test_existing_output_with_overwrite(self):
        """Replace existing output when explicitly requested."""

        self.output_file.write_text(
            "Previous results\n",
            encoding="utf-8",
        )

        exit_code, _, stderr = self.run_pipeline(
            self.input_file,
            self.output_file,
            overwrite=True,
        )

        self.assertEqual(exit_code, 0)
        self.assertEqual(stderr, "")

        with self.output_file.open(
            "r",
            encoding="utf-8",
            newline="",
        ) as file:
            rows = list(csv.DictReader(file))

        self.assertEqual(len(rows), 1)

        self.assertEqual(
            int(rows[0]["observation_count"]),
            3,
        )

        self.assertAlmostEqual(
            float(rows[0]["mean_temperature_c"]),
            3.0,
        )

    def test_raw_data_preserved(self):
        """Ensure successful processing preserves original data."""

        original_data = self.input_file.read_bytes()

        exit_code, _, stderr = self.run_pipeline(
            self.input_file,
            self.output_file,
        )

        self.assertEqual(exit_code, 0)
        self.assertEqual(stderr, "")
        self.assertTrue(self.output_file.is_file())

        self.assertEqual(
            self.input_file.read_bytes(),
            original_data,
        )

class TestCommandLineInterface(unittest.TestCase):
    """Test the script through independent Python processes."""

    def setUp(self):
        """Create an isolated working directory."""

        self.temp_dir = TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.temp_path = Path(self.temp_dir.name)

        self.input_file = self.temp_path / "observations.csv"
        self.output_file = self.temp_path / "statistics.csv"

        self.input_file.write_text(
            "station,temperature_c\n"
            "Langtang,5\n"
            "Kyanjin,3\n"
            "Yala,1\n",
            encoding="utf-8",
        )

    def run_cli(
        self,
        *arguments: str,
    ) -> subprocess.CompletedProcess[str]:
        """Execute the processing script in a separate process."""

        return subprocess.run(
            [
                sys.executable,
                str(SCRIPT_PATH),
                *arguments,
            ],
            cwd=self.temp_path,
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )

    def test_help_command(self):
        """Verify that the help command succeeds."""

        result = self.run_cli("--help")

        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stderr, "")

        self.assertIn("--input", result.stdout)
        self.assertIn("--output", result.stdout)
        self.assertIn("--overwrite", result.stdout)

    def test_missing_arguments(self):
        """Verify that missing arguments produce exit code 2."""

        result = self.run_cli()

        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")

        self.assertIn("--input", result.stderr)
        self.assertIn("--output", result.stderr)

        self.assertFalse(self.output_file.exists())

    def test_missing_input_file(self):
        """Verify that a missing input file produces exit code 1."""

        result = self.run_cli(
            "--input",
            "missing.csv",
            "--output",
            self.output_file.name,
        )

        self.assertEqual(result.returncode, 1)

        self.assertIn(
            "Input file does not exist",
            result.stderr,
        )

        self.assertFalse(self.output_file.exists())

    def test_successful_execution(self):
        """Verify successful processing through the CLI."""

        original_data = self.input_file.read_bytes()

        result = self.run_cli(
            "--input",
            self.input_file.name,
            "--output",
            self.output_file.name,
        )

        self.assertEqual(
            result.returncode,
            0,
            msg=result.stderr,
        )

        self.assertEqual(result.stderr, "")

        self.assertIn(
            "Temperature processing completed successfully.",
            result.stdout,
        )

        self.assertTrue(self.output_file.is_file())

        with self.output_file.open(
            "r",
            encoding="utf-8",
            newline="",
        ) as file:
            rows = list(csv.DictReader(file))

        self.assertEqual(len(rows), 1)

        summary = rows[0]

        self.assertEqual(
            int(summary["observation_count"]),
            3,
        )

        self.assertAlmostEqual(
            float(summary["mean_temperature_c"]),
            3.0,
        )

        self.assertAlmostEqual(
            float(summary["std_temperature_c"]),
            2.0,
        )

        self.assertEqual(
            self.input_file.read_bytes(),
            original_data,
        )

    def test_existing_output_without_overwrite(self):
        """Preserve existing output when overwrite is disabled."""

        original_output = b"Existing research results\n"

        self.output_file.write_bytes(original_output)

        result = self.run_cli(
            "--input",
            self.input_file.name,
            "--output",
            self.output_file.name,
        )

        self.assertEqual(result.returncode, 1)
        self.assertTrue(result.stderr.strip())

        self.assertEqual(
            self.output_file.read_bytes(),
            original_output,
        )

    def test_existing_output_with_overwrite(self):
        """Replace existing output when explicitly requested."""

        self.output_file.write_text(
            "Previous research results\n",
            encoding="utf-8",
        )

        result = self.run_cli(
            "--input",
            self.input_file.name,
            "--output",
            self.output_file.name,
            "--overwrite",
        )

        self.assertEqual(
            result.returncode,
            0,
            msg=result.stderr,
        )

        self.assertEqual(result.stderr, "")

        with self.output_file.open(
            "r",
            encoding="utf-8",
            newline="",
        ) as file:
            rows = list(csv.DictReader(file))

        self.assertEqual(len(rows), 1)

        self.assertEqual(
            int(rows[0]["observation_count"]),
            3,
        )

        self.assertAlmostEqual(
            float(rows[0]["mean_temperature_c"]),
            3.0,
        )

    def test_identical_input_and_output(self):
        """Protect raw observations even with overwrite enabled."""

        original_data = self.input_file.read_bytes()

        result = self.run_cli(
            "--input",
            self.input_file.name,
            "--output",
            self.input_file.name,
            "--overwrite",
        )

        self.assertEqual(result.returncode, 1)

        self.assertIn(
            "different files",
            result.stderr,
        )

        self.assertEqual(
            self.input_file.read_bytes(),
            original_data,
        )

    def test_invalid_temperature(self):
        """Reject invalid temperature observations."""

        self.input_file.write_text(
            "station,temperature_c\n"
            "Langtang,5\n"
            "Kyanjin,invalid\n"
            "Yala,1\n",
            encoding="utf-8",
        )

        result = self.run_cli(
            "--input",
            self.input_file.name,
            "--output",
            self.output_file.name,
        )

        self.assertEqual(result.returncode, 1)

        self.assertIn(
            "invalid temperature",
            result.stderr.lower(),
        )

        self.assertFalse(self.output_file.exists())

    def test_paths_with_spaces(self):
        """Support input and output paths containing spaces."""

        input_file = self.temp_path / "temperature observations.csv"
        output_file = self.temp_path / "temperature statistics.csv"

        input_file.write_bytes(
            self.input_file.read_bytes()
        )

        result = self.run_cli(
            "--input",
            input_file.name,
            "--output",
            output_file.name,
        )

        self.assertEqual(
            result.returncode,
            0,
            msg=result.stderr,
        )

        self.assertEqual(result.stderr, "")
        self.assertTrue(output_file.is_file())

        with output_file.open(
            "r",
            encoding="utf-8",
            newline="",
        ) as file:
            rows = list(csv.DictReader(file))

        self.assertEqual(len(rows), 1)

        self.assertEqual(
            int(rows[0]["observation_count"]),
            3,
        )

    def test_invalid_input_preserves_existing_output(self):
        """Preserve previous results when validation fails."""

        original_output = b"Previously validated results\n"

        self.output_file.write_bytes(original_output)

        self.input_file.write_text(
            "station,temperature_c\n"
            "Langtang,5\n"
            "Kyanjin,NaN\n"
            "Yala,1\n",
            encoding="utf-8",
        )

        result = self.run_cli(
            "--input",
            self.input_file.name,
            "--output",
            self.output_file.name,
            "--overwrite",
        )

        self.assertEqual(result.returncode, 1)
        self.assertIn("finite", result.stderr.lower())

        self.assertEqual(
            self.output_file.read_bytes(),
            original_output,
        )
