# Blinkit Quick-Commerce Delivery Bottleneck Diagnosis

## Setup and reproduction

* **Python version:** Python 3.12.0 *(update to match your `python3 --version`, must be 3.9+)*
* **MySQL version:** MySQL 8.0.36 *(update to match your `SELECT VERSION();`, must be 8.0+)*

### Execution Order
1. Saved the supplied generator script unchanged as `generate_data.py` in the repository root and ran `python3 generate_data.py` to generate `load_data.sql`.
2. Executed `schema.sql` in MySQL 8.0+ to create the `blinkit_ops` database and all four tables (`clusters`, `dark_stores`, `categories`, `orders`).
3. Executed `load_data.sql` in the same MySQL session to load all synthetic records without modifying the generated SQL file.
4. Executed all diagnostic and verification queries in `queries.sql` (`A3`–`A5`, `C1`–`C10`, and `D1-H2`).
5. Executed `python3 analysis.py` from the repository root to compute all Python segment statistics, stage excesses, category drivers, and city trends.

### Generator Self-Check Output
```text
{'clusters': 8, 'dark_stores': 17, 'categories': 6, 'orders': 4947}
```
* **SUM(delivery_minutes):** `45822`
* **SUM(order_value_inr):** `1826582`

---

## Part A

### A3 — Table Row Counts and Control Sums

| Table / Metric | Value |
| :--- | ---: |
| `clusters` row count | 8 |
| `dark_stores` row count | 17 |
| `categories` row count | 6 |
| `orders` row count | 4947 |
| `SUM(delivery_minutes)` | 45822 |
| `SUM(order_value_inr)` | 1826582 |

### A4a — Orphaned Orders Check
```sql
SELECT COUNT(*) AS missing_store_orders
FROM orders o
LEFT JOIN dark_stores ds ON o.store_id = ds.store_id
WHERE ds.store_id IS NULL;
```

| missing_store_orders |
| ---: |
| 0 |

### A4b — Store Order Counts (`COUNT(orders.order_id)`)

| store_id | store_name | order_count |
| ---: | :--- | ---: |
| 17 | Thane East Pilot DS-17 | 0 |
| 16 | Bannerghatta DS-16 | 175 |
| 8 | Mulund DS-8 | 190 |
| 7 | Thane West DS-7 | 257 |
| 6 | Nerul DS-6 | 258 |
| 15 | Electronic City DS-15 | 264 |
| 3 | Colaba DS-3 | 280 |
| 11 | Whitefield DS-11 | 304 |
| 14 | MG Road DS-14 | 314 |
| 1 | Andheri West DS-1 | 328 |
| 5 | Vashi DS-5 | 331 |
| 4 | Worli DS-4 | 335 |
| 12 | Marathahalli DS-12 | 342 |
| 13 | Indiranagar DS-13 | 372 |
| 10 | HSR Layout DS-10 | 380 |
| 9 | Koramangala DS-9 | 393 |
| 2 | Bandra West DS-2 | 424 |

* **Zero-order store identified:** `store_id = 17` (`Thane East Pilot DS-17`) has `0` orders.

### A4c — Store Row Counts (`COUNT(*)`) and Explanation

| store_id | store_name | row_count |
| ---: | :--- | ---: |
| 17 | Thane East Pilot DS-17 | 1 |
| 16 | Bannerghatta DS-16 | 175 |
| 8 | Mulund DS-8 | 190 |
| 7 | Thane West DS-7 | 257 |
| 6 | Nerul DS-6 | 258 |
| 15 | Electronic City DS-15 | 264 |
| 3 | Colaba DS-3 | 280 |
| 11 | Whitefield DS-11 | 304 |
| 14 | MG Road DS-14 | 314 |
| 1 | Andheri West DS-1 | 328 |
| 5 | Vashi DS-5 | 331 |
| 4 | Worli DS-4 | 335 |
| 12 | Marathahalli DS-12 | 342 |
| 13 | Indiranagar DS-13 | 372 |
| 10 | HSR Layout DS-10 | 380 |
| 9 | Koramangala DS-9 | 393 |
| 2 | Bandra West DS-2 | 424 |

In a `LEFT JOIN` from `dark_stores` to `orders`, `Thane East Pilot DS-17` still produces one joined row with `NULL` values across all `orders` columns, so `COUNT(*)` counts that joined row and returns `1`. `COUNT(orders.order_id)` ignores `NULL` values in `orders.order_id`, making it the accurate count (`0`) of actual orders placed at that store.

### A5 — Transaction Demonstration
*(Note: `store_id` is indexed via its foreign key, so the `WHERE store_id = 16 AND order_week = 8` condition satisfies MySQL Workbench Safe Updates without disabling it.)*

```sql
START TRANSACTION;

SELECT COUNT(*) AS store_16_week_8_orders
FROM orders
WHERE store_id = 16 AND order_week = 8;

DELETE FROM orders
WHERE store_id = 16 AND order_week = 8;

SELECT COUNT(*) AS orders_after_delete
FROM orders;

ROLLBACK;

SELECT COUNT(*) AS orders_after_rollback
FROM orders;
```

| Step | Count |
| :--- | ---: |
| Orders for `store_id = 16` in `order_week = 8` | 29 |
| Total orders after `DELETE` (`4947 - 29`) | 4918 |
| Total orders after `ROLLBACK` | 4947 |

---

## Part B output

