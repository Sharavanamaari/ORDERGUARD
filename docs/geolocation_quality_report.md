
# ORDERGUARD — Geolocation Quality Report

## 1. Objective

Prepare a reliable geolocation lookup using the Olist
geolocation dataset for customer and seller location analysis.

## 2. Source Investigation

- Original records: 1,000,163
- Exact duplicate records: 261,831
- Records after exact deduplication: 738,332
- Unique postal prefixes: 19,015
- Suspicious coordinate records flagged: 984

A 50 km distance-from-median threshold was used as an
investigation rule. It is not proof that a coordinate is invalid.

## 3. Prepared Geolocation Dimension

Output: data/processed/dim_geolocation_prepared.csv

- Prepared lookup records: 18,952
- Duplicate composite keys: 0
- Missing latitude: 0
- Missing longitude: 0
- Invalid output coordinates: 0

Grain:
One row per postal prefix and state combination with
available unflagged coordinates.

Coordinates are calculated using the median of unflagged
source records within each group.

## 4. Coverage Validation

### Customers

- Total records: 99,441
- Matched records: 99,101
- Unmatched records: 340
- Coverage: 99.66%
- Matched records belonging to groups containing flagged
  source coordinates: 2,139

### Sellers

- Total records: 3,095
- Matched records: 3,053
- Unmatched records: 42
- Coverage: 98.64%
- Matched records belonging to groups containing flagged
  source coordinates: 66

The flagged-group counts do not mean the matched coordinates
were themselves flagged. The prepared lookup uses unflagged
coordinates.

## 5. Original Source Audit

### Customer unmatched combinations

- Distinct combinations: 190
- Not found in original geolocation data: 157
- All source coordinates flagged: 33

### Seller unmatched combinations

- Distinct combinations: 41
- Not found in original geolocation data: 41
- All source coordinates flagged: 0

These are distinct postal-prefix/state combinations,
not individual customer or seller records.

## 6. Data Quality Decisions

1. Original source files remain unchanged.
2. Exact duplicate geolocation records are removed during
   preparation.
3. Suspicious coordinates are excluded from coordinate
   aggregation.
4. Customer and seller records are not deleted because
   geolocation is unavailable.
5. Missing coordinates are not artificially imputed.
6. Source audit results are retained for traceability.
7. Geographic analysis uses validated coordinates only.

## 7. Limitations

- Postal-prefix coordinates are approximate locations.
- A 50 km threshold may flag legitimate geographic variation.
- Missing postal-prefix/state combinations cannot be
  geographically resolved using this source alone.
- Straight-line distances are not actual road distances.

## 8. Final Assessment

The prepared geolocation dimension achieves:

- 99.66% customer coverage
- 98.64% seller coverage

The remaining unmatched records have been investigated
against the original source.

The geolocation dimension is suitable for analysis with
explicit missing-location handling and documented limitations.
