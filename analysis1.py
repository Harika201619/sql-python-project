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


def segment_stats(rows):
    n = len(rows)
    compliant = 0
    total_delivery = 0
    for r in rows:
        d = r["delivery_minutes"]
        if d <= 10:
            compliant += 1
        total_delivery += d
    compliance_pct = 100.0 * compliant / n
    mean_delivery = total_delivery / n

    sq_diff_sum = 0.0
    counts = {}
    for r in rows:
        d = r["delivery_minutes"]
        sq_diff_sum += (d - mean_delivery) ** 2
        counts[d] = counts.get(d, 0) + 1
    std_dev = (sq_diff_sum / n) ** 0.5

    max_freq = max(counts.values())
    mode = min(k for k, v in counts.items() if v == max_freq)
    return (n, compliance_pct, mean_delivery, std_dev, mode)


def print_segment_table(title, rows):
    print("\n=== {} ===".format(title))
    print("{:<32} | {:>6} | {:>12} | {:>10} | {:>10} | {:>6}".format(
        "Segment", "Orders", "Compliance %", "Mean Min", "Std Dev", "Mode"
    ))
    print("-" * 90)
    for seg, st in rows:
        print("{:<32} | {:>6} | {:>12.1f} | {:>10.2f} | {:>10.2f} | {:>6}".format(
            str(seg), st[0], st[1], st[2], st[3], st[4]
        ))


# Task 1 — Day parts
print("=== Task 1: Day parts ===")
for h in: 
    print("Hour {:>2} -> {}".format(h, day_part(h)))

day_part_mismatches = 0
for o in data["orders"]:
    if o["day_part"] != day_part(o["order_hour"]):
        day_part_mismatches += 1
print("Stored day_part mismatches:", day_part_mismatches)


# Task 2 — Look-ups and the store with no orders
print("\n=== Task 2: Look-ups & zero-order store ===")
cluster_map = {c["cluster_id"]: (c["cluster_name"], c["city"]) for c in data["clusters"]}
store_lookup = {}
for s in data["dark_stores"]:
    cname, city = cluster_map[s["cluster_id"]]
    store_lookup[s["store_id"]] = (s["store_name"], cname, city)

category_lookup = {c["category_id"]: c["category_name"] for c in data["categories"]}

ordered_store_ids = set()
for o in data["orders"]:
    ordered_store_ids.add(o["store_id"])

for s in data["dark_stores"]:
    if s["store_id"] not in ordered_store_ids:
        print("Store with no orders: store_id={}, store_name='{}'".format(s["store_id"], s["store_name"]))
print("Total orders loaded:", len(data["orders"]))


# Task 3 — Reusable statistics function
print("\n=== Task 3: Overall segment_stats ===")
overall_stats = segment_stats(data["orders"])
print("segment_stats(all orders):", overall_stats)

flag_disagreements = 0
for o in data["orders"]:
    computed_flag = 1 if o["delivery_minutes"] <= 10 else 0
    if computed_flag != o["within_10_min"]:
        flag_disagreements += 1
print("Flag disagreements with within_10_min:", flag_disagreements)


# Task 4 — Segment tables
by_hour = {}
by_cluster = {}
by_category = {}
by_daypart = {}

for o in data["orders"]:
    by_hour.setdefault(o["order_hour"], []).append(o)
    cname = store_lookup[o["store_id"]][1]
    by_cluster.setdefault(cname, []).append(o)
    cat_name = category_lookup[o["category_id"]]
    by_category.setdefault(cat_name, []).append(o)
    by_daypart.setdefault(o["day_part"], []).append(o)

hour_rows = [(h, segment_stats(by_hour[h])) for h in sorted(by_hour.keys())]
print_segment_table("Task 4a: By Order Hour", hour_rows)

qual_hour_rows = [(h, st) for h, st in hour_rows if st[0] >= 100]
lowest_hour = min(qual_hour_rows, key=lambda x: x[1][1])
highest_hour = max(qual_hour_rows, key=lambda x: x[1][1])
print("Lowest compliance hour (>=100 orders): hour {} ({:.1f}%, n={})".format(
    lowest_hour[0], lowest_hour[1][1], lowest_hour[1][0]
))
print("Highest compliance hour (>=100 orders): hour {} ({:.1f}%, n={})".format(
    highest_hour[0], highest_hour[1][1], highest_hour[1][0]
))

cluster_rows = [(c, segment_stats(by_cluster[c])) for c in sorted(by_cluster.keys())]
print_segment_table("Task 4b: By Cluster", cluster_rows)

category_rows = [(c, segment_stats(by_category[c])) for c in sorted(by_category.keys())]
print_segment_table("Task 4c: By Category", category_rows)

daypart_order = ["Morning", "Afternoon", "Evening", "Late night"]
daypart_rows = [(dp, segment_stats(by_daypart[dp])) for dp in daypart_order]
print_segment_table("Task 4d: By Day Part", daypart_rows)


# Task 5 — Cells and the three bottleneck patterns
cells = {}
for o in data["orders"]:
    cname = store_lookup[o["store_id"]][1]
    key = (cname, o["day_part"])
    cells.setdefault(key, []).append(o)

all_cell_rows = []
qualifying_cells = []
non_qualifying_cells = []

for key in sorted(cells.keys()):
    st = segment_stats(cells[key])
    all_cell_rows.append(("{} | {}".format(key[0], key[1]), st))
    if st[0] >= 100:
        qualifying_cells.append((key, st))
    else:
        non_qualifying_cells.append((key, st))

