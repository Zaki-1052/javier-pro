<!-- logs/2026-07-04-example-entry.md — EXAMPLE ENTRY, shipped so the template has a filled-in model. From a different, generic analysis project (not this bootcamp) — ignore the specifics, copy the shape. -->

# Session log — 2026-07-04 — chasing a NaN in the preprocessing step

## Goal
A `normalize_features()` call started returning NaN for a handful of rows in the calibration table. Find where the NaN comes from and stop it at the source rather than papering over it downstream.

## State
- Done: traced the NaN to the raw CSV, not the normalizer; decided on an input-validation gate at the load boundary.
- In progress: the gate is designed but not written — `load_table()` still returns whatever the CSV holds.
- Blocked: nothing.

## Decisions & why
- Validate inputs and raise on bad rows at load time → a NaN in the output should be impossible by construction, and a loud failure at the boundary is easier to debug than a quiet one three functions deep (instead of clipping/`fillna` inside `normalize_features`, which would have hidden the bad data and shipped a plausible-but-wrong number).
- Keep the gate in `load_table()`, not in each analysis script → single choke point; every consumer inherits the check (instead of re-validating in three places that will drift apart).

## Dead ends
- Instrumented `normalize_features()` assuming the divide-by-zero was there → the function was fine; the NaN was already present in the column it received. Confirmed by printing the column's `.isna().sum()` before the call. Wrong layer.

## Files touched
- `src/preprocessing.py` — added a print of NaN counts before/after `normalize_features` while debugging; that debug print should come out once the gate lands.

## Next actions
1. Write the validation gate in `load_table()`: raise `ValueError` naming the offending column and row indices when a required column is NaN or out of its declared range.
2. Add a unit test that feeds a row with the missing-value sentinel and asserts `load_table` raises (not silently drops).

## Gotchas
The sensor export encodes missing readings as `-999`, not as an empty cell — so `np.isnan` never sees them and pandas reads them as valid floats. The gate has to check for the `-999` sentinel explicitly, or the "impossible by construction" NaN walks right back in.
