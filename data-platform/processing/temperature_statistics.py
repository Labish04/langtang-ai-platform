"""Calculate descriptive statistics for temperature observations."""

import argparse
import csv
import math
import statistics
import sys
from collections import Counter
from pathlib import Path


REQUIRED_COLUMNS = frozenset({"station", "temperature_c"})


def read_observations(input_path: Path) -> list[dict[str, str]]:
    """Read CSV observations after validating the file structure."""

    with input_path.open(
        "r",
        encoding="utf-8-sig",
        newline="",
    ) as file:
        reader = csv.DictReader(file, strict=True)

        headers = reader.fieldnames

        if not headers:
            raise ValueError(
                "CSV file is empty or missing headers."
            )

        headers = [header.strip() for header in headers]

        if any(not header for header in headers):
            raise ValueError(
                "CSV contains empty column names."
            )

        header_counts = Counter(headers)

        duplicates = [
            name
            for name, count in header_counts.items()
            if count > 1
        ]

        if duplicates:
            raise ValueError(
                f"Duplicate CSV columns: {duplicates}"
            )

        missing_columns = REQUIRED_COLUMNS - set(headers)

        if missing_columns:
            raise ValueError(
                f"Missing required CSV columns: "
                f"{sorted(missing_columns)}"
            )

        reader.fieldnames = headers

        observations = []

        for row in reader:
            if None in row:
                raise ValueError(
                    f"CSV line {reader.line_num}: unexpected extra fields."
                )

            if any(value is None for value in row.values()):
                raise ValueError(
                    f"CSV line {reader.line_num}: missing fields."
                )

            observations.append(row)

    return observations


def validate_observations(
    observations: list[dict[str, str]],
) -> list[float]:
    """Validate observations and return numerical temperatures."""

    if not observations:
        raise ValueError("Dataset contains no observations.")

    temperatures = []

    for row_number, row in enumerate(observations, start=2):
        missing_columns = REQUIRED_COLUMNS - row.keys()

        if missing_columns:
            raise ValueError(
                f"CSV row {row_number}: missing required columns "
                f"{sorted(missing_columns)}"
            )

        if None in row:
            raise ValueError(
                f"CSV row {row_number}: unexpected extra fields."
            )

        station = row["station"]

        if station is None or not station.strip():
            raise ValueError(
                f"CSV row {row_number}: missing station name."
            )

        raw_temperature = row["temperature_c"]

        if raw_temperature is None or not raw_temperature.strip():
            raise ValueError(
                f"CSV row {row_number}: missing temperature."
            )

        try:
            temperature = float(raw_temperature)
        except ValueError as exc:
            raise ValueError(
                f"CSV row {row_number}: invalid temperature "
                f"{raw_temperature!r}."
            ) from exc

        if not math.isfinite(temperature):
            raise ValueError(
                f"CSV row {row_number}: temperature must be finite."
            )

        temperatures.append(temperature)

    return temperatures


def calculate_statistics(
    temperatures: list[float],
) -> dict[str, int | float]:
    """Calculate descriptive statistics for validated temperatures."""

    if len(temperatures) < 2:
        raise ValueError(
            "At least two temperature observations are required "
            "to calculate sample standard deviation."
        )

    if not all(math.isfinite(value) for value in temperatures):
        raise ValueError(
            "All temperature observations must be finite."
        )

    return {
        "observation_count": len(temperatures),
        "mean_temperature_c": statistics.mean(temperatures),
        "min_temperature_c": min(temperatures),
        "max_temperature_c": max(temperatures),
        "std_temperature_c": statistics.stdev(temperatures),
    }

def write_statistics(
    output_path: Path,
    summary: dict[str, int | float],
    *,
    overwrite: bool = False,
) -> None:
    """Write calculated temperature statistics to a CSV file."""

    if not summary:
        raise ValueError("Statistics summary cannot be empty.")

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    mode = "w" if overwrite else "x"

    with output_path.open(
        mode,
        encoding="utf-8",
        newline="",
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(summary.keys()),
        )

        writer.writeheader()
        writer.writerow(summary)

def parse_arguments(
    argv: list[str] | None = None,
) -> argparse.Namespace:
    """Parse command-line arguments for temperature processing."""

    parser = argparse.ArgumentParser(
        description=(
            "Calculate descriptive statistics for "
            "temperature observations."
        ),
        allow_abbrev=False,
    )

    parser.add_argument(
        "--input",
        type=Path,
        required=True,
        help="Path to the input temperature observations CSV file.",
    )

    parser.add_argument(
        "--output",
        type=Path,
        required=True,
        help="Path to the output statistics CSV file.",
    )

    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Allow replacement of an existing output file.",
    )

    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Run the complete temperature processing workflow."""

    args = parse_arguments(argv)

    try:
        input_path = args.input
        output_path = args.output

        if not input_path.is_file():
            raise FileNotFoundError(
                f"Input file does not exist or is not a file: "
                f"{input_path}"
            )

        if (
            input_path.resolve() == output_path.resolve()
            or (
                output_path.exists()
                and input_path.samefile(output_path)
            )
        ):
            raise ValueError(
                "Input and output paths must refer to different files."
            )

        print("Langtang AI Platform")
        print(f"Reading observations from: {input_path}")

        observations = read_observations(input_path)

        print(f"Observations loaded: {len(observations)}")

        temperatures = validate_observations(observations)

        print("Observation validation successful.")

        summary = calculate_statistics(temperatures)

        print("Statistical calculations completed.")

        write_statistics(
            output_path,
            summary,
            overwrite=args.overwrite,
        )

        print(f"Statistics saved to: {output_path}")
        print("Temperature processing completed successfully.")

        return 0

    except (OSError, ValueError, csv.Error) as exc:
        print(f"Error: {exc}", file=sys.stderr)

        return 1


if __name__ == "__main__":
    raise SystemExit(main())
