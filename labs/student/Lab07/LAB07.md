# Lab 07 · From a GNSS time series to an earthquake offset

On 28 September 2004, a magnitude 6.0 earthquake ruptured part of the San Andreas Fault near Parkfield, California. A receiver on the ground recorded signals from navigation satellites. Processing those signals gives us a series of estimated ground positions, one per day when a solution is available.

## Start with the map

![Map of horizontal GNSS displacement estimates at Parkfield. Each arrow starts at a station.](figures/parkfield_network.png)

Look at the map with a partner before opening the Python file. Pick an arrow and describe what you would need to know to draw it. Then open [the POMM daily positions](data/POMM.csv). Pick a row and decide what it can tell you about the arrow. What additional information would you need?

Write one instruction the program could follow and one way to check its result. We'll put everyone's instructions in order on the board. Record that plan in `lab07_notes.md`.

Today we'll plot and calculate the east and north offsets for POMM. In the next lab we'll run the same calculation for the other stations, join those offsets to the station locations, and draw the map.

## A. Read the observations and convert to millimeters

Open `station_offset.py` in your editor. Run this from the `Lab07` folder in your course environment.

```bash
python station_offset.py
```

The starter prints five rows and saves `results/POMM_timeseries_east.png` and `results/POMM_timeseries_north.png`. Each figure starts with a dashed line at the earthquake date. Add the daily observations in part B and calculate the offset in part C.

In `read_positions`, find `pd.read_csv` and its `parse_dates` argument. That argument tells pandas to interpret `date` as a calendar date. Each row gives the east and north position for one day. The `east_m` and `north_m` columns are in meters. Add `east_mm` and `north_mm` by multiplying each whole column by 1,000. Keep the two original columns so you can check the conversion against the file.

Run the script again. Check one observation in both units. How many values did a single column multiplication convert?

## B. Plot east and north position against time

Start with the East block in `plot_time_series`. It opens a figure, adds the earthquake line and labels, saves the file, and closes the figure. At B1, add a `plt.plot()` call with `positions["date"]` for x and `positions["east_mm"]` for y. Use `marker="o"` and `linestyle="none"` to draw one point per daily observation.

Run the script and open `results/POMM_timeseries_east.png`. Pick one point and find its date and value in the input table. Then use the East call as a model for B2. Add the North points using `positions["north_mm"]`, run again, and open `results/POMM_timeseries_north.png`. The dashed line in each figure marks 28 September. Record your prediction for the sign of each change in `lab07_notes.md`. A negative east change means westward motion. A negative north change means southward motion.

## C. Calculate the offset between two positions

Compare 27 September with 29 September, the days immediately before and after the earthquake. The 28 September position uses data from the day of the rupture, so leave that row out of the comparison. For each component, subtract the earlier position from the later position.

$$
\Delta E = E_{\mathrm{after}} - E_{\mathrm{before}},\qquad
\Delta N = N_{\mathrm{after}} - N_{\mathrm{before}}.
$$

Complete `estimate_offset(positions, before_date, after_date)`.

1. Select the rows for the two dates. To see how a date mask works, `positions.loc[positions["date"] == pd.Timestamp("2004-09-28")]` selects the earthquake day. Use the function arguments for the two days you want.
2. Check that each selection has exactly one row. If either has zero rows or more than one, return `None`. Once you know the row is unique, `.iloc[0]` gives you that row.
3. Use the millimeter columns to compute both changes. Return a dictionary with the keys `delta_east_mm` and `delta_north_mm`. The supplied `main` prints both results with their signs.

Run the script. Use the two source rows to check the arithmetic for one component. Do both signs agree with the plot? In your notes, write the date pair, both offsets, and how you checked them.

Try this small example by hand before you use it to test the function. What changes would you expect for the two components? Which row belongs outside the calculation?

| Date | East position (mm) | North position (mm) |
|---|---:|---:|
| 27 September | 10 | 2 |
| 28 September | 100 | 100 |
| 29 September | 7 | 6 |

## Discuss other ways to estimate the offset

- What would happen if the 29 September position were missing or unusually noisy? Which observations would you use?
- Suppose you used the median of several days on each side. Look at POMM after the event. How might the answer change as you include more days?
- Sketch one line fitted to positions before the earthquake and another fitted to positions afterward. Put the earthquake at time zero. What does the difference between the two lines at zero tell you? When might that help? What would you expect if the positions curve after the event?

## At home · Plot the full POMM record · About 60 minutes

How does the earthquake look when you plot decades of daily positions? Use `long_record.py` to prepare the full record for the two functions you wrote in class. In `lab07_notes.md`, keep a record of your checks as you go.

### D1. Download and read fixed width data · 15 minutes

