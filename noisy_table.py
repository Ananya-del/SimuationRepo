import numpy as np

def simulate_restaurant(
    num_tables,
    table_capacities,
    lambdas,
    service_time_means,
    revenues,
    max_capacity,
    n_hours,
    random_seed=None
):

    if random_seed is not None:
        np.random.seed(random_seed)

    T_minutes = 60 * n_hours
    total_lambda = np.sum(lambdas)

    # Generate arrivals
    n_arrivals = np.random.poisson(total_lambda * n_hours)
    arrival_times = np.sort(np.random.uniform(0, T_minutes, n_arrivals))

    group_sizes = np.arange(1, len(lambdas) + 1)
    probs = lambdas / total_lambda
    arrivals_groups = np.random.choice(group_sizes, n_arrivals, p=probs)

    # Table state
    available_tables = {
        cap: num_tables[i] for i, cap in enumerate(table_capacities)
    }
    occupied_tables = []

    total_revenue = 0
    groups_served = 0
    groups_blocked = 0

    for arrival_time, group_size in zip(arrival_times, arrivals_groups):

        # Release completed services
        for occ in occupied_tables[:]:
            end_time, cap, _ = occ
            if end_time <= arrival_time:
                available_tables[cap] += 1
                occupied_tables.remove(occ)

        used_seats = sum(cap for _, cap, _ in occupied_tables)

        feasible_tables = [
            cap for cap in table_capacities
            if cap >= group_size and available_tables[cap] > 0
        ]

        if feasible_tables:
            chosen = min(feasible_tables)
            if used_seats + chosen <= max_capacity:
                available_tables[chosen] -= 1
                service_time = np.random.exponential(service_time_means[group_size - 1])
                occupied_tables.append((arrival_time + service_time, chosen, group_size))
                total_revenue += revenues[group_size - 1]
                groups_served += 1
            else:
                groups_blocked += 1
        else:
            groups_blocked += 1

    # Tables used
    tables_used = {
        cap: num_tables[i] - available_tables[cap]
        for i, cap in enumerate(table_capacities)
    }

    service_rate = groups_served / n_hours

    # -------------------------
    # PRINT ALL OUTPUTS
    # -------------------------
    print("\n===== RESTAURANT SIMULATION RESULTS =====\n")

    print("Table capacities:")
    print(table_capacities)

    print("\nTotal tables per capacity:")
    for cap, n in zip(table_capacities, num_tables):
        print(f"  Capacity {cap}: {n}")

    print("\nTables used:")
    for cap, used in tables_used.items():
        print(f"  Capacity {cap}: {used}")

    print("\nTables available at end:")
    for cap, avail in available_tables.items():
        print(f"  Capacity {cap}: {avail}")

    print("\nPerformance metrics:")
    print(f"  Total arrivals: {n_arrivals}")
    print(f"  Groups served: {groups_served}")
    print(f"  Groups blocked: {groups_blocked}")
    print(f"  Service rate (groups/hour): {service_rate:.2f}")
    print(f"  Total revenue: ${total_revenue}")

    print("\n========================================\n")


# -------------------------
# RUN SIMULATION
# -------------------------
num_tables = [10, 5, 4, 2]
table_capacities = [1, 3, 5, 8]

lambdas = np.array([3, 6, 3, 3, 2, 4/3, 6/5, 1])
service_time_means = np.array([20, 25, 30, 35, 40, 45, 50, 60])
revenues = np.array([20, 25, 30, 35, 40, 45, 50, 60])

simulate_restaurant(
    num_tables=num_tables,
    table_capacities=table_capacities,
    lambdas=lambdas,
    service_time_means=service_time_means,
    revenues=revenues,
    max_capacity=80,
    n_hours=5,
    random_seed=0
)