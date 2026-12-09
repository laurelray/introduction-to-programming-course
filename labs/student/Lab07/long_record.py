<<<<<<< HEAD

"""Lab07: Read, compare, plot and export GNSS positions."""

from pathlib import Path
import pandas as pd

from station_offset import (
    plot_time_series,
    estimate_offset,
    EVENT_DATE,
    BEFORE_DATE,
    AFTER_DATE,
)

# Project folders
LAB_DIR = Path(__file__).resolve().parent
DATA_DIR = LAB_DIR / "data"
RESULTS_DIR = LAB_DIR / "results"

# Input files
TENV3_FILE = DATA_DIR / "POMM.NA.tenv3.txt"
CLASS_CSV = DATA_DIR / "POMM.csv"

# Reference and zoom dates
REFERENCE_DATE = "2004-09-27"
START_ZOOM = "2004-07-01"
END_ZOOM = "2006-12-31"

# Fixed-width column positions from POMM.NA.tenv3.txt
COLSPECS = [
    (0, 4), (5, 12), (13, 22), (23, 28),
    (29, 33), (34, 35), (36, 42),
    (45, 49), (51, 59), (62, 69), (71, 79),
    (82, 85), (87, 95), (97, 103),
    (104, 112), (113, 121), (122, 130),
    (132, 140), (141, 150), (151, 160),
    (162, 175), (176, 191), (194, 203)
]

FIELD_NAMES = [
    "site",
    "YYMMMDD",
    "decimal_year",
    "mjd",
    "week",
    "day",
    "reflon",
    "east_integer",
    "east_fraction",
    "north_integer",
    "north_fraction",
    "up_integer",
    "up_fraction",
    "antenna",
    "sig_e",
    "sig_n",
    "sig_u",
    "corr_en",
    "corr_eu",
    "corr_nu",
    "latitude",
    "longitude",
    "height",
]


def read_tenv3(path):
    """Read daily solutions from the fixed-width GNSS file."""

    daily = pd.read_fwf(
        path,
        colspecs=COLSPECS,
        names=FIELD_NAMES,
        skiprows=1
    )

    daily["date"] = pd.to_datetime(
        daily["mjd"],
        unit="D",
        origin="1858-11-17"
    )

    daily = daily.sort_values("date").reset_index(drop=True)

    return daily


def relative_positions(daily):
    """Calculate positions in mm relative to the reference date."""

    daily = daily.copy()

    # Build full east and north positions in metres
    daily["east_m"] = (
        daily["east_integer"] + daily["east_fraction"]
    )

    daily["north_m"] = (
        daily["north_integer"] + daily["north_fraction"]
    )

    # Find the reference date
    reference_day = pd.Timestamp(REFERENCE_DATE)

    reference = daily.loc[daily["date"] == reference_day]

    if len(reference) != 1:
        raise ValueError(
            f"Expected exactly one reference row, found {len(reference)}"
        )

    reference = reference.iloc[0]

    # Calculate positions relative to reference, in millimetres
    daily["east_mm"] = (
        daily["east_m"] - reference["east_m"]
    ) * 1000

    daily["north_mm"] = (
        daily["north_m"] - reference["north_m"]
    ) * 1000

    # Check reference position
    print("\nD2 - REFERENCE POSITION")
    print("Reference date:", REFERENCE_DATE)
    print(
        "Reference east:",
        daily.loc[daily["date"] == reference_day, "east_mm"].iloc[0]
    )
    print(
        "Reference north:",
        daily.loc[daily["date"] == reference_day, "north_mm"].iloc[0]
    )

    return daily[["date", "east_mm", "north_mm"]]