Save the daily final solution in `Lab07/data/` as `POMM.NA.tenv3`. If the link opens as text, use your browser's save option. Choose **24 Hour Final Solutions → NA → tenv3** if you start from the station page. NA is the North America plate fixed frame, the same frame used in the class CSV. Use this frame for the whole comparison. [Download POMM.NA.tenv3](https://geodesy.unr.edu/gps_timeseries/IGS20/tenv3/NA/POMM.NA.tenv3) · [Station page](https://geodesy.unr.edu/NGLStationPages/stations/POMM.sta)

Open the first few lines in your editor. The first line lists field names. Each remaining line contains one daily solution. The fields used in this exercise occupy specified character ranges. For instance, `line[23:28]` is the Modified Julian Day (MJD) from one line. On the 27 September 2004 line it reads `53275`.

In `read_tenv3`, call `pd.read_fwf` with the supplied `COLSPECS` and `FIELD_NAMES` as `colspecs` and `names`, and set `skiprows=1` to skip the original header. In the call, `(23, 28)` reads character indices 23 through 27. The range for the east fractional part also includes space for its minus sign. These ranges were checked against the POMM download for this exercise. [pandas read_fwf reference](https://pandas.pydata.org/docs/reference/api/pandas.read_fwf.html)

Use this conversion to make calendar dates from MJD. Sort by the new `date` column and return the table.

```python
daily["date"] = pd.to_datetime(daily["mjd"], unit="D", origin="1858-11-17")
```

Run the script and compare one parsed row with the text file. Record the printed date range and observation count. The exact last date can change as NGL publishes more solutions.

```bash
python long_record.py
```

### D2. Set a common reference position · 15 minutes

In `relative_positions`, build the east and north positions in meters by adding the integer and fractional fields for each direction. For example, the full east component on 27 September adds `1946` and `0.515826` m. Use column arithmetic for all rows.

Use a date mask to find the single row on `REFERENCE_DATE`, 27 September 2004. After confirming it exists exactly once, take `.iloc[0]`. Subtract that row's east position from the whole east column, then multiply by 1,000. Do the same for north. Return the three columns `date`, `east_mm`, and `north_mm` so the class plotting and offset functions can use them. Check that both components are zero on the reference date.

### D3. Plot at two time scales · 15 minutes

The starter calls your class plotting function for the full record. Build `zoom` by selecting dates from 1 July 2004 through 31 December 2006, including both endpoints. You can use `.between(start, end)` on the date column after converting both settings with `pd.Timestamp`. Run again and compare the full record (`POMM_full_east.png` and `POMM_full_north.png`) with the zoom (`POMM_zoom_east.png` and `POMM_zoom_north.png`). Find all four files in `results/`. Each figure should show positions in millimeters relative to the same date and mark 28 September 2004. Describe one feature you can see more clearly in the zoom.

### D4. Export and check the result · 15 minutes

Write the zoom table to `results/POMM_zoom.csv` with `index=False`. Open it and confirm the header and the first and last dates. Reuse `estimate_offset` on the imported positions with `BEFORE_DATE` and `AFTER_DATE`. Print the two signed results and compare them to your class estimates to within 0.001 mm for matching source values. If they differ, inspect those two rows in both files and explain any difference you find.

Submit `long_record.py`, `station_offset.py`, and `lab07_notes.md` through the usual repository workflow. Keep your plots and the exported CSV in `results/` for review.

Optional observation, 0 points. In the zoom, when does the rapid change after the earthquake become hard to distinguish from slower motion? Give an approximate interval and describe what you see. A visual estimate depends on the component and the scale of the plot.

## Data and sources

`data/POMM.csv` is the supplied class extract from the Nevada Geodetic Laboratory 24 hour final solution in the North America plate fixed frame. It includes the available observations in the 7 September to 19 October 2004 window. The two position columns retain the fractional east and north fields from the original solution. Their integer reference terms are constant for this period. Use the CSV for the lab. [Download the original processed POMM data (.tenv3)](https://geodesy.unr.edu/gps_timeseries/IGS20/tenv3/NA/POMM.NA.tenv3) · [POMM station page](https://geodesy.unr.edu/NGLStationPages/stations/POMM.sta) · [Column definitions](https://geodesy.unr.edu/gps_timeseries/readmes/README_tenv3.txt)

The map uses the same 27 and 29 September comparison for each station with both days available. The arrow scale represents displacement in millimeters. The axes represent station locations in kilometers. Ground motion in this comparison may include movement in the hours after the rupture. Daily positions and processing credit to the Nevada Geodetic Laboratory and the original station operators. [Blewitt, Hammond, and Kreemer (2018)](https://doi.org/10.1029/2018EO104623) · [Parkfield earthquake origin](https://earthquake.usgs.gov/earthquakes/eventpage/nc51147892/origin/detail) · [USGS fault traces](https://services.arcgis.com/v01gqwM5QqNysAAi/ArcGIS/rest/services/USGS_Quaternary_Fault_and_Fold_Database/FeatureServer)