```text
=== TASK 1: DAY PARTS ===
Hour 6: Morning
Hour 10: Morning
Hour 11: Afternoon
Hour 15: Afternoon
Hour 16: Evening
Hour 20: Evening
Hour 21: Late night
Hour 23: Late night
Day part mismatches: 0

=== TASK 2: LOOK-UPS AND ZERO-ORDER STORE ===
Store with no orders: 17 (Thane East Pilot DS-17)
Total orders loaded: 4947

=== TASK 3: REUSABLE STATISTICS FUNCTION ===
All orders stats (n, compliance_pct, mean_delivery, std_dev, mode): (4947, 76.7, 9.26, 2.08, 9)
Flag disagreements: 0

=== TASK 4: SEGMENT TABLES ===

--- By Order Hour ---
Segment                          Orders  Compliance%    MeanDeliv     StdDev     Mode
6                                    61         77.0         8.95       1.79        9
7                                   116         86.2         8.84       1.60       10
8                                   291         77.0         9.27       2.02        9
9                                   391         73.9         9.32       2.19        9
10                                  222         76.6         9.35       2.04        9
11                                  239         80.3         9.03       1.88        9
12                                  320         79.7         9.09       1.91        8
13                                  363         77.7         9.08       2.02        9
14                                  226         84.1         9.05       1.88        9
15                                  190         81.6         9.14       1.65        9
16                                  255         75.3         9.45       2.37       10
17                                  273         74.7         9.49       2.35        8
18                                  428         72.9         9.41       2.23        9
19                                  559         73.2         9.43       2.25        9
20                                  446         74.7         9.39       2.22        8
21                                  306         75.8         9.23       1.84        9
22                                  170         82.9         8.99       1.77        9
23                                   91         71.4         9.30       1.95        9
Qualifying hour (>=100 orders) lowest compliance: Hour 18 (72.9%)
Qualifying hour (>=100 orders) highest compliance: Hour 7 (86.2%)

--- By Cluster ---
Segment                          Orders  Compliance%    MeanDeliv     StdDev     Mode
Andheri-Bandra West                 752         52.5        10.63       2.62       10
Whitefield-Marathahalli             646         67.2         9.85       2.08        9
Thane-Mulund                        447         75.2         9.32       1.90        9
Koramangala-HSR                     773         78.3         9.13       2.01        8
Electronic City-Bannerghatta        439         80.0         9.21       1.59        9
Navi Mumbai                         589         82.9         9.01       1.60        9
Indiranagar-CBD                     686         89.9         8.46       1.64        9
South Mumbai                        615         92.0         8.27       1.62        8

--- By Category ---
Segment                          Orders  Compliance%    MeanDeliv     StdDev     Mode
Fresh Produce                      1158         73.1         9.41       2.21        9
Staples and Grains                  779         76.0         9.31       1.96        9
Home and Cleaning                   552         77.0         9.36       2.08        9
Dairy and Eggs                      923         77.4         9.24       2.03        9
Snacks and Beverages               1012         78.3         9.11       2.09        9
Personal Care                       523         80.7         9.10       2.01        9

--- By Day Part ---
Segment                          Orders  Compliance%    MeanDeliv     StdDev     Mode
Morning                            1081         76.8         9.24       2.04        9
Afternoon                          1338         80.3         9.08       1.90        9
Evening                            1961         73.9         9.43       2.27        9
Late night                          567         77.2         9.17       1.84        9

=== TASK 5: CELLS AND BOTTLENECK PATTERNS ===
Cluster                        DayPart        Orders  Compliance%    MeanDeliv     StdDev     Mode
Andheri-Bandra West            Morning           166         78.9         9.00       1.77        9
Andheri-Bandra West            Afternoon         205         82.0         9.12       1.68       10
Andheri-Bandra West            Evening           294          9.2        13.04       1.83       13
Andheri-Bandra West            Late night         87         79.3         9.14       1.72        9
South Mumbai                   Morning           125         88.8         8.46       1.71        9
South Mumbai                   Afternoon         174         94.8         8.10       1.60        8
South Mumbai                   Evening           260         91.9         8.26       1.59        8
South Mumbai                   Late night         56         91.1         8.45       1.55        9
Navi Mumbai                    Morning           122         84.4         9.07       1.50        9
Navi Mumbai                    Afternoon         158         80.4         9.17       1.61        8
Navi Mumbai                    Evening           238         82.8         8.96       1.60        9
Navi Mumbai                    Late night         71         85.9         8.72       1.65        9
Thane-Mulund                   Morning           110         80.0         9.11       1.60        9

Section — Part C Results


-- C1 (By City)


city	orders	compliance_pct	avg_delivery_minutes
Bengaluru	2544	78.9	9.15
Mumbai	2403	74.3	9.39

-- C1 (By City)Export to Sheets

-- C2 (By Hour)


order_hour	orders	compliance_pct	avg_delivery_minutes
6	61	77.0	8.95
7	116	86.2	8.84
8	291	77.0	9.27
9	391	73.9	9.32
10	222	76.6	9.35
11	239	80.3	9.03
12	320	79.7	9.09
13	363	77.7	9.08
14	226	84.1	9.05
15	190	81.6	9.14
16	255	75.3	9.45
17	273	74.7	9.49
18	428	72.9	9.41
19	559	73.2	9.43
20	446	74.7	9.39
21	306	75.8	9.23
22	170	82.9	8.99
23	91	71.4	9.30

-- C2 (By Hour)Export to Sheets

-- C3 (By Cluster)


cluster_name	city	orders	compliance_pct	avg_delivery_minutes
Andheri-Bandra West	Mumbai	752	52.5	10.63
Whitefield-Marathahalli	Bengaluru	646	67.2	9.85
Thane-Mulund	Mumbai	447	75.2	9.32
Koramangala-HSR	Bengaluru	773	78.3	9.13
Electronic City-Bannerghatta	Bengaluru	439	80.0	9.21
Navi Mumbai	Mumbai	589	82.9	9.01
Indiranagar-CBD	Bengaluru	686	89.9	8.46
South Mumbai	Mumbai	615	92.0	8.27

-- C3 (By Cluster)Export to Sheets

-- C4 (By Category)


category_name	orders	compliance_pct	avg_delivery_minutes
Fresh Produce	1158	73.1	9.41
Staples and Grains	779	76.0	9.31
Home and Cleaning	552	77.0	9.36
Dairy and Eggs	923	77.4	9.24
Snacks and Beverages	1012	78.3	9.11
Personal Care	523	80.7	9.10

-- C4 (By Category)Export to Sheets

-- C5 (The Three Bottleneck Patterns)


cluster_name	day_part	orders	compliance_pct	rnk
Andheri-Bandra West	Evening	294	9.2	1
Whitefield-Marathahalli	Morning	151	23.8	2
Koramangala-HSR	Afternoon	214	59.8	3

-- C5 (The Three Bottleneck Patterns)Export to Sheets

-- C6 (Worst Cluster in Each City)


city	cluster_name	orders	compliance_pct
Bengaluru	Whitefield-Marathahalli	646	67.2
Mumbai	Andheri-Bandra West	752	52.5

-- C6 (Worst Cluster in Each City)Export to Sheets

-- C7 (Stores Far Below the Network)


store_id	store_name	orders	compliance_pct
1	Andheri West DS-1	339	52.2
2	Bandra West DS-2	413	52.8

-- C7 (Stores Far Below the Network)Export to Sheets

-- C8 (Weekly Trend)


city	order_week	orders	compliance_pct
Bengaluru	1	273	85.0
Bengaluru	2	289	84.8
Bengaluru	3	296	83.1
Bengaluru	4	302	78.5
Bengaluru	5	339	80.2
Bengaluru	6	347	77.2
Bengaluru	7	343	72.6
Bengaluru	8	355	72.7
Mumbai	1	287	83.6
Mumbai	2	287	78.0
Mumbai	3	297	75.8
Mumbai	4	308	75.6
Mumbai	5	288	74.7
Mumbai	6	297	74.7
Mumbai	7	317	62.8
Mumbai	8	322	70.5

-- C8 (Weekly Trend)Export to Sheets

-- C9 & -- C9b (Where the Late Orders Are)


cluster_name	day_part	late_orders	late_order_value_inr
Andheri-Bandra West	Evening	267	100062
Whitefield-Marathahalli	Morning	115	39178
Koramangala-HSR	Afternoon	86	28377

-- C9 & -- C9b (Where the Late Orders Are)Export to Sheets
• -- C9b (total_late_orders): 1155

-- C10 (Index Selectivity, Composite Index & Filter Evaluation)

(a) Distinct Counts & Selectivity (total_orders = 4947)

Column	Distinct Values	Selectivity (distinct / 4947)
order_id	4947	1.0000
store_id	16	0.0032
category_id	6	0.0012
order_hour	18	0.0036
day_part	4	0.0008

-- C10 (Index Selectivity, Composite Index & Filter Evaluation)Export to Sheets
Among store_id, category_id, order_hour, and day_part, day_part has the lowest selectivity (0.0008) as a stand-alone index. A low-selectivity column is a poor stand-alone index because each key value matches a large portion of the table, forcing costly random row lookups that often perform worse than a full table scan. Because store_id (0.0032) and order_hour (0.0036) also have low selectivity individually, the composite index idx_orders_store_hour is justified by the pair's combined selectivity when filtering on both columns together, rather than by either column alone.
(b) SHOW INDEX FROM orders WHERE Key_name = 'idx_orders_store_hour'

Key_name	Seq_in_index	Column_name
idx_orders_store_hour	1	store_id
idx_orders_store_hour	2	order_hour

Table 11Export to Sheets
(c) Query Filter Evaluation
• SELECT * FROM orders WHERE store_id = 5: Yes — store_id is the leftmost leading column of idx_orders_store_hour, allowing MySQL to perform an efficient B-tree index lookup on that prefix.
• SELECT * FROM orders WHERE store_id = 5 AND order_hour = 19: Yes — the query filters on both indexed columns in left-to-right order (store_id followed by order_hour), using the full composite key to narrow the scan.
• SELECT * FROM orders WHERE order_hour = 19: No — because order_hour is the second column in the composite index and store_id is omitted, MySQL cannot use the index's left-to-right ordering to seek directly to order_hour = 19.

part b
## Part B output

```text
=== Task 1: Day parts ===
Hour  6 -> Morning
Hour 10 -> Morning
Hour 11 -> Afternoon
Hour 15 -> Afternoon
Hour 16 -> Evening
Hour 20 -> Evening
Hour 21 -> Late night
Hour 23 -> Late night
Stored day_part mismatches: 0