def standardise_class_csv(path):
    """Read the class CSV and convert its positions to mm relative to the reference."""

    data = pd.read_csv(path)

    data["date"] = pd.to_datetime(data["date"])

    # Check that the required dates exist
    required_dates = [
        pd.Timestamp(BEFORE_DATE),
        pd.Timestamp(AFTER_DATE)
    ]

    for date in required_dates:
        if date not in data["date"].values:
            raise ValueError(f"Date {date.date()} missing from Class CSV")

    # Convert absolute positions in metres to relative positions in mm
    reference = data.loc[
        data["date"] == pd.Timestamp(REFERENCE_DATE)
    ]

    if len(reference) != 1:
        raise ValueError("Reference date missing or duplicated in Class CSV")

    reference = reference.iloc[0]

    data["east_mm"] = (data["east_m"] - reference["east_m"]) * 1000
    data["north_mm"] = (data["north_m"] - reference["north_m"]) * 1000

    return data[["date", "east_mm", "north_mm"]]


def print_offset(label, positions):
    """Calculate and print the earthquake offset."""

    result = estimate_offset(
        positions,
        BEFORE_DATE,
        AFTER_DATE
    )

    print(f"\n{label}")
    print(f"East change: {result['delta_east_mm']:+.3f} mm")
    print(f"North change: {result['delta_north_mm']:+.3f} mm")

    return result


def main():

    # D1: Read the full GNSS file
    print("Reading:", TENV3_FILE)

    daily = read_tenv3(TENV3_FILE)

    print("\nD1 - DATE RANGE")
    print("First date:", daily["date"].min())
    print("Last date:", daily["date"].max())
    print("Number of observations:", len(daily))

    # Check a text field against the original file
    print("\nD1 - TEXT FIELD CHECK")
    print("First site in DataFrame:", daily["site"].iloc[0])
    print("Unique site values:", daily["site"].unique())

    print("\nFirst parsed row:")
    print(daily.head(1).to_string(index=False))

    # D2: Calculate positions relative to the reference date
    positions = relative_positions(daily)

    # D3: Create results folder
    RESULTS_DIR.mkdir(exist_ok=True)

    # D3: Plot full record
    full_path = RESULTS_DIR / "POMM_full.png"

    plot_time_series(
        positions,
        "POMM",
        EVENT_DATE,
        full_path,
        reference_date=REFERENCE_DATE
    )

    print("\nD3 - PLOTS")
    print("Saved full record plots.")

    # D3: Select zoom period
    start = pd.Timestamp(START_ZOOM)
    end = pd.Timestamp(END_ZOOM)

    zoom = positions.loc[
        positions["date"].between(start, end)
    ].copy()

    zoom_path = RESULTS_DIR / "POMM_zoom.png"

    plot_time_series(
        zoom,
        "POMM",
        EVENT_DATE,
        zoom_path,
        reference_date=REFERENCE_DATE
    )

    print("Saved zoom plots.")

    # D4: Export zoom CSV
    csv_path = RESULTS_DIR / "POMM_zoom.csv"

    zoom.to_csv(csv_path, index=False)

    print("\nD4 - CSV EXPORT")
    print("Saved:", csv_path)
    print("CSV header:", list(zoom.columns))
    print("First date:", zoom["date"].min())
    print("Last date:", zoom["date"].max())

    # Read the exported CSV back in
    imported = pd.read_csv(
        csv_path,
        parse_dates=["date"]
    )

    # D4: Calculate offset from full NGL download
    full_result = print_offset(
        "Full NGL download",
        imported
    )

    # Show comparison rows
    print("\nFull NGL comparison rows:")
    print(
        imported.loc[
            imported["date"].isin([
                pd.Timestamp(BEFORE_DATE),
                pd.Timestamp(AFTER_DATE)
            ])
        ].to_string(index=False)
    )

    # Compare with Class CSV
    if CLASS_CSV.exists():

        class_positions = standardise_class_csv(CLASS_CSV)

        class_result = print_offset(
            "Class CSV",
            class_positions
        )

        print("\nD4 - COMPARISON BETWEEN DATASETS")
        print(
            f"East difference: "
            f"{abs(class_result['delta_east_mm'] - full_result['delta_east_mm']):.3f} mm"
        )
        print(
            f"North difference: "
            f"{abs(class_result['delta_north_mm'] - full_result['delta_north_mm']):.3f} mm"
        )

    else:
        print("\nClass CSV not found:", CLASS_CSV)
