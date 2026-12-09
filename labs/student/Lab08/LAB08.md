# Lab 08 · Put the Parkfield offsets on a map

In Lab 07 you measured the horizontal change at POMM from 27 to 29 September 2004. This week you will use the same calculation on a network of stations. Your map will show where each station is and which direction it moved.

## Start with one arrow · 10 minutes

Before running the program, sketch how POMM moved. Label the tail with the station ID. Which file gives you the two motion components? What else do you need to put the tail in the right place?

Open `map_offsets.py`. The supplied `station_offset.py` contains the two Lab 07 functions you will use. From the `Lab08` folder, ask the script to list its command line options.

```bash
python map_offsets.py --help
```

Then run the starter with the default settings.

```bash
python map_offsets.py
```

The starter should find 14 CSV files under `data/positions/` and stop at A until you complete the loop.

## A. Loop over the station files · 20–25 minutes

Work in `summarize_stations`. You have a list of paths, one per station. Inside your loop, do the following for each path.

1. Get the station ID using `path.stem`. For `POMM.csv`, the stem is `POMM`.
2. Read its observations with `read_positions(path)`. Call `estimate_offset` with the observations and the `before_date` and `after_date` parameters passed into `summarize_stations`.
3. Make a dictionary containing `station_id`. When the result is `None`, use the status `comparison unavailable`. For a valid result, use the status `ok` and copy in `delta_east_mm` and `delta_north_mm` from the result. You can use `row.update(offset)` to add both fields from the dictionary at once.
4. Append the dictionary to `rows`. After the loop the supplied `pd.DataFrame` call turns the list into a table.

Run again. Check that you have 14 rows. POMM should reproduce the signed offset from Lab 07. Find CAND. Which of the two comparison dates is absent from `data/positions/CAND.csv`? Keep its row with a missing estimate so you can show its location on the map.

## B. Attach the station locations · 15–20 minutes

Open `data/stations.csv`. Its rows are in a different order from the station files. Find POMM in both tables and point to the two fields that will locate the arrow tail. The `east_km` and `north_km` columns give local distances in kilometers. The longitude and latitude columns give the original geographic coordinates.

1. At B1, read `DATA_DIR / "stations.csv"` with `pd.read_csv` and assign it to `locations`.
2. At B2, use `offsets.merge(locations, on="station_id", how="left", validate="one_to_one")` and assign the result to `map_rows`. The left join keeps every row from `offsets`. The station ID tells pandas which location to attach. The validation checks that each station ID appears at most once in each table.
3. Run the script and open `results/parkfield_offsets.csv`. See whether POMM has the same coordinates as in `stations.csv`. Check that you still have 14 rows. You should now see a map of the station locations and the epicenter.

## C. Draw the vectors with `quiver` · 20 minutes

In `draw_map`, `vectors` contains the stations with usable offsets. The starter already draws each station as a dot and uses a hollow circle for a station with no estimate. Replace the `pass` at C with `arrows = plt.quiver(...)`.

Put these four columns from `vectors` in the call, in this order.

| Argument | Column | What it controls |
|---|---|---|
| X | `east_km` | East coordinate of the arrow tail |
| Y | `north_km` | North coordinate of the arrow tail |
| U | `delta_east_mm` | Signed East component of the arrow |
| V | `delta_north_mm` | Signed North component of the arrow |

After those four arguments, add `angles="xy"`, `scale_units="xy"`, and `scale=16`. You can use `color="#146782"`, `width=0.004`, and `zorder=3` for the arrows. The map uses equal spacing in East and North, so the same distance in either direction takes up the same space on the figure. The displacement arrows are enlarged for visibility. Use the 50 mm arrow as the reference for their lengths. [Matplotlib quiver documentation](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.quiver.html)

Run again and open `results/parkfield_vectors.png`. Check three things.

- POMM starts at the correct location and points in the direction you sketched.
- MIDA points a different way. Use its row in the results table to check both signs.
- CAND is visible as a hollow circle. You should have 13 arrows for the 14 stations.

## Run the map from the terminal · 10–15 minutes