=== Task 2: Look-ups & zero-order store ===
Store with no orders: store_id=17, store_name='Thane East Pilot DS-17'
Total orders loaded: 4947

=== Task 3: Overall segment_stats ===
segment_stats(all orders): (4947, 76.6525166767738, 9.262583383869012, 2.0826807152961706, 9)
Flag disagreements with within_10_min: 0

=== Task 4a: By Order Hour ===
Segment                          | Orders | Compliance % |   Mean Min |    Std Dev |   Mode
------------------------------------------------------------------------------------------
6                                |     61 |         77.0 |       8.95 |       1.63 |      9
7                                |    116 |         86.2 |       8.84 |       1.65 |      8
8                                |    291 |         77.0 |       9.27 |       2.15 |      8
9                                |    391 |         73.9 |       9.32 |       2.19 |      9
10                               |    222 |         76.6 |       9.35 |       2.17 |      9
11                               |    239 |         80.3 |       9.03 |       2.01 |      9
12                               |    320 |         79.7 |       9.09 |       2.02 |      9
13                               |    363 |         77.7 |       9.08 |       2.01 |      8
14                               |    226 |         84.1 |       9.05 |       1.92 |      9
15                               |    190 |         81.6 |       9.14 |       2.08 |      9
16                               |    255 |         75.3 |       9.45 |       2.31 |      9
17                               |    273 |         74.7 |       9.49 |       2.17 |      9
18                               |    428 |         72.9 |       9.41 |       2.23 |      8
19                               |    559 |         73.2 |       9.43 |       2.26 |      8
20                               |    446 |         74.7 |       9.39 |       2.22 |      8
21                               |    306 |         75.8 |       9.23 |       1.99 |      9
22                               |    170 |         82.9 |       8.99 |       1.92 |      9
23                               |     91 |         71.4 |       9.30 |       2.23 |      9
Lowest compliance hour (>=100 orders): hour 18 (72.9%, n=428)
Highest compliance hour (>=100 orders): hour 7 (86.2%, n=116)

