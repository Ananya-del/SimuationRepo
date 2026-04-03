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

    # Number of table types
    n_types = len(num_tables)

    # Track tables in use: list of lists of (end_time, group_size)
    tables_in_use = [[] for _ in range(n_types)]

    # Statistics
    total_revenue = 0
    total_groups = 0
    served_groups = 0
    current_capacity = 0

    # Precompute weighted probabilities for group sizes
    lambdas = np.array(lambdas, dtype=float)
    total_lambda = lambdas.sum()
    group_probs = lambdas / total_lambda
    max_group_size = len(lambdas)

    # Simulate hour by hour
    for hour in range(n_hours):

        # Remove completed service
        for t in range(n_types):
            still_busy = []
            for (end_time, gsize) in tables_in_use[t]:
                if end_time > hour:
                    still_busy.append((end_time, gsize))
                else:
                    current_capacity -= gsize
            tables_in_use[t] = still_busy

        # Number of arrivals this hour
        arrivals = np.random.poisson(total_lambda)

        for _ in range(arrivals):
            total_groups += 1

            # Sample group size based on weighted lambdas
            g = np.random.choice(np.arange(1, max_group_size + 1), p=group_probs)

            # Check capacity constraint
            if current_capacity + g > max_capacity:
                continue  # group leaves

            # Find smallest feasible table
            seated = False
            for t in range(n_types):
                if table_cap[t] >= g and len(tables_in_use[t]) < num_tables[t]:
                    # Seat group
                    service_time = np.random.exponential(service_time_means[g - 1]) / 60.0  # convert minutes → hours
                    end_time = hour + service_time
                    tables_in_use[t].append((end_time, g))
                    current_capacity += g
                    total_revenue += table_revenue[g - 1]
                    served_groups += 1
                    seated = True
                    break

            # If no table found, group leaves

    # Compute outputs
    tables_used = [len(tables_in_use[t]) for t in range(n_types)]
    tables_available = [num_tables[t] - tables_used[t] for t in range(n_types)]
    service_rate = served_groups / total_groups if total_groups > 0 else 0

    return {
        "Table Capacities": table_cap,
        "Tables Available": tables_available,
        "Tables Used": tables_used,
        "Total Revenue": total_revenue,
        "Service Rate": service_rate
    }


# -------------------------
# Example Run with Your Inputs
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

print("----------- PERFORMANCE -----------")
for k, v in results.items():
    print(f"{k}: {v}")
print("----------------------------------")