=======
"""Read the full Nevada Geodetic Laboratory daily position file for POMM."""

import pandas as pd

from station_offset import AFTER_DATE, BEFORE_DATE, EVENT_DATE, LAB_DIR
from station_offset import estimate_offset, plot_time_series


INPUT_PATH = LAB_DIR / "data" / "POMM.NA.tenv3"
RESULTS_DIR = LAB_DIR / "results"
REFERENCE_DATE = "2004-09-27"
ZOOM_START = "2004-07-01"
ZOOM_END = "2006-12-31"

# These are the character slices in the POMM tenv3 data lines.
# A slice such as (23, 28) includes character 23 and stops before 28.
COLSPECS = [(0, 4), (23, 28), (36, 42), (43, 49), (50, 59), (60, 69), (70, 79)]
FIELD_NAMES = ["station_id", "mjd", "reference_lon", "east_base_m", "east_part_m",
               "north_base_m", "north_part_m"]


def read_tenv3(input_path):
    """Read the selected fields and add a calendar date column."""
    # D1. Read the file with pd.read_fwf. look up read_fwf options colspecs, names, and use skiprows=1
    # Add date and sort by that column. use pandas .to_datetime on the "mjd" FIELD_NAMES, and use
    # options unit="D", origin="1858-11-17"
    return pd.DataFrame()


def relative_positions(daily, reference_date):
    """Return date, east_mm, and north_mm relative to the chosen day."""
    positions = daily.copy()
    # D2. Add the integer and fractional parts for each component (positions["east_base_m"] and positions["east_part_m"]).


    # Select the reference row (reference = positions.loc[] on pd.Timestamp(reference_date)). 


    # Subtract its position and convert to millimeters.
    reference_row = reference.iloc[0]
    positions["east_mm"] = 
    positions["north_mm"] = 
    return positions[["date", "east_mm", "north_mm"]]


def main():
    if not INPUT_PATH.is_file():
        raise SystemExit("Save the full POMM.NA.tenv3 download in data/ first.")

    daily = read_tenv3(INPUT_PATH)
    if daily.empty:
        print("Complete D1 to read the daily solutions.")
        return
    print(f"Read {len(daily)} daily solutions.")
    print(daily.head(3).to_string(index=False))
    print(f"Full record: {daily['date'].min():%Y-%m-%d} to {daily['date'].max():%Y-%m-%d}")

    positions = relative_positions(daily, REFERENCE_DATE)
    if positions.empty:
        print("Complete D2 to calculate positions relative to the reference day.")
        return

    RESULTS_DIR.mkdir(exist_ok=True)
    plot_time_series(
        positions, "POMM", EVENT_DATE, RESULTS_DIR / "POMM_full.png",
        reference_date=REFERENCE_DATE,
    )

    # D3. Select the dates using pd.Timestamp() from ZOOM_START through ZOOM_END.
    # fill in the [] below. use .between() on your pd.Timestamp() start and end points
    zoom = positions.loc[] 
    if zoom.empty:
        print("Complete D3 to plot the earthquake window.")
        return
    plot_time_series(
        zoom, "POMM", EVENT_DATE, RESULTS_DIR / "POMM_zoom.png",
        reference_date=REFERENCE_DATE,
    )

    # D4. Write the zoom table to results/POMM_zoom.csv without its index.

    
    # Reuse estimate_offset with BEFORE_DATE and AFTER_DATE and print the two values.
>>>>>>> 997703156fdf6e3dcfa029e69edbf3f2d6bd4226


if __name__ == "__main__":
    main()