Read `parse_args()` near the top of the script. Each `add_argument()` call defines an option. `parse_args()` reads the text you put after `map_offsets.py` and returns an object that `main()` calls `args`. Follow `args.output_dir` to the part of `main()` that saves the files. [Python argparse documentation](https://docs.python.org/3/library/argparse.html)

| Option | How it works | Value the script reads |
|---|---|---|
| `--help` | Prints the available options and exits. | |
| `--output-dir results/class_check` | Takes a folder name. `type=Path` converts the text to a path. | `args.output_dir` |
| `--show-saf` | A flag. `action="store_true"` sets it to `True` when present. | `args.show_saf` |

Predict the destination, then run this command. Open the new CSV and map in the folder printed by the script. The default run and this run use the same observations.

```bash
python map_offsets.py --output-dir results/class_check
```

Find the line in `main()` that chooses the fault path using `args.show_saf`. You will use that flag once you complete `draw_fault` in Part D.

## Homework · 60–90 minutes

### D. Add the San Andreas Fault · 25–35 minutes

The fault trace file is `data/saf_trace.csv`. Its vertices already use the same local East and North coordinates as the station locations. Each `segment_id` identifies one connected piece of the mapped trace. `vertex_index` gives the order of the points within that piece.

1. Replace the `raise` line in `draw_fault` with your code. Read `saf_path` using `pd.read_csv`. Use `trace["segment_id"].unique()` to get the segment IDs. For each ID, select its rows, sort by `vertex_index`, and use `plt.plot()` with `east_km` and `north_km`. Use a gray line with `color="0.45"`, `linewidth=1`, and `zorder=1`. The function adds lines to the figure that is already open.
2. Run the command below and open `results/standard/parkfield_vectors_saf.png`. Check that the linework falls in the same map coordinates as the vectors and that the arrow scale reads 50 mm.
3. In `lab08_notes.md`, explain what could appear if you drew the full fault table with a single `plt.plot()` call. Pick two stations near the trace and compare their directions using the signed components from the CSV.

```bash
python map_offsets.py --show-saf --output-dir results/standard
```

### E. Make the comparison dates arguments · 25–35 minutes

Add `--before` and `--after` inside `parse_args()`. Each option takes a calendar date written as `YYYY-MM-DD`.

1. Import `date` from `datetime`. Use `type=date.fromisoformat` in each `add_argument()` call so `argparse` converts the date text. Use `BEFORE_DATE` and `AFTER_DATE` as the respective defaults. Add `help` text that explains what each date selects. Run `--help` to check both options are listed.
2. In `parse_args()`, assign the result of `parser.parse_args()` to `args` before returning it. Check whether `args.before >= args.after`. If it is, use `parser.error("--before must be earlier than --after.")`.
3. In `main()`, set `before_date` and `after_date` from the two parsed values. Follow these variables into `summarize_stations` and `draw_map`. The calculation and map title should use the same dates.
4. Try both commands below. In the first command the date order is reversed. In the second, February 30 is an invalid date. Record one error message and explain why it appeared. [Python argparse documentation](https://docs.python.org/3/library/argparse.html)

```bash
python map_offsets.py --before 2004-09-29 --after 2004-09-27
```

```bash
python map_offsets.py --before 2004-02-30
```

### F. Compare two runs · 10–20 minutes

Use the same starting day in both runs. Move the second observation from 29 September to 4 October. Put the results in different folders so you can open both maps and both CSVs.

```bash
python map_offsets.py --before 2004-09-27 --after 2004-09-29 --show-saf --output-dir results/standard
```

```bash
python map_offsets.py --before 2004-09-27 --after 2004-10-04 --show-saf --output-dir results/later
```

- Check that each map title shows the dates from its command. Record the number of usable offsets in each CSV.
- Use the POMM row to calculate how the signed East and North estimates changed from the standard run to the later run. Describe whether the arrow became longer or shorter.
- Compare the CAND status in the two CSVs. Use `data/positions/CAND.csv` to explain the change.
- In one sentence, explain what extra period of motion the later run includes.

Submit `map_offsets.py` and `lab08_notes.md` through the usual repository workflow. Keep the generated CSV and PNGs in `results/` for review. See [data sources](data/SOURCES.md) for the station solutions and mapped fault traces.
