from generate_data import build_dataset
data = build_dataset()


def day_part(hour):
    if hour <= 10:
        return "Morning"
    elif hour <= 15:
        return "Afternoon"
    elif hour <= 20:
        return "Evening"
    else:
        return "Late night"


print("=== TASK 1: DAY PARTS ===")
for h in [6, 10, 11, 15, 16, 20, 21, 23]:
    print("Hour {}: {}".format(h, day_part(h)))

day_part_mismatches = 0
for o in data["orders"]:
    if o["day_part"] != day_part(o["order_hour"]):
        day_part_mismatches += 1
print("Day part mismatches:", day_part_mismatches)

print("\n=== TASK 2: LOOK-UPS AND ZERO-ORDER STORE ===")
cluster_lookup = {}
for c in data["clusters"]:
    cluster_lookup[c["cluster_id"]] = (c["cluster_name"], c["city"])

store_lookup = {}
for s in data["dark_stores"]:
    c_name, city = cluster_lookup[s["cluster_id"]]
    store_lookup[s["store_id"]] = (s["store_name"], c_name, city)

category_lookup = {}
for cat in data["categories"]:
    category_lookup[cat["category_id"]] = cat["category_name"]

active_stores = set()
for o in data["orders"]:
    active_stores.add(o["store_id"])

for s in data["dark_stores"]:
    if s["store_id"] not in active_stores:
        print("Store with no orders: {} ({})".format(s["store_id"], s["store_name"]))

print("Total orders loaded:", len(data["orders"]))

print("\n=== TASK 3: REUSABLE STATISTICS FUNCTION ===")
def segment_stats(rows):
    n = len(rows)
    if n == 0:
        return (0, 0.0, 0.0, 0.0, 0)
    compliant = 0
    total_delivery = 0
    freq = {}
    for r in rows:
        dm = r["delivery_minutes"]
        if dm <= 10:
            compliant += 1
        total_delivery += dm
        freq[dm] = freq.get(dm, 0) + 1
    compliance_pct = round(100.0 * compliant / n, 1)
    mean_delivery = total_delivery / n
    sq_diff_sum = 0.0
    for r in rows:
        diff = r["delivery_minutes"] - mean_delivery
        sq_diff_sum += diff * diff
    std_dev = (sq_diff_sum / n) ** 0.5
    best_dm = None
    best_count = -1
    for dm, count in freq.items():
        if count > best_count or (count == best_count and dm < best_dm):
            best_count = count
            best_dm = dm
    return (n, compliance_pct, round(mean_delivery, 2), round(std_dev, 2), best_dm)


all_stats = segment_stats(data["orders"])
print("All orders stats (n, compliance_pct, mean_delivery, std_dev, mode):", all_stats)

flag_disagreements = 0
for o in data["orders"]:
    comp = 1 if o["delivery_minutes"] <= 10 else 0
    if comp != o["within_10_min"]:
        flag_disagreements += 1
print("Flag disagreements:", flag_disagreements)

print("\n=== TASK 4: SEGMENT TABLES ===")
by_hour = {}
by_cluster = {}
by_category = {}
by_day_part = {}

for o in data["orders"]:
    h = o["order_hour"]
    if h not in by_hour:
        by_hour[h] = []
    by_hour[h].append(o)

    _, c_name, _ = store_lookup[o["store_id"]]
    if c_name not in by_cluster:
        by_cluster[c_name] = []
    by_cluster[c_name].append(o)

    cat_name = category_lookup[o["category_id"]]
    if cat_name not in by_category:
        by_category[cat_name] = []
    by_category[cat_name].append(o)

    dp = o["day_part"]
    if dp not in by_day_part:
        by_day_part[dp] = []
    by_day_part[dp].append(o)