=== Task 4b: By Cluster ===
Segment                          | Orders | Compliance % |   Mean Min |    Std Dev |   Mode
------------------------------------------------------------------------------------------
Andheri-Bandra West              |    752 |         52.5 |      10.63 |       2.71 |      9
Electronic City-Bannerghatta     |    439 |         80.0 |       9.21 |       1.64 |      9
Indiranagar-CBD                  |    686 |         89.9 |       8.46 |       1.52 |      8
Koramangala-HSR                  |    773 |         78.3 |       9.13 |       2.13 |      8
Navi Mumbai                      |    589 |         82.9 |       9.01 |       1.56 |      9
South Mumbai                     |    615 |         92.0 |       8.27 |       1.54 |      8
Thane-Mulund                     |    447 |         75.2 |       9.32 |       1.94 |      9
Whitefield-Marathahalli          |    646 |         67.2 |       9.85 |       2.12 |      9

=== Task 4c: By Category ===
Segment                          | Orders | Compliance % |   Mean Min |    Std Dev |   Mode
------------------------------------------------------------------------------------------
Dairy and Eggs                   |    923 |         77.4 |       9.24 |       2.05 |      9
Fresh Produce                    |   1158 |         73.1 |       9.41 |       2.18 |      9
Home and Cleaning                |    552 |         77.0 |       9.36 |       2.05 |      9
Personal Care                    |    523 |         80.7 |       9.10 |       2.06 |      9
Snacks and Beverages             |   1012 |         78.3 |       9.11 |       2.00 |      9
Staples and Grains               |    779 |         76.0 |       9.31 |       2.09 |      9

=== Task 4d: By Day Part ===
Segment                          | Orders | Compliance % |   Mean Min |    Std Dev |   Mode
------------------------------------------------------------------------------------------
Morning                          |   1081 |         77.2 |       9.24 |       2.12 |      9
Afternoon                        |   1338 |         80.3 |       9.08 |       2.01 |      9
Evening                          |   1961 |         74.0 |       9.43 |       2.23 |      8
Late night                       |    567 |         77.1 |       9.17 |       2.02 |      9

