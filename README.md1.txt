Python 3.15.3 (tags/v3.15.3:3c3c05e, Dec  8 2026, 12:38:11) [MSC v.1952 64 bit (AMD64)] on win32
Enter "help" below or click "Help" above for more information.

=================== RESTART: C:/Users/MANOH/generate_data.py ===================
{'clusters': 8, 'dark_stores': 17, 'categories': 6, 'orders': 4947}

====================== RESTART: C:/Users/MANOH/analysis.py =====================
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
Thane-Mulund                   Afternoon         111         82.9         8.98       1.67        9
Thane-Mulund                   Evening           177         85.3         8.90       1.61        9
Thane-Mulund                   Late night         49         10.2        12.08       1.64       11
Koramangala-HSR                Morning           172         88.4         8.79       1.53        9
Koramangala-HSR                Afternoon         214         59.8         9.99       2.58        8
Koramangala-HSR                Evening           293         83.6         8.78       1.73        8
Koramangala-HSR                Late night         94         85.1         8.94       1.43        8
Whitefield-Marathahalli        Morning           151         23.8        11.90       2.22       12
Whitefield-Marathahalli        Afternoon         174         79.3         9.22       1.63        9
Whitefield-Marathahalli        Evening           247         81.0         9.26       1.57       10
Whitefield-Marathahalli        Late night         74         81.1         9.09       1.47        9
Indiranagar-CBD                Morning           156         92.3         8.29       1.54        8
Indiranagar-CBD                Afternoon         177         91.0         8.55       1.62        9
Indiranagar-CBD                Evening           271         89.7         8.45       1.66        8
Indiranagar-CBD                Late night         82         84.1         8.61       1.77        8
Electronic City-Bannerghatta   Morning            79         82.3         9.22       1.65        9
Electronic City-Bannerghatta   Afternoon         125         76.0         9.34       1.63        9
Electronic City-Bannerghatta   Evening           181         81.8         9.10       1.58        9
Electronic City-Bannerghatta   Late night         54         79.6         9.24       1.43        9
Qualifying cells count (>=100 orders): 23

Top 3 Bottleneck Patterns:
Rank 1: Andheri-Bandra West | Evening -> Orders: 294, Compliance: 9.2%, Late orders: 267
Rank 2: Whitefield-Marathahalli | Morning -> Orders: 151, Compliance: 23.8%, Late orders: 115
Rank 3: Koramangala-HSR | Afternoon -> Orders: 214, Compliance: 59.8%, Late orders: 86
Lowest-compliance non-qualifying cell (<100 orders): Thane-Mulund | Late night -> Orders: 49, Compliance: 10.2%

=== TASK 7: STAGE EXCESS AND CATEGORY DRIVERS ===
Overall mean pick_minutes: 3.86, Overall mean ride_minutes: 5.40

Pattern 1 (Andheri-Bandra West | Evening):
  Mean pick: 7.59 (excess: +3.73), Mean ride: 5.45 (excess: +0.05) -> Stage: picking
  Category Dairy and Eggs        : orders= 46, compliance=  6.5%, gap=  +2.7 pp
  Category Fresh Produce         : orders= 71, compliance=  9.9%, gap=  -0.7 pp
  Category Home and Cleaning     : orders= 36, compliance= 13.9%, gap=  -4.7 pp
  Category Personal Care         : orders= 36, compliance= 11.1%, gap=  -1.9 pp
  Category Snacks and Beverages  : orders= 61, compliance=  6.6%, gap=  +2.6 pp
  Category Staples and Grains    : orders= 44, compliance=  9.1%, gap=  +0.1 pp
  category-driven: no

Pattern 2 (Whitefield-Marathahalli | Morning):
  Mean pick: 3.58 (excess: -0.28), Mean ride: 8.32 (excess: +2.92) -> Stage: riding
  Category Dairy and Eggs        : orders= 34, compliance= 20.6%, gap=  +3.2 pp
  Category Fresh Produce         : orders= 37, compliance= 29.7%, gap=  -5.9 pp
  Category Snacks and Beverages  : orders= 34, compliance= 20.6%, gap=  +3.2 pp
  category-driven: no

Pattern 3 (Koramangala-HSR | Afternoon):
  Mean pick: 4.83 (excess: +0.97), Mean ride: 5.16 (excess: -0.25) -> Stage: picking
  Category Dairy and Eggs        : orders= 32, compliance= 90.6%, gap= -30.8 pp
  Category Fresh Produce         : orders= 71, compliance=  8.5%, gap= +51.3 pp
  Category Home and Cleaning     : orders= 25, compliance= 76.0%, gap= -16.2 pp
  Category Personal Care         : orders= 20, compliance= 95.0%, gap= -35.2 pp
  Category Snacks and Beverages  : orders= 42, compliance= 88.1%, gap= -28.3 pp
  Category Staples and Grains    : orders= 24, compliance= 75.0%, gap= -15.2 pp
  category-driven: yes
  -> Fresh Produce mean pick_minutes: 7.52 vs other orders in cell: 3.49

=== TASK 8: CITY DECLINE WITH AND WITHOUT BOTTLENECK CELLS ===

====================== RESTART: C:/Users/MANOH/followup.py =====================
Network mean pick: 3.8581 ride: 5.4045

