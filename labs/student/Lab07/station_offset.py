"""Plot daily GNSS positions and estimate a horizontal offset for one station."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


LAB_DIR = Path(__file__).resolve().parent
EVENT_DATE = "2004-09-28"
BEFORE_DATE = "2004-09-27"
AFTER_DATE = "2004-09-29"


def read_positions(input_path):
    """Read and sort daily positions from the supplied CSV."""
    positions = pd.read_csv(input_path, parse_dates=["date"])
    positions = positions.sort_values("date")

    # A. Add east_mm and north_mm by converting the two position columns.
    positions["east_mm"] = positions["east_m"]*1000
    positions["north_mm"] = positions["north_m"]*1000
    return positions


def plot_time_series(positions, station_id, event_date, output_path, reference_date=None):
    """Save an east figure and a north figure as separate files."""
    event_day = pd.Timestamp(event_date)
    title = f"{station_id} daily GNSS positions"
    if reference_date is not None:
        title += f"\nRelative to {reference_date} in the North America plate fixed frame"

    # East figure
    plt.figure(figsize=(9, 4.5), layout="constrained")
    # B1. Use plt.plot to plot east position in mm against date.
    plt.plot(positions["date"],positions["east_mm"],marker = 'o', linestyle = "none")
    plt.axvline(event_day, color="0.35", linestyle="--")
    plt.xlabel("Date")
    plt.ylabel("East position (mm)")
    plt.title(title)
    plt.savefig(output_path.with_stem(f"{output_path.stem}_east"), dpi=160)
    plt.close()

    # North figure
    plt.figure(figsize=(9, 4.5), layout="constrained")
    # B2. Use plt.plot to plot north position in mm against date.
    plt.plot(positions["date"], positions["north_mm"], marker='o', linestyle="none")
    plt.axvline(event_day, color="0.35", linestyle="--")
    plt.xlabel("Date")
    plt.ylabel("North position (mm)")
    plt.title(title)
    plt.savefig(output_path.with_stem(f"{output_path.stem}_north"), dpi=160)
    plt.close()


def estimate_offset(positions, before_date, after_date):
    """Return the signed offset components in mm, or None without a comparison."""
    # C1. Use the date column to select the before and after rows.
    before_day = pd.Timestamp(before_date)
    after_day = pd.Timestamp(after_date)
    before = positions.loc[positions["date"] == before_day]
    after = positions.loc[positions["date"] == after_day]
    # C2. Check that each selection contains exactly one row.
    # C3. Return a dictionary with delta_east_mm and delta_north_mm.
    if len(before) != 1 or len(after) !=1:
        print("more than 1 date")
        return None
    before_position = before.iloc[0]
    after_position = after.iloc[0]
    delta_east = after_position["east_mm"] - before_position["east_mm"]
    delta_north = after_position["north_mm"] - before_position["north_mm"]
    return {"delta_east_mm": float(delta_east), "delta_north_mm": float(delta_north)}


def main():
    input_path = LAB_DIR / "data" / "POMM.csv"
    results_dir = LAB_DIR / "results"
    results_dir.mkdir(exist_ok=True)

    station_id = input_path.stem
    positions = read_positions(input_path)
    print(f"Loaded {len(positions)} daily positions for {station_id}.")
    print(positions.head().to_string(index=False))

    plot_path = results_dir / f"{station_id}_timeseries.png"
    plot_time_series(positions, station_id, EVENT_DATE, plot_path)
    print(f"Saved {plot_path.stem}_east.png and {plot_path.stem}_north.png in results/.")

    offset = estimate_offset(positions, BEFORE_DATE, AFTER_DATE)
    print(f"Comparison dates: {BEFORE_DATE} and {AFTER_DATE}")
    if offset is None:
        print("No offset available. Check step C and the comparison dates.")
        return

    print(f"East change:  {offset['delta_east_mm']:+.3f} mm")
    print(f"North change: {offset['delta_north_mm']:+.3f} mm")


if __name__ == "__main__":
    main()
