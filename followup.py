import random

SEED = 20261228
WEEKS = 8
BASE_ORDERS_PER_WEEK = 560

CLUSTERS = [
    (1, "Andheri-Bandra West", "Mumbai"),
    (2, "South Mumbai", "Mumbai"),
    (3, "Navi Mumbai", "Mumbai"),
    (4, "Thane-Mulund", "Mumbai"),
    (5, "Koramangala-HSR", "Bengaluru"),
    (6, "Whitefield-Marathahalli", "Bengaluru"),
    (7, "Indiranagar-CBD", "Bengaluru"),
    (8, "Electronic City-Bannerghatta", "Bengaluru"),
]
STORES = [
    (1, "Andheri West DS-1", 1, 4, 1.2),
    (2, "Bandra West DS-2", 1, 5, 1.4),
    (3, "Colaba DS-3", 2, 6, 1.0),
    (4, "Worli DS-4", 2, 7, 1.2),
    (5, "Vashi DS-5", 3, 6, 1.1),
    (6, "Nerul DS-6", 3, 5, 0.9),
    (7, "Thane West DS-7", 4, 5, 0.8),
    (8, "Mulund DS-8", 4, 4, 0.7),
    (9, "Koramangala DS-9", 5, 6, 1.5),
    (10, "HSR Layout DS-10", 5, 5, 1.3),
    (11, "Whitefield DS-11", 6, 5, 1.1),
    (12, "Marathahalli DS-12", 6, 4, 1.2),
    (13, "Indiranagar DS-13", 7, 7, 1.3),
    (14, "MG Road DS-14", 7, 6, 1.1),
    (15, "Electronic City DS-15", 8, 5, 0.9),
    (16, "Bannerghatta DS-16", 8, 4, 0.7),
    (17, "Thane East Pilot DS-17", 4, 5, 0.0),
]
CATEGORIES = [
    (1, "Fresh Produce"),
    (2, "Dairy and Eggs"),
    (3, "Snacks and Beverages"),
    (4, "Staples and Grains"),
    (5, "Personal Care"),
    (6, "Home and Cleaning"),
]
CATEGORY_WEIGHTS = [1.6, 1.3, 1.5, 1.1, 0.7, 0.8]
VALUE_RANGE_INR = {1: (150, 450), 2: (90, 300), 3: (120, 600),
                   4: (250, 900), 5: (200, 800), 6: (180, 700)}
CATEGORY_PICK_EXTRA = {1: 0.1, 2: 0.0, 3: 0.0, 4: 0.2, 5: 0.0, 6: 0.1}
CLUSTER_RIDE_EXTRA = {1: 0.2, 2: -0.3, 3: 0.2, 4: 0.1, 5: 0.0, 6: 0.3, 7: -0.2, 8: 0.2}

HOURS = list(range(6, 24))
HOUR_WEIGHTS = [1, 2, 5, 6, 4, 4, 6, 6, 4, 3, 4, 5, 7, 9, 8, 5, 3, 2]

def day_part_of(hour):
    if hour <= 10:
        return "Morning"
    elif hour <= 15:
        return "Afternoon"
    elif hour <= 20:
        return "Evening"
    else:
        return "Late night"

