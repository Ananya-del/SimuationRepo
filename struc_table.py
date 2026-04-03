import numpy as np

def simulate_restaurant(
    num_tables,
    table_cap,
    lambdas,
    service_time_means,
    table_revenue,
    n_hours=5,
    max_capacity=80,
    seed=None
):
    if seed is not None:
        np.random.seed(seed)

    n_types = len(num_tables)

    # Cumulative usage per table type
    tables_used_counts = [0] * n_types

    # Active groups: list of (end_time, group_size, table_type)
    active = []

    # Stats
    total_revenue = 0.0
    total_groups = 0
    served_groups = 0
    current_capacity = 0

    # Group-size distribution from lambdas
    lambdas = np.array(lambdas, dtype=float)
    total_lambda = lambdas.sum()
    group_probs = lambdas / total_lambda
    max_group_size = len(lambdas)

    # --- Generate all arrivals over [0, T] in continuous time ---

    # Total arrivals over horizon: Poisson(total_lambda * T)
    total_arrivals = np.random.poisson(total_lambda * n_hours)

    # Arrival times uniform over [0, T]
    arrival_times = np.random.uniform(0, n_hours, size=total_arrivals)
    arrival_times.sort()

    # For each arrival, also pre-sample group size
    group_sizes = np.random.choice(
        np.arange(1, max_group_size + 1),
        size=total_arrivals,
        p=group_probs
    )

    # --- Event-driven simulation over arrivals ---

    idx = 0
    for t_arrival, g in zip(arrival_times, group_sizes):
        total_groups += 1

        # 1) First, free any groups whose service has ended by t_arrival
        still_active = []
        for (end_time, gsize, t_type) in active:
            if end_time <= t_arrival:
                current_capacity -= gsize
            else:
                still_active.append((end_time, gsize, t_type))
        active = still_active

        # 2) Check capacity constraint
        if current_capacity + g > max_capacity:
            continue  # group leaves

        # 3) Try to seat at smallest feasible table
        seated = False
        for t_type in range(n_types):
            if table_cap[t_type] >= g:
                # Count how many tables of this type are currently occupied
                busy_of_type = sum(1 for (_, _, tt) in active if tt == t_type)
                if busy_of_type < num_tables[t_type]:
                    # Seat group
                    mean_minutes = service_time_means[g - 1]
                    service_time_hours = np.random.exponential(mean_minutes) / 60.0
                    end_time = t_arrival + service_time_hours

                    active.append((end_time, g, t_type))
                    current_capacity += g
                    total_revenue += table_revenue[g - 1]
                    served_groups += 1
                    tables_used_counts[t_type] += 1
                    seated = True
                    break

        # If no table type can seat them, they leave

    service_rate = served_groups / total_groups if total_groups > 0 else 0.0

    return {
        "Table Capacities": table_cap,
        "Tables Available": num_tables,        # total tables per type
        "Tables Used": tables_used_counts,     # cumulative groups seated per type
        "Total Revenue": total_revenue,
        "Service Rate": service_rate
    }


# -------------------------
# Example run with your inputs
# -------------------------

num_tables = [10, 5, 4, 2]
table_cap = [1, 3, 5, 8]
lambdas = [3, 6, 3, 3, 2, 4/3, 6/5, 1]
service_time_means = [20, 25, 30, 35, 40, 45, 50, 60]
table_revenue = [20, 25, 30, 35, 40, 45, 50, 60]

results = simulate_restaurant(
    num_tables=num_tables,
    table_cap=table_cap,
    lambdas=lambdas,
    service_time_means=service_time_means,
    table_revenue=table_revenue,
    n_hours=5,
    max_capacity=80,
    seed=42
)

print("----------- RESULTS -----------")
for k, v in results.items():
    print(f"{k}: {v}")
print("--------------------------------")