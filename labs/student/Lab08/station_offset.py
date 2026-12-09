"""Read daily positions and estimate a one station offset, from Lab 07."""

import pandas as pd


def read_positions(input_path):
    """Read and sort daily positions from the supplied CSV."""
    positions = pd.read_csv(input_path, parse_dates=["date"])
    positions = positions.sort_values("date")

    positions["east_mm"] = positions["east_m"] * 1000
    positions["north_mm"] = positions["north_m"] * 1000

    return positions


def estimate_offset(positions, before_date, after_date):
    """Return the signed offset components in mm, or None without a comparison."""
    before_day = pd.Timestamp(before_date)
    after_day = pd.Timestamp(after_date)
    before = positions.loc[positions["date"] == before_day]
    after = positions.loc[positions["date"] == after_day]
    if len(before) != 1 or len(after) != 1:
        return None

    before_position = before.iloc[0]
    after_position = after.iloc[0]
    delta_east = after_position["east_mm"] - before_position["east_mm"]
    delta_north = after_position["north_mm"] - before_position["north_mm"]
    return {"delta_east_mm": float(delta_east), "delta_north_mm": float(delta_north)}