def build_dataset():
    rng = random.Random(SEED)
    cluster_of = {s[0]: s[2] for s in STORES}
    pickers_of = {s[0]: s[3] for s in STORES}
    store_ids = [s[0] for s in STORES]
    store_weights = [s[4] for s in STORES]
    category_ids = [c[0] for c in CATEGORIES]

    orders = []
    order_id = 0
    for week in range(1, WEEKS + 1):
        n_week = int(BASE_ORDERS_PER_WEEK * (1 + 0.03 * (week - 1)))
        for _ in range(n_week):
            order_id += 1
            store_id = rng.choices(store_ids, weights=store_weights, k=1)[0]
            hour = rng.choices(HOURS, weights=HOUR_WEIGHTS, k=1)[0]
            cluster_id = cluster_of[store_id]
            weights = list(CATEGORY_WEIGHTS)
            if cluster_id == 5 and 11 <= hour <= 15:
                weights[0] = weights[0] * 2.0
            category_id = rng.choices(category_ids, weights=weights, k=1)[0]

            pick_mean = 3.0 + 0.15 * (6 - pickers_of[store_id]) + CATEGORY_PICK_EXTRA[category_id]
            pick_mean += 0.12 * (week - 1)
            ride_mean = 5.2 + CLUSTER_RIDE_EXTRA[cluster_id]
            if cluster_id == 1 and 16 <= hour <= 20:
                pick_mean += 2.5 + 0.35 * (week - 1)
            if cluster_id == 6 and 8 <= hour <= 10:
                ride_mean += 2.4 + 0.3 * (week - 1)
            if cluster_id == 5 and 11 <= hour <= 15 and category_id == 1:
                pick_mean += 4.0
            if cluster_id == 4 and hour >= 21:
                ride_mean += 3.5

            pick = max(1, round(rng.gauss(pick_mean, 0.9)))
            ride = max(2, round(rng.gauss(ride_mean, 1.3)))
            lo, hi = VALUE_RANGE_INR[category_id]
            orders.append({
                "order_id": order_id,
                "store_id": store_id,
                "category_id": category_id,
                "order_week": week,
                "order_hour": hour,
                "day_part": day_part_of(hour),
                "pick_minutes": pick,
                "ride_minutes": ride,
                "delivery_minutes": pick + ride,
                "within_10_min": 1 if pick + ride <= 10 else 0,
                "order_value_inr": rng.randint(lo, hi),
            })

    return {
        "clusters": [{"cluster_id": c[0], "cluster_name": c[1], "city": c[2]} for c in CLUSTERS],
        "dark_stores": [{"store_id": s[0], "store_name": s[1], "cluster_id": s[2],
                         "pickers_on_shift": s[3]} for s in STORES],
        "categories": [{"category_id": c[0], "category_name": c[1]} for c in CATEGORIES],
        "orders": orders,
    }

data = build_dataset()
def segment_stats(rows):
    n = len(rows)
    comp = 100.0 * sum(1 for r in rows if r["delivery_minutes"] <= 10) / n
    mean_d = sum(r["delivery_minutes"] for r in rows) / n
    std_d = (sum((r["delivery_minutes"] - mean_d) ** 2 for r in rows) / n) ** 0.5
    counts = {}
    for r in rows:
        d = r["delivery_minutes"]
        counts[d] = counts.get(d, 0) + 1
    mx = max(counts.values())
    mode = min(k for k, v in counts.items() if v == mx)
    return (n, comp, mean_d, std_d, mode)

cluster_by_id = {c["cluster_id"]: c for c in data["clusters"]}
store_lookup = {s["store_id"]: (s["store_name"], cluster_by_id[s["cluster_id"]]["cluster_name"], cluster_by_id[s["cluster_id"]]["city"]) for s in data["dark_stores"]}
cat_lookup = {c["category_id"]: c["category_name"] for c in data["categories"]}
cells = {}
for o in data["orders"]:
    cells.setdefault((store_lookup[o["store_id"]][1], o["day_part"]), []).append(o)

all_pick = sum(o["pick_minutes"] for o in data["orders"]) / len(data["orders"])
all_ride = sum(o["ride_minutes"] for o in data["orders"]) / len(data["orders"])
print("Network mean pick:", round(all_pick, 4), "ride:", round(all_ride, 4))

by_c = {}
for o in data["orders"]:
    by_c.setdefault(store_lookup[o["store_id"]][1], []).append(o)
print("\n--- C3 ---")
for cname, rows in sorted(by_c.items(), key=lambda x: segment_stats(x[1])[1]):
    st = segment_stats(rows)
    city = store_lookup[rows[0]["store_id"]][2]
    print(f"| {cname} | {city} | {st[0]} | {st[1]:.1f} | {st[2]:.2f} |")

by_cat = {}
for o in data["orders"]:
    by_cat.setdefault(cat_lookup[o["category_id"]], []).append(o)
print("\n--- C4 ---")
for catname, rows in sorted(by_cat.items(), key=lambda x: segment_stats(x[1])[1]):
    st = segment_stats(rows)
    print(f"| {catname} | {st[0]} | {st[1]:.1f} | {st[2]:.2f} |")