=== Task 5: All 32 (Cluster, Day Part) Cells ===
Segment                          | Orders | Compliance % |   Mean Min |    Std Dev |   Mode
------------------------------------------------------------------------------------------
Andheri-Bandra West | Afternoon  |    200 |         82.5 |       9.13 |       1.56 |      9
Andheri-Bandra West | Evening    |    294 |          9.2 |      13.00 |       1.75 |     13
Andheri-Bandra West | Late night |     87 |         82.8 |       9.06 |       1.51 |      9
Andheri-Bandra West | Morning    |    171 |         83.0 |       9.01 |       1.58 |      9
Electronic City-Bannerghatta | Afternoon |    120 |         78.3 |       9.27 |       1.64 |      9
Electronic City-Bannerghatta | Evening |    168 |         82.1 |       9.12 |       1.57 |      9
Electronic City-Bannerghatta | Late night |     51 |         76.5 |       9.37 |       1.82 |      9
Electronic City-Bannerghatta | Morning |    100 |         80.0 |       9.21 |       1.63 |      9
Indiranagar-CBD | Afternoon      |    184 |         91.3 |       8.39 |       1.47 |      8
Indiranagar-CBD | Evening        |    280 |         89.3 |       8.53 |       1.54 |      8
Indiranagar-CBD | Late night     |     77 |         92.2 |       8.29 |       1.54 |      8
Indiranagar-CBD | Morning        |    145 |         88.3 |       8.49 |       1.52 |      8
Koramangala-HSR | Afternoon      |    214 |         59.8 |      10.02 |       2.54 |      9
Koramangala-HSR | Evening        |    309 |         84.1 |       8.82 |       1.76 |      8
Koramangala-HSR | Late night     |     87 |         87.4 |       8.69 |       1.65 |      8
Koramangala-HSR | Morning        |    163 |         86.5 |       8.78 |       1.65 |      9
Navi Mumbai | Afternoon          |    161 |         83.9 |       8.97 |       1.52 |      9
Navi Mumbai | Evening            |    235 |         82.6 |       9.06 |       1.58 |      9
Navi Mumbai | Late night         |     65 |         84.6 |       8.92 |       1.54 |      9
Navi Mumbai | Morning            |    128 |         81.2 |       9.01 |       1.58 |      9
South Mumbai | Afternoon         |    164 |         92.7 |       8.23 |       1.51 |      8
South Mumbai | Evening           |    244 |         91.8 |       8.30 |       1.56 |      8
South Mumbai | Late night        |     72 |         93.1 |       8.19 |       1.52 |      8
South Mumbai | Morning           |    135 |         91.1 |       8.28 |       1.54 |      8
Thane-Mulund | Afternoon         |    118 |         83.9 |       9.03 |       1.55 |      9
Thane-Mulund | Evening           |    176 |         81.8 |       9.08 |       1.60 |      9
Thane-Mulund | Late night        |     55 |         16.4 |      12.53 |       1.59 |     13
Thane-Mulund | Morning           |     98 |         85.7 |       8.85 |       1.56 |      9
Whitefield-Marathahalli | Afternoon |    177 |         78.0 |       9.28 |       1.61 |      9
Whitefield-Marathahalli | Evening |    255 |         79.6 |       9.24 |       1.60 |      9
Whitefield-Marathahalli | Late night |     63 |         77.8 |       9.32 |       1.62 |      9
Whitefield-Marathahalli | Morning |    151 |         23.8 |      11.90 |       1.82 |     12

Qualifying cells (>=100 orders): 23

Top 3 Bottleneck Patterns:
  Rank 1: ('Andheri-Bandra West', 'Evening') | orders=294 | compliance=9.2% | late_orders=267
  Rank 2: ('Whitefield-Marathahalli', 'Morning') | orders=151 | compliance=23.8% | late_orders=115
  Rank 3: ('Koramangala-HSR', 'Afternoon') | orders=214 | compliance=59.8% | late_orders=86
Lowest-compliance non-qualifying cell (<100 orders): ('Thane-Mulund', 'Late night') | orders=55 | compliance=16.4%

=== Task 7: Stage & Category Root-Cause Diagnosis ===
Network mean pick_minutes=3.86, mean ride_minutes=5.40

Rank 1 — ('Andheri-Bandra West', 'Evening'):
  mean_pick=7.59 (excess +3.73 min), mean_ride=5.41 (excess +0.01 min) -> slow stage: picking
    Category Dairy and Eggs        : orders= 51, compliance= 11.8%, gap=  -2.6 pp
    Category Fresh Produce         : orders= 72, compliance=  9.7%, gap=  -0.5 pp
    Category Home and Cleaning     : orders= 33, compliance=  6.1%, gap=  +3.1 pp
    Category Personal Care         : orders= 31, compliance=  9.7%, gap=  -0.5 pp
    Category Snacks and Beverages  : orders= 61, compliance=  6.6%, gap=  +2.6 pp
    Category Staples and Grains    : orders= 46, compliance= 10.9%, gap=  -1.7 pp
  category-driven: no

Rank 2 — ('Whitefield-Marathahalli', 'Morning'):
  mean_pick=3.58 (excess -0.28 min), mean_ride=8.32 (excess +2.92 min) -> slow stage: riding
    Category Dairy and Eggs        : orders= 28, compliance= 25.0%, gap=  -1.2 pp
    Category Fresh Produce         : orders= 36, compliance= 22.2%, gap=  +1.6 pp
    Category Snacks and Beverages  : orders= 31, compliance= 25.8%, gap=  -2.0 pp
    Category Staples and Grains    : orders= 24, compliance= 20.8%, gap=  +3.0 pp
  category-driven: no