def print_segment_table(title, grouped_dict, keys_order):
    print("\n--- {} ---".format(title))
    print("{:<30} {:>8} {:>12} {:>12} {:>10} {:>8}".format(
        "Segment", "Orders", "Compliance%", "MeanDeliv", "StdDev", "Mode"))
    for k in keys_order:
        n, comp, mean_d, sd, mode = segment_stats(grouped_dict[k])
        print("{:<30} {:>8} {:>12.1f} {:>12.2f} {:>10.2f} {:>8}".format(
            str(k), n, comp, mean_d, sd, mode))


print_segment_table("By Order Hour", by_hour, sorted(by_hour.keys()))

lowest_h = None
lowest_h_comp = 101.0
highest_h = None
highest_h_comp = -1.0
for h in sorted(by_hour.keys()):
    n, comp, _, _, _ = segment_stats(by_hour[h])
    if n >= 100:
        if comp < lowest_h_comp:
            lowest_h_comp = comp
            lowest_h = h
        if comp > highest_h_comp:
            highest_h_comp = comp
            highest_h = h
print("Qualifying hour (>=100 orders) lowest compliance: Hour {} ({:.1f}%)".format(lowest_h, lowest_h_comp))
print("Qualifying hour (>=100 orders) highest compliance: Hour {} ({:.1f}%)".format(highest_h, highest_h_comp))

cluster_order = sorted(by_cluster.keys(), key=lambda k: segment_stats(by_cluster[k])[1])
print_segment_table("By Cluster", by_cluster, cluster_order)

category_order = sorted(by_category.keys(), key=lambda k: segment_stats(by_category[k])[1])
print_segment_table("By Category", by_category, category_order)

day_part_order = ["Morning", "Afternoon", "Evening", "Late night"]
print_segment_table("By Day Part", by_day_part, day_part_order)

print("\n=== TASK 5: CELLS AND BOTTLENECK PATTERNS ===")
by_cell = {}
for c in data["clusters"]:
    for dp in day_part_order:
        by_cell[(c["cluster_name"], dp)] = []

for o in data["orders"]:
    _, c_name, _ = store_lookup[o["store_id"]]
    by_cell[(c_name, o["day_part"])].append(o)

print("{:<30} {:<12} {:>8} {:>12} {:>12} {:>10} {:>8}".format(
    "Cluster", "DayPart", "Orders", "Compliance%", "MeanDeliv", "StdDev", "Mode"))
qualifying_cells = []
non_qualifying_cells = []
for c in data["clusters"]:
    for dp in day_part_order:
        key = (c["cluster_name"], dp)
        stats = segment_stats(by_cell[key])
        n, comp, mean_d, sd, mode = stats
        print("{:<30} {:<12} {:>8} {:>12.1f} {:>12.2f} {:>10.2f} {:>8}".format(
            c["cluster_name"], dp, n, comp, mean_d, sd, mode))
        if n >= 100:
            qualifying_cells.append((key, stats))
        else:
            non_qualifying_cells.append((key, stats))

print("Qualifying cells count (>=100 orders):", len(qualifying_cells))

bottlenecks = []
remaining = list(qualifying_cells)
for rank in range(1, 4):
    best_idx = 0
    for i in range(1, len(remaining)):
        if remaining[i][1][1] < remaining[best_idx][1][1]:
            best_idx = i
    chosen = remaining.pop(best_idx)
    bottlenecks.append(chosen)

print("\nTop 3 Bottleneck Patterns:")
for idx, (key, stats) in enumerate(bottlenecks, start=1):
    late_count = 0
    for o in by_cell[key]:
        if o["delivery_minutes"] > 10:
            late_count += 1
    print("Rank {}: {} | {} -> Orders: {}, Compliance: {:.1f}%, Late orders: {}".format(
        idx, key[0], key[1], stats[0], stats[1], late_count))

lowest_nq = non_qualifying_cells[0]
for item in non_qualifying_cells[1:]:
    if item[1][1] < lowest_nq[1][1]:
        lowest_nq = item
