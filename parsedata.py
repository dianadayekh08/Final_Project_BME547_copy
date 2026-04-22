import logging
import math


logging.basicConfig(
        filename="analysis.log",
        level=logging.INFO
    )


def parse_file(filename):
    """Parse an input file containing seven numeric readings per line.

    Lines with missing values, non-numeric values, or NaN values
    are logged as errors and skipped.
    An info log entry is also created indicating the start of data analysis
    and the name of the input file.

    Args:
        filename: Name of the input file to parse.

    Returns:
        A list of valid rows, each row is a list of 7 floats.
    """

    logging.info(f"Starting data parsing for file: {filename}")

    data = []

    with open(filename, "r") as file:
        for line_number, line in enumerate(file, start=1):

            if line_number == 1:
                continue  # skip header line

            values = [v.strip() for v in line.strip().split(",")]

            if len(values) != 7:
                logging.error(
                    f"Line {line_number}: Incorrect number of values"
                )
                continue

            try:
                numbers = [float(v) for v in values]

                if any(math.isnan(num) for num in numbers):
                    logging.error(
                        f"Line {line_number}: Contains NaN value"
                    )
                    continue

            except ValueError:
                logging.error(
                    f"Line {line_number}: Contains non-numeric value"
                )
                continue

            data.append(numbers)

    return data
