"""Put the Parkfield station offsets on a map."""

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

#A0. Import the two functions from station_offset.py that you will use.
from station_offset import estimate_offset, read_positions

LAB_DIR = Path(__file__).resolve().parent
DATA_DIR = LAB_DIR / "data"
RESULTS_DIR = LAB_DIR / "results"
BEFORE_DATE = "2004-09-27"
AFTER_DATE = "2004-09-29"
OFFSET_COLUMNS = ["station_id", "status", "delta_east_mm", "delta_north_mm"]


def parse_args():
    """Read options from the command line."""
    parser = argparse.ArgumentParser(description="Map Parkfield GNSS station offsets.")
    parser.add_argument(
        "--show-saf", action="store_true",
        help="Add the San Andreas Fault trace.",
    )
    parser.add_argument(
        "--output-dir", type=Path, default=RESULTS_DIR,
        help="Folder for the CSV and map (default: results/).",
    )

    # E. Add the two date options and check their order.
    return parser.parse_args()


def summarize_stations(position_files, before_date, after_date):
    """Return one offset record per station file."""
    rows = []

    # A. Loop over position_files. Read each file and estimate its offset.
    # Use the file stem as station_id and append one dictionary per file.
    for each_path in position_files:
         positions = read_positions(each_path)
         offset = estimate_offset(positions, before_date, after_date)
         row = {"station_id" : each_path.stem}
         if offset is None:
             row["status"] = "comparison_unavailable"
         else:
             row["status"] = "ok"
             row.update(offset)
         rows.append(row)

    return pd.DataFrame(rows, columns=OFFSET_COLUMNS)


def draw_fault(saf_path):
    """Add the San Andreas Fault traces to the current figure."""
    # D. Read the trace CSV and plot each segment in vertex order.
    raise NotImplementedError("Complete draw_fault in Part D before using --show-saf.")


def draw_map(map_rows, output_path, before_date, after_date, saf_path=None):
    """Draw the station locations and the usable horizontal offsets."""
    vectors = map_rows.loc[map_rows["status"] == "ok"]
    unavailable = map_rows.loc[map_rows["status"] == "comparison unavailable"]

    plt.figure(figsize=(10.5, 7.2), layout="constrained")
    if saf_path is not None:
        draw_fault(saf_path)

    plt.scatter(vectors["east_km"], vectors["north_km"], s=23, color="#146782", zorder=4)
    if not unavailable.empty:
        plt.scatter(
            unavailable["east_km"], unavailable["north_km"], s=44,
            facecolors="white", edgecolors="#56606b", label="Offset unavailable", zorder=5,
        )
    plt.scatter(8.467, -9.118, marker="*", s=155, color="#842d5b", label="Epicenter", zorder=4)

    arrows = None
    if not vectors.empty:
        # C. Replace pass with a plt.quiver call and assign its result to arrows.
        arrows = plt.quiver(vectors["east_km"], vectors["north_km"], vectors["delta_east_mm"], vectors["delta_north_mm"], angles="xy", scale=1.6, width=0.004)
    if arrows is not None:
        plt.quiverkey(arrows, 0.13, 0.785, 50, "50 mm", labelpos="E", coordinates="axes")

    # Move a few labels away from their arrows or the fault trace.
    label_offsets = {
        "CARH": (14, 8), "HOGS": (0, -13), "LAND": (0, -13),
        "MASW": (0, -13), "MIDA": (17, 10), "POMM": (-20, 18), "RNCH": (0, -13),
    }
    for station in map_rows.itertuples(index=False):
        plt.annotate(
            station.station_id, (station.east_km, station.north_km),
            label_offsets.get(station.station_id, (0, 7)), textcoords="offset points", ha="center", fontsize=8.5,
        )

    plt.gca().set_aspect("equal")
    plt.xlim(-29.5, 14)
    plt.ylim(-14.6, 13.5)
    plt.xlabel("East of map origin (km)")
    plt.ylabel("North of map origin (km)")
    title = f"Parkfield GNSS displacement estimates\n{before_date} to {after_date}"
    if saf_path is not None:
        title += " · Gray lines show the San Andreas Fault"
    plt.title(title, pad=10)
    plt.legend(loc="upper left", frameon=False)
    plt.savefig(output_path, dpi=170, bbox_inches="tight", pad_inches=0.18)
    plt.close()


def main():
    args = parse_args()
    # E. Use the two parsed dates once you have added the date options.
    before_date = BEFORE_DATE
    after_date = AFTER_DATE

    position_files = sorted((DATA_DIR / "positions").glob("*.csv"))
    if not position_files:
        raise FileNotFoundError("No station CSVs found in data/positions/.")
    print(f"Found {len(position_files)} station files.")

    print(f"Comparing {before_date} to {after_date}.")
    offsets = summarize_stations(position_files, before_date, after_date)
    if offsets.empty:
        print("Complete A to estimate offsets for the network.")
        return
    print(offsets.round(3).to_string(index=False))

    # B1. Read data/stations.csv into locations with pandas.
    locations = pd.read_csv(DATA_DIR / "stations.csv")
    # B2. Merge offsets and locations using the station_id column.
    #offsets.merge(locations, on="station_id", how="left", validate="one_to_one")
    map_rows = offsets.merge(locations, on="station_id", how="left", validate="one_to_one")
    if map_rows is None:
        print("Complete B to attach station locations.")
        return

    missing = map_rows.loc[map_rows[["east_km", "north_km"]].isna().any(axis=1), "station_id"]
    if not missing.empty:
        raise ValueError(f"Missing map coordinates for {', '.join(missing)}")

    output_dir = args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    saf_path = DATA_DIR / "saf_trace.csv" if args.show_saf else None
    map_name = "parkfield_vectors_saf.png" if args.show_saf else "parkfield_vectors.png"
    draw_map(map_rows, output_dir / map_name, before_date, after_date, saf_path)
    map_rows.to_csv(output_dir / "parkfield_offsets.csv", index=False, float_format="%.6f")
    print(f"Wrote the station table and {map_name} to {output_dir.resolve()}.")


if __name__ == "__main__":
    main()