print("Lowest-compliance non-qualifying cell (<100 orders): {} | {} -> Orders: {}, Compliance: {:.1f}%".format(
    lowest_nq[0][0], lowest_nq[0][1], lowest_nq[1][0], lowest_nq[1][1]))

print("\n=== TASK 7: STAGE EXCESS AND CATEGORY DRIVERS ===")
overall_pick_mean = sum(o["pick_minutes"] for o in data["orders"]) / len(data["orders"])
overall_ride_mean = sum(o["ride_minutes"] for o in data["orders"]) / len(data["orders"])
print("Overall mean pick_minutes: {:.2f}, Overall mean ride_minutes: {:.2f}".format(
    overall_pick_mean, overall_ride_mean))

for idx, (key, stats) in enumerate(bottlenecks, start=1):
    cell_orders = by_cell[key]
    cell_comp = stats[1]
    pick_m = sum(o["pick_minutes"] for o in cell_orders) / len(cell_orders)
    ride_m = sum(o["ride_minutes"] for o in cell_orders) / len(cell_orders)
    pick_ex = pick_m - overall_pick_mean
    ride_ex = ride_m - overall_ride_mean

    if pick_ex >= 0.5 and pick_ex > ride_ex:
        stage = "picking"
    elif ride_ex >= 0.5 and ride_ex > pick_ex:
        stage = "riding"
    else:
        stage = "neither"

    print("\nPattern {} ({} | {}):".format(idx, key[0], key[1]))
    print("  Mean pick: {:.2f} (excess: {:+.2f}), Mean ride: {:.2f} (excess: {:+.2f}) -> Stage: {}".format(
        pick_m, pick_ex, ride_m, ride_ex, stage))

    cat_groups = {}
    for o in cell_orders:
        cname = category_lookup[o["category_id"]]
        if cname not in cat_groups:
            cat_groups[cname] = []
        cat_groups[cname].append(o)

    cat_driven = False
    driven_cats = []
    for cname in sorted(cat_groups.keys()):
        c_rows = cat_groups[cname]
        if len(c_rows) >= 20:
            c_n, c_comp, _, _, _ = segment_stats(c_rows)
            gap = cell_comp - c_comp
            print("  Category {:<22}: orders={:>3}, compliance={:>5.1f}%, gap={:>+6.1f} pp".format(
                cname, c_n, c_comp, gap))
            if gap >= 20.0:
                cat_driven = True
                driven_cats.append(cname)

    print("  category-driven: {}".format("yes" if cat_driven else "no"))
    if cat_driven:
        for dc in driven_cats:
            dc_orders = [o for o in cell_orders if category_lookup[o["category_id"]] == dc]
            other_orders = [o for o in cell_orders if category_lookup[o["category_id"]] != dc]
            dc_pick = sum(o["pick_minutes"] for o in dc_orders) / len(dc_orders)
            other_pick = sum(o["pick_minutes"] for o in other_orders) / len(other_orders)
            print("  -> {} mean pick_minutes: {:.2f} vs other orders in cell: {:.2f}".format(
                dc, dc_pick, other_pick))

print("\n=== TASK 8: CITY DECLINE WITH AND WITHOUT BOTTLENECK CELLS ===")
bottleneck_keys = set(b[0] for b in bottlenecks)

for city in ["Mumbai", "Bengaluru"]:
    w12_all = []
    w78_all = []
    w12_ex = []
    w78_ex = []
    for o in data["orders"]:
        _, c_name, o_city = store_lookup[o["store_id"]]
        if o_city != city:
            continue
        cell_key = (c_name, o["day_part"])
        if o["order_week"] in (1, 2):
            w12_all.append(o)
            if cell_key not in bottleneck_keys:
                w12_ex.append(o)
        elif o["order_week"] in (7, 8):
            w78_all.append(o)
            if cell_key not in bottleneck_keys:
                w78_ex.append(o)

    n12_a, c12_a, _, _, _ = segment_stats(w12_all)