print_segment_table("Task 5: All 32 (Cluster, Day Part) Cells", all_cell_rows)
print("\nQualifying cells (>=100 orders):", len(qualifying_cells))

remaining = list(qualifying_cells)
top3_bottlenecks = []
for _ in range(3):
    worst = min(remaining, key=lambda x: x[1][1])
    top3_bottlenecks.append(worst)
    remaining.remove(worst)

print("\nTop 3 Bottleneck Patterns:")
for rank, (key, st) in enumerate(top3_bottlenecks, start=1):
    late_count = 0
    for o in cells[key]:
        if o["delivery_minutes"] > 10:
            late_count += 1
    print("  Rank {}: {} | orders={} | compliance={:.1f}% | late_orders={}".format(
        rank, key, st[0], st[1], late_count
    ))

lowest_non_qual = min(non_qualifying_cells, key=lambda x: x[1][1])
print("Lowest-compliance non-qualifying cell (<100 orders): {} | orders={} | compliance={:.1f}%".format(
    lowest_non_qual[0], lowest_non_qual[1][0], lowest_non_qual[1][1]
))


# Task 7 — Which stage is slow, and is a category responsible?
print("\n=== Task 7: Stage & Category Root-Cause Diagnosis ===")
net_pick_mean = sum(o["pick_minutes"] for o in data["orders"]) / len(data["orders"])
net_ride_mean = sum(o["ride_minutes"] for o in data["orders"]) / len(data["orders"])
print("Network mean pick_minutes={:.2f}, mean ride_minutes={:.2f}".format(net_pick_mean, net_ride_mean))

for rank, (key, st) in enumerate(top3_bottlenecks, start=1):
    cell_orders = cells[key]
    cell_pick_mean = sum(o["pick_minutes"] for o in cell_orders) / len(cell_orders)
    cell_ride_mean = sum(o["ride_minutes"] for o in cell_orders) / len(cell_orders)
    pick_excess = cell_pick_mean - net_pick_mean
    ride_excess = cell_ride_mean - net_ride_mean

    if pick_excess >= 0.5 and pick_excess > ride_excess:
        stage_label = "picking"
    elif ride_excess >= 0.5 and ride_excess > pick_excess:
        stage_label = "riding"
    else:
        stage_label = "neither"

    print("\nRank {} — {}:".format(rank, key))
    print("  mean_pick={:.2f} (excess {:+.2f} min), mean_ride={:.2f} (excess {:+.2f} min) -> slow stage: {}".format(
        cell_pick_mean, pick_excess, cell_ride_mean, ride_excess, stage_label
    ))

    cell_comp = st[1]
    cat_groups = {}
    for o in cell_orders:
        cat_groups.setdefault(category_lookup[o["category_id"]], []).append(o)

    category_driven = False
    for cname in sorted(cat_groups.keys()):
        c_orders = cat_groups[cname]
        if len(c_orders) >= 20:
            c_comp = segment_stats(c_orders)[1]
            gap = cell_comp - c_comp
            print("    Category {:<22}: orders={:>3}, compliance={:>5.1f}%, gap={:>+6.1f} pp".format(
                cname, len(c_orders), c_comp, gap
            ))
            if gap >= 20.0:
                category_driven = True
                other_orders = [o for o in cell_orders if category_lookup[o["category_id"]] != cname]
                cat_pick_mean = sum(o["pick_minutes"] for o in c_orders) / len(c_orders)
                other_pick_mean = sum(o["pick_minutes"] for o in other_orders) / len(other_orders)
                print("      -> Responsible category '{}': mean pick_minutes={:.2f} vs other cell orders={:.2f}".format(
                    cname, cat_pick_mean, other_pick_mean
                ))

    print("  category-driven: {}".format("yes" if category_driven else "no"))


# Task 8 — Is the decline only these three cells?
print("\n=== Task 8: Weekly Compliance Fall (Weeks 1-2 vs Weeks 7-8) ===")
bottleneck_set = {k for k, _ in top3_bottlenecks}

for city in ["Mumbai", "Bengaluru"]:
    w12_all = [o for o in data["orders"] if store_lookup[o["store_id"]][2] == city and o["order_week"] in (1, 2)]
    w78_all = [o for o in data["orders"] if store_lookup[o["store_id"]][2] == city and o["order_week"] in (7, 8)]
    comp_w12_all = segment_stats(w12_all)[1]
    comp_w78_all = segment_stats(w78_all)[1]
    fall_all = comp_w12_all - comp_w78_all

    w12_out = [o for o in w12_all if (store_lookup[o["store_id"]][1], o["day_part"]) not in bottleneck_set]
    w78_out = [o for o in w78_all if (store_lookup[o["store_id"]][1], o["day_part"]) not in bottleneck_set]
    comp_w12_out = segment_stats(w12_out)[1]
    comp_w78_out = segment_stats(w78_out)[1]
    fall_out = comp_w12_out - comp_w78_out

    print("\nCity: {}".format(city))
    print("  All orders      : W1-2 n={:>3} ({:.1f}%), W7-8 n={:>3} ({:.1f}%), fall={:.1f} pp".format(
        len(w12_all), comp_w12_all, len(w78_all), comp_w78_all, fall_all
    ))
    print("  Outside top 3   : W1-2 n={:>3} ({:.1f}%), W7-8 n={:>3} ({:.1f}%), fall={:.1f} pp".format(
        len(w12_out), comp_w12_out, len(w78_out), comp_w78_out, fall_out