by_h = {}
for o in data["orders"]:
    by_h.setdefault(o["order_hour"], []).append(o)
print("\n--- C2 ---")
for h in sorted(by_h):
    st = segment_stats(by_h[h])
    print(f"| {h} | {st[0]} | {st[1]:.1f} | {st[2]:.2f} |")

by_s = {}
for o in data["orders"]:
    by_s.setdefault(o["store_id"], []).append(o)
overall_comp = segment_stats(data["orders"])[1]
print("\n--- C7 (overall:", round(overall_comp, 2), ") ---")
for sid, rows in sorted(by_s.items(), key=lambda x: segment_stats(x[1])[1]):
    st = segment_stats(rows)
    if st[1] < overall_comp - 20.0:
        print(f"| {sid} | {store_lookup[sid][0]} | {st[0]} | {st[1]:.1f} |")

n = len(data["orders"])
for col in ["order_id", "store_id", "category_id", "order_hour", "day_part"]:
    d = len(set(o[col] for o in data["orders"]))
    print(f"C10 {col}: distinct={d}, sel={d/n:.4f}")

top3_keys = [("Andheri-Bandra West", "Evening"), ("Whitefield-Marathahalli", "Morning"), ("Koramangala-HSR", "Afternoon")]
print("\n--- Task 7 ---")
for k in top3_keys:
    rows = cells[k]
    mp = sum(o["pick_minutes"] for o in rows) / len(rows)
    mr = sum(o["ride_minutes"] for o in rows) / len(rows)
    c_comp = segment_stats(rows)[1]
    print(k, f"pick={mp:.2f} (ex={mp-all_pick:+.2f}), ride={mr:.2f} (ex={mr-all_ride:+.2f})")
    by_cc = {}
    for o in rows:
        by_cc.setdefault(cat_lookup[o["category_id"]], []).append(o)
    for cn, crows in sorted(by_cc.items()):
        if len(crows) >= 20:
            cc = segment_stats(crows)[1]
            gap = c_comp - cc
            other = [o for o in rows if cat_lookup[o["category_id"]] != cn]
            cp = sum(o["pick_minutes"] for o in crows) / len(crows)
            op = sum(o["pick_minutes"] for o in other) / len(other)
            print(f"   cat {cn}: n={len(crows)}, comp={cc:.1f}%, gap={gap:.1f} pp, pick={cp:.2f} vs others={op:.2f}")

print("\n--- Task 8 ---")
bset = set(top3_keys)
for city in ["Mumbai", "Bengaluru"]:
    w12 = [o for o in data["orders"] if store_lookup[o["store_id"]][2] == city and o["order_week"] in (1, 2)]
    w78 = [o for o in data["orders"] if store_lookup[o["store_id"]][2] == city and o["order_week"] in (7, 8)]
    w12e = [o for o in w12 if (store_lookup[o["store_id"]][1], o["day_part"]) not in bset]
    w78e = [o for o in w78 if (store_lookup[o["store_id"]][1], o["day_part"]) not in bset]
    print(city, "ALL:", len(w12), round(segment_stats(w12)[1], 1), "->", len(w78), round(segment_stats(w78)[1], 1), "fall:", round(segment_stats(w12)[1]-segment_stats(w78)[1], 1))
    print(city, "OUT:", len(w12e), round(segment_stats(w12e)[1], 1), "->", len(w78e), round(segment_stats(w78e)[1], 1), "fall:", round(segment_stats(w12e)[1]-segment_stats(w78e)[1], 1))

out_kora = [o for o in data["orders"] if not (store_lookup[o["store_id"]][1] == "Koramangala-HSR" and o["day_part"] == "Afternoon")]
fp = [o for o in out_kora if cat_lookup[o["category_id"]] == "Fresh Produce"]
oth = [o for o in out_kora if cat_lookup[o["category_id"]] != "Fresh Produce"]
print("\nD1-H2 FP:", len(fp), round(segment_stats(fp)[1], 1), "Other:", len(oth), round(segment_stats(oth)[1], 1))