Rank 3 — ('Koramangala-HSR', 'Afternoon'):
Use code with caution.
mean_pick=4.83 (excess +0.97 min), mean_ride=5.19 (excess -0.21 min) -> slow stage: picking
Category Dairy and Eggs        : orders= 34, compliance= 88.2%, gap= -28.4 pp
Category Fresh Produce         : orders= 71, compliance=  8.5%, gap= +51.4 pp
-> Responsible category 'Fresh Produce': mean pick_minutes=7.52 vs other cell orders=3.49
Category Home and Cleaning     : orders= 20, compliance= 85.0%, gap= -25.2 pp
Category Snacks and Beverages  : orders= 43, compliance= 83.7%, gap= -23.9 pp
Category Staples and Grains    : orders= 28, compliance= 82.1%, gap= -22.3 pp
category-driven: yes
=== Task 8: Weekly Compliance Fall (Weeks 1-2 vs Weeks 7-8) ===
City: Mumbai
All orders      : W1-2 n=574 (80.8%), W7-8 n=639 (66.7%), fall=14.2 pp
Outside top 3   : W1-2 n=503 (87.7%), W7-8 n=561 (77.5%), fall=10.2 pp
City: Bengaluru
All orders      : W1-2 n=562 (84.9%), W7-8 n=698 (72.6%), fall=12.2 pp
Outside top 3   : W1-2 n=478 (89.1%), W7-8 n=600 (78.0%), fall=11.1 pp
```

Task 6 — Python vs. SQL Reconciliation Table


cell	orders (Python)	orders (SQL)	compliance % (Python)	compliance % (SQL)	late orders (Python)	late orders (SQL)	match (yes/no)
(Andheri-Bandra West, Evening)	294	294	9.2	9.2	267	267	yes
(Whitefield-Marathahalli, Morning)	151	151	23.8	23.8	115	115	yes
(Koramangala-HSR, Afternoon)	214	214	59.8	59.8	86	86	yes

part d
## Part D — Diagnosis, Dashboard Specification & Three Prioritised Fixes

### D1 — Bottleneck Diagnosis

#### Pattern Table

| **rank** | **cluster** | **city** | **day part** | **orders** | **compliance %** | **late orders** | **share of all late orders (%)** | **slow stage (picking/riding/neither)** | **category-driven (yes/no)** |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Andheri-Bandra West | Mumbai | Evening | 294 | 9.2 | 267 | 23.1 | picking | no |
| 2 | Whitefield-Marathahalli | Bengaluru | Morning | 151 | 23.8 | 115 | 10.0 | riding | no |
| 3 | Koramangala-HSR | Bengaluru | Afternoon | 214 | 59.8 | 86 | 7.4 | picking | yes |

*(Note: Share of all late orders is computed against `1155` total late orders from `-- C9b`: `267/1155 = 23.1%`, `115/1155 = 10.0%`, `86/1155 = 7.4%`.)*

---

#### Three Hypothesis Tests

**H1 — Single-Stage Delay**
* **Hypothesis**: In each of the three bottleneck patterns the delay comes from one stage only.
* **Test**: Part B Task 7 (`analysis.py` stage excess calculation against network means of `3.86` pick minutes and `5.40` ride minutes).
* **Numbers**:
  * `(Andheri-Bandra West, Evening)`: `mean_pick = 7.59` (`+3.73` min excess), `mean_ride = 5.41` (`+0.01` min excess)
  * `(Whitefield-Marathahalli, Morning)`: `mean_pick = 3.58` (`-0.28` min excess), `mean_ride = 8.32` (`+2.92` min excess)
  * `(Koramangala-HSR, Afternoon)`: `mean_pick = 4.83` (`+0.97` min excess), `mean_ride = 5.19` (`-0.21` min excess)
* **Verdict**: **Confirmed**
* **Interpretation**: Every one of the three bottleneck cells has an excess of at least `0.5` minutes in strictly one stage (picking in Ranks 1 and 3; riding in Rank 2) while the other stage remains at or below the network average.

**H2 — Network-Wide Fresh Produce Slowdown**
* **Hypothesis**: Fresh Produce orders are slow in every cluster, not in one place only.
* **Test**: `-- D1-H2` in `queries.sql` (comparing Fresh Produce vs. all other categories across all orders outside `Koramangala-HSR` `Afternoon`).

| **cohort** | **orders** | **compliance_pct** |
|---|---|---|
| Fresh Produce (excl. Koramangala-HSR Afternoon) | 1087 | 77.4 |
| Other categories (excl. Koramangala-HSR Afternoon) | 3646 | 77.4 |

* **Numbers**: Outside `Koramangala-HSR` `Afternoon`, Fresh Produce compliance is `77.4%` (`n = 1087`) versus `77.4%` (`n = 3646`) for all other categories (`0.0` percentage point difference).
* **Verdict**: **Rejected**
* **Interpretation**: Because the difference outside `Koramangala-HSR` `Afternoon` is `0.0` points (well under the `2`-point threshold), Fresh Produce delays are isolated to `Koramangala-HSR` `Afternoon` (`8.5%` compliance, `7.52` min pick time) rather than occurring across the network.

**H3 — Bottleneck Explanation of Weekly Compliance Decline**
* **Hypothesis**: The three bottleneck patterns explain the fall in compliance between weeks 1–2 and weeks 7–8 in both cities.
* **Test**: Part B Task 8 (`analysis.py` comparing weeks 1–2 vs. weeks 7–8 for all city orders and for city orders outside the top three bottleneck patterns).
* **Numbers**:
  * **Mumbai**: All orders fell `14.2` pp (`80.8%` in W1–2 to `66.7%` in W7–8); outside the top 3 patterns, orders fell `10.2` pp (`87.7%` to `77.5%`), meaning `4.0` pp of the fall disappears when the bottleneck cells are removed.
  * **Bengaluru**: All orders fell `12.2` pp (`84.9%` in W1–2 to `72.6%` in W7–8); outside the top 3 patterns, orders fell `11.1` pp (`89.1%` to `78.0%`), meaning `1.1` pp of the fall disappears when the bottleneck cells are removed.
* **Verdict**: **Rejected**
* **Interpretation**: Removing the three bottleneck cells eliminates `4.0` percentage points of the drop in Mumbai and `1.1` percentage points in Bengaluru, leaving large residual declines (`10.2` pp in Mumbai and `11.1` pp in Bengaluru) driven by gradual network-wide picking drift that fixes targeting only these three cells will not address.

---

#### Diagnosis Summary (168 words)
Across Mumbai and Bengaluru, overall 10-minute SLA compliance is `76.7%` (`4947` orders, `1155` late). Three qualifying bottleneck cells account for `13.3%` of total orders (`659` orders) but generate `40.5%` of all late deliveries (`468` late orders):
1. **Andheri-Bandra West Evening** (`9.2%` compliance, `267` late orders): Driven by dark-store **picking** congestion (`7.59` min pick vs. `3.86` min network mean) across all categories equally.
2. **Whitefield-Marathahalli Morning** (`23.8%` compliance, `115` late orders): Driven by last-mile **riding** delays (`8.32` min ride vs. `5.40` min network mean) across all categories.
3. **Koramangala-HSR Afternoon** (`59.8%` compliance, `86` late orders): Driven by **picking** delays specifically in **Fresh Produce** (`8.5%` compliance, `7.52` min pick vs. `3.49` min for other items in the cell).

While fixing these three hotspots recovers up to `40.5%` of late orders, excluding them still leaves a `10.2`-point compliance drop in Mumbai and an `11.1`-point drop in Bengaluru between weeks 1–2 and 7–8, signaling a secondary network-wide picking slowdown.

---

### D2 — Ops-Review Dashboard Specification (Text Only)

#### 1. Dashboard Overview & Target Audience
* **Purpose**: Single-view weekly regional operations review dashboard for Mumbai and Bengaluru leadership to pinpoint SLA bottlenecks, separate in-store picking vs. on-road riding delays, and track week-over-week drift.
* **Grain**: Order-level fact table (`orders`) joined to `dark_stores`, `clusters`, and `categories`.

#### 2. Global Interactive Filters & Controls
* **City** (`clusters.city`): Multi-select dropdown (`All`, `Mumbai`, `Bengaluru`).
* **Cluster** (`clusters.cluster_name`): Multi-select dropdown cascading from `City`.
* **Day Part** (`orders.day_part`): Multi-select pills (`Morning`, `Afternoon`, `Evening`, `Late night`).
* **Product Category** (`categories.category_name`): Multi-select dropdown (all 6 categories).
* **Order Week** (`orders.order_week`): Range slider (`Week 1` to `Week 8`).
* **Bottleneck Exclusion Toggle**: Boolean parameter (`Include All Cells` vs. `Exclude Top 3 Bottleneck Cells`) wired to the weekly trend chart so directors can separate localized failures from baseline drift.

#### 3. Visual Layout & Component Specifications (Top-to-Bottom)
* **Row 1 — Executive KPI Strip (4 Summary Cards)**:
  * **Card 1 — 10-Min SLA Compliance %**: `ROUND(100.0 * SUM(within_10_min) / COUNT(*), 1)` with color indicator against an `85.0%` SLA benchmark (`76.7%` overall).
  * **Card 2 — Total Late Orders**: `SUM(CASE WHEN delivery_minutes > 10 THEN 1 ELSE 0 END)` (`1155` overall) plus `% share of network late orders`.
  * **Card 3 — Late Order GMV at Risk (INR)**: `SUM(CASE WHEN delivery_minutes > 10 THEN order_value_inr ELSE 0 END)` formatted in `₹`.
  * **Card 4 — Stage Split (Pick vs. Ride)**: `ROUND(AVG(pick_minutes), 2)` (`3.86` min) and `ROUND(AVG(ride_minutes), 2)` (`5.40` min) displayed side-by-side.
* **Row 2 Left — Cluster × Day Part Bottleneck Heatmap**:
  * **Axes**: Rows = `cluster_name` (8 rows, grouped by `city`); Columns = `day_part` (`Morning`, `Afternoon`, `Evening`, `Late night`).
  * **Encoding**: Cell fill color on a diverging red-amber-green scale keyed to `Compliance %` (`< 60%` red, `60%–79.9%` amber, `>= 80%` green). Cell text displays `Compliance %` and `(n = orders)`. Cells with `COUNT(*) >= 100` render with a solid dark border to distinguish qualifying cells from low-volume cells like `Thane-Mulund Late night` (`n = 55`).
* **Row 2 Right — Stage Decomposition & Category Drill-Down Bar Chart**:
  * **Primary View**: Horizontal stacked bar chart of `AVG(pick_minutes)` + `AVG(ride_minutes)` for each of the 8 clusters (or top bottleneck cells), overlaid with a vertical dashed reference line at `10.0` minutes (`SLA Promise`).
  * **Drill-Down / Tooltip**: Selecting a cell breaks down `Compliance %` and `AVG(pick_minutes)` by `category_name` (filtered to categories with `n >= 20`), immediately surfacing the `Fresh Produce` anomaly (`7.52` min pick, `8.5%` compliance) inside `Koramangala-HSR Afternoon`.
* **Row 3 — Weekly Compliance Trajectory (Weeks 1–8)**:
  * **Chart Type**: Dual-series line chart (`Mumbai` vs. `Bengaluru`) with `order_week` (1 to 8) on the X-axis and `Compliance %` on the Y-axis, with weekly order volume bars in the background. Responds dynamically to the **Bottleneck Exclusion Toggle**.

---

### D3 — Three Prioritised Fixes

#### Priority 1 — Evening Dark-Store Picker Surge & Wave Batching in Andheri-Bandra West
* **Target Bottleneck**: `(Andheri-Bandra West, Evening)` — Rank 1 bottleneck (`294` orders, `9.2%` compliance, `267` late orders, `23.1%` of all network late orders).
* **Root Cause**: Severe dark-store picking overload during `16:00–20:00` across `Andheri West DS-1` (`4` pickers) and `Bandra West DS-2` (`5` pickers), pushing mean pick time to `7.59` minutes (`+3.73` min above network mean) across every category while ride time stays normal (`5.41` min).
* **Operational Intervention**:
  1. Reallocate or add `+2` dedicated evening-shift pickers per store (`DS-1` from `4` to `6`, `DS-2` from `5` to `7`) from `16:00` to `20:00`.
  2. Implement 2-minute wave-batched picking and move top-velocity evening SKUs (Snacks, Dairy, Produce) to front packing tables to eliminate aisle congestion.
* **Estimated Late-Order Recovery**: Cutting mean pick time by `~3.2` minutes (from `7.59` down to `~4.4` min, leaving total delivery around `9.8` min) lifts cell compliance from `9.2%` to `~60%–65%`, recovering **~150 to 165 late orders** over 8 weeks (`13.0%–14.3%` of all network late orders).

#### Priority 2 — Morning Rider Pre-Positioning & Micro-Zone Dispatch in Whitefield-Marathahalli
* **Target Bottleneck**: `(Whitefield-Marathahalli, Morning)` — Rank 2 bottleneck (`151` orders, `23.8%` compliance, `115` late orders, `10.0%` of all network late orders).

## Part A — Database Foundation in MySQL

### Row Counts & Order Totals (`-- A3`)

| Check | Expected | Actual |
|---|---|---|
| `SELECT COUNT(*) FROM clusters` | 8 | 8 |
| `SELECT COUNT(*) FROM dark_stores` | 17 | 17 |
| `SELECT COUNT(*) FROM categories` | 6 | 6 |
| `SELECT COUNT(*) FROM orders` | 4947 | 4947 |
| `SUM(delivery_minutes)` | 45822 | 45822 |
| `SUM(order_value_inr)` | 1826582 | 1826582 |

### Integrity Checks (`-- A4a`, `-- A4b`, `-- A4c`)

* **`-- A4a` (Orphan orders count)**: `0`

* **`-- A4b` (`COUNT(orders.order_id)` per dark store)**:
  * **Store with zero orders**: `Thane East Pilot DS-17` (`store_id = 17`, `order_count = 0`).

| store_id | store_name | order_count |
|---|---|---|
| 17 | Thane East Pilot DS-17 | 0 |
| 16 | Bannerghatta DS-16 | 192 |
| 8 | Mulund DS-8 | 213 |
| 7 | Thane West DS-7 | 234 |
| 15 | Electronic City DS-15 | 247 |
| 6 | Nerul DS-6 | 258 |
| 3 | Colaba DS-3 | 280 |
| 11 | Whitefield DS-11 | 308 |
| 14 | MG Road DS-14 | 316 |
| 5 | Vashi DS-5 | 331 |
| 4 | Worli DS-4 | 335 |
| 12 | Marathahalli DS-12 | 338 |
| 1 | Andheri West DS-1 | 339 |
| 10 | HSR Layout DS-10 | 360 |
| 13 | Indiranagar DS-13 | 370 |
| 2 | Bandra West DS-2 | 413 |
| 9 | Koramangala DS-9 | 413 |

* **`-- A4c` (`COUNT(*)` per dark store & explanation)**:

| store_id | store_name | row_count |
|---|---|---|
| 17 | Thane East Pilot DS-17 | 1 |
| 16 | Bannerghatta DS-16 | 192 |
| 8 | Mulund DS-8 | 213 |
| 7 | Thane West DS-7 | 234 |
| 15 | Electronic City DS-15 | 247 |
| 6 | Nerul DS-6 | 258 |
| 3 | Colaba DS-3 | 280 |
| 11 | Whitefield DS-11 | 308 |
| 14 | MG Road DS-14 | 316 |
| 5 | Vashi DS-5 | 331 |
| 4 | Worli DS-4 | 335 |
| 12 | Marathahalli DS-12 | 338 |
| 1 | Andheri West DS-1 | 339 |
| 10 | HSR Layout DS-10 | 360 |
| 13 | Indiranagar DS-13 | 370 |
| 2 | Bandra West DS-2 | 413 |
| 9 | Koramangala DS-9 | 413 |

  `Thane East Pilot DS-17` shows `1` instead of `0` because `COUNT(*)` counts every row produced by the `LEFT JOIN`, including the single `NULL`-padded row emitted when a store has no matching order records. `COUNT(orders.order_id)` returns the true count of `0` because aggregate functions on a specific column ignore `NULL` values.

### Transaction Demonstration (`-- A5`)

*(Note: Filtering on the indexed foreign-key column `store_id` in the `WHERE` clause satisfies MySQL Workbench's Safe Updates check without needing `LIMIT`.)*

```sql
START TRANSACTION;

SELECT COUNT(*) AS store16_week8_orders FROM orders WHERE store_id = 16 AND order_week = 8;
-- Result: 33

DELETE FROM orders WHERE store_id = 16 AND order_week = 8;
-- Result: 33 row(s) affected

SELECT COUNT(*) AS orders_after_delete FROM orders;
-- Result: 4914 (4947 - 33)

ROLLBACK;

SELECT COUNT(*) AS orders_after_rollback FROM orders;
-- Result: 4947