--- C3 ---
| Andheri-Bandra West | Mumbai | 752 | 52.5 | 10.63 |
| Whitefield-Marathahalli | Bengaluru | 646 | 67.2 | 9.85 |
| Thane-Mulund | Mumbai | 447 | 75.2 | 9.32 |
| Koramangala-HSR | Bengaluru | 773 | 78.3 | 9.13 |
| Electronic City-Bannerghatta | Bengaluru | 439 | 80.0 | 9.21 |
| Navi Mumbai | Mumbai | 589 | 82.9 | 9.01 |
| Indiranagar-CBD | Bengaluru | 686 | 89.9 | 8.46 |
| South Mumbai | Mumbai | 615 | 92.0 | 8.27 |

--- C4 ---
| Fresh Produce | 1158 | 73.1 | 9.41 |
| Staples and Grains | 779 | 76.0 | 9.31 |
| Home and Cleaning | 552 | 77.0 | 9.36 |
| Dairy and Eggs | 923 | 77.4 | 9.24 |
| Snacks and Beverages | 1012 | 78.3 | 9.11 |
| Personal Care | 523 | 80.7 | 9.10 |

--- C2 ---
| 6 | 61 | 77.0 | 8.95 |
| 7 | 116 | 86.2 | 8.84 |
| 8 | 291 | 77.0 | 9.27 |
| 9 | 391 | 73.9 | 9.32 |
| 10 | 222 | 76.6 | 9.35 |
| 11 | 239 | 80.3 | 9.03 |
| 12 | 320 | 79.7 | 9.09 |
| 13 | 363 | 77.7 | 9.08 |
| 14 | 226 | 84.1 | 9.05 |
| 15 | 190 | 81.6 | 9.14 |
| 16 | 255 | 75.3 | 9.45 |
| 17 | 273 | 74.7 | 9.49 |
| 18 | 428 | 72.9 | 9.41 |
| 19 | 559 | 73.2 | 9.43 |
| 20 | 446 | 74.7 | 9.39 |
| 21 | 306 | 75.8 | 9.23 |
| 22 | 170 | 82.9 | 8.99 |
| 23 | 91 | 71.4 | 9.30 |

--- C7 (overall: 76.65 ) ---
| 1 | Andheri West DS-1 | 339 | 52.2 |
| 2 | Bandra West DS-2 | 413 | 52.8 |
C10 order_id: distinct=4947, sel=1.0000
C10 store_id: distinct=16, sel=0.0032
C10 category_id: distinct=6, sel=0.0012
C10 order_hour: distinct=18, sel=0.0036
C10 day_part: distinct=4, sel=0.0008

--- Task 7 ---
('Andheri-Bandra West', 'Evening') pick=7.59 (ex=+3.73), ride=5.45 (ex=+0.05)
   cat Dairy and Eggs: n=46, comp=6.5%, gap=2.7 pp, pick=7.65 vs others=7.58
   cat Fresh Produce: n=71, comp=9.9%, gap=-0.7 pp, pick=7.69 vs others=7.56
   cat Home and Cleaning: n=36, comp=13.9%, gap=-4.7 pp, pick=7.81 vs others=7.56
   cat Personal Care: n=36, comp=11.1%, gap=-1.9 pp, pick=7.47 vs others=7.60
   cat Snacks and Beverages: n=61, comp=6.6%, gap=2.6 pp, pick=7.28 vs others=7.67
   cat Staples and Grains: n=44, comp=9.1%, gap=0.1 pp, pick=7.70 vs others=7.57
('Whitefield-Marathahalli', 'Morning') pick=3.58 (ex=-0.28), ride=8.32 (ex=+2.92)
   cat Dairy and Eggs: n=34, comp=20.6%, gap=3.3 pp, pick=3.62 vs others=3.56
   cat Fresh Produce: n=37, comp=29.7%, gap=-5.9 pp, pick=3.41 vs others=3.63
   cat Snacks and Beverages: n=34, comp=20.6%, gap=3.3 pp, pick=3.29 vs others=3.66
('Koramangala-HSR', 'Afternoon') pick=4.83 (ex=+0.97), ride=5.16 (ex=-0.25)
   cat Dairy and Eggs: n=32, comp=90.6%, gap=-30.8 pp, pick=3.50 vs others=5.06
   cat Fresh Produce: n=71, comp=8.5%, gap=51.4 pp, pick=7.52 vs others=3.49
   cat Home and Cleaning: n=25, comp=76.0%, gap=-16.2 pp, pick=3.72 vs others=4.97
   cat Personal Care: n=20, comp=95.0%, gap=-35.2 pp, pick=2.80 vs others=5.04
   cat Snacks and Beverages: n=42, comp=88.1%, gap=-28.3 pp, pick=3.48 vs others=5.16
   cat Staples and Grains: n=24, comp=75.0%, gap=-15.2 pp, pick=3.83 vs others=4.95

--- Task 8 ---
Mumbai ALL: 574 80.8 -> 639 66.7 fall: 14.2
Mumbai OUT: 512 87.7 -> 547 77.5 fall: 10.2
Bengaluru ALL: 562 84.9 -> 698 72.6 fall: 12.2
Bengaluru OUT: 475 89.1 -> 590 78.0 fall: 11.1

D1-H2 FP: 1087 77.4 Other: 3646 77.4
>>> 
=================== RESTART: C:/Users/MANOH/generate_data.py ===================
{'clusters': 8, 'dark_stores': 17, 'categories': 6, 'orders': 4947}
