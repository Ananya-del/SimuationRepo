# import numpy as np
# np.random.seed(42)

# # ---------------- Inputs ----------------
# num_tables = np.array([10, 5, 4, 2])            # number of tables by type
# Table_cap = np.array([1, 3, 5, 8])               # table capacities
# Capacity = 80                                   # max seating capacity
# n_hours = 5

# Lambda_ = np.array([3, 6, 3, 3, 2, 4/3, 6/5, 1]) # arrivals per hour by group size
# Service_time_means = np.array([20,25,30,35,40,45,50,60])
# Table_revenue = np.array([20,25,30,35,40,45,50,60])

# service_rates = 1 / Service_time_means

# # ---------------- Simulation ----------------
# end_time = n_hours * 60  # minutes
# tables_available = num_tables.copy()
# current_capacity = 0
# total_revenue = 0

# # departures: (departure_time, group_size)
# departures = []

# for time in range(end_time):
#     # process departures
#     finished = [d for d in departures if d[0] <= time]
#     for d in finished:
#         size = d[1]
#         idx = np.where(Table_cap >= size)[0][0]
#         tables_available[idx] += 1
#         current_capacity -= size
#         departures.remove(d)

#     # process arrivals
#     for size in range(1, 9):
#         lam_per_min = Lambda_[size-1] / 60
#         if np.random.rand() < lam_per_min:
#             feasible_tables = np.where(Table_cap >= size)[0]
#             for idx in feasible_tables:
#                 if tables_available[idx] > 0 and current_capacity + size <= Capacity:
#                     tables_available[idx] -= 1
#                     current_capacity += size
#                     service_time = np.random.exponential(Service_time_means[size-1])
#                     departures.append((time + service_time, size))
#                     total_revenue += Table_revenue[size-1]
#                     break

# # ---------------- Outputs ----------------
# used_tables = num_tables - tables_available

# print("TABLE CAPACITIES:", Table_cap.tolist())
# print("TABLES AVAILABLE:", tables_available.tolist())
# print("TABLES USED:", used_tables.tolist())
# print("SERVICE RATES (1/min):", service_rates.tolist())
# print("TOTAL REVENUE:", total_revenue)
import numpy as np

# ==========================================================
# MODEL PARAMETERS
# ==========================================================
np.random.seed(42)

n_hours = 3
capacity = 80

table_cap = np.array([1, 3, 5, 8])
num_tables = np.array([10, 5, 4, 2])

lambda_arr = np.array([3, 6, 3, 3, 2, 4/3, 6/5, 1])     # arrivals per hour
service_time_means = np.array([20,25,30,35,40,45,50,60])  # minutes
table_revenue = np.array([15,30,45,60,75,90,105,120])

service_rates = 1 / service_time_means

# ==========================================================
# SIMULATION STATE
# ==========================================================
total_minutes = n_hours * 60
tables_available = num_tables.copy()
current_capacity = 0

departures = []   # (departure_time, group_size)
total_revenue = 0
total_arrivals = 0
total_seated = 0

# ==========================================================
# SIMULATION LOOP (minute-by-minute)
# ==========================================================
for t in range(total_minutes):

    # ---- Process Departures ----
    finished = [d for d in departures if d[0] <= t]
    for departure_time, group_size in finished:
        table_index = np.where(table_cap >= group_size)[0][0]
        tables_available[table_index] += 1
        current_capacity -= group_size
        departures.remove((departure_time, group_size))

    # ---- Process Arrivals ----
    for group_size in range(1, 9):

        arrival_prob = lambda_arr[group_size-1] / 60
        if np.random.rand() < arrival_prob:

            total_arrivals += 1

            feasible = np.where(table_cap >= group_size)[0]
            seated = False

            for idx in feasible:
                if tables_available[idx] > 0 and current_capacity + group_size <= capacity:
                    tables_available[idx] -= 1
                    current_capacity += group_size

                    service_time = np.random.exponential(service_time_means[group_size-1])
                    departures.append((t + service_time, group_size))

                    total_revenue += table_revenue[group_size-1]
                    total_seated += 1
                    seated = True
                    break
            # if no feasible table → group leaves immediately

# ==========================================================
# OUTPUTS
# ==========================================================
tables_used = num_tables - tables_available
service_rate = total_seated / total_arrivals if total_arrivals > 0 else 0

print("TABLE CAPACITIES:", table_cap.tolist())
print("TABLES ALLOCATED:", num_tables.tolist())
print("TABLES USED:", tables_used.tolist())
print("TABLES AVAILABLE:", tables_available.tolist())
print("SERVICE RATES (1/min):", service_rates.tolist())
print("TOTAL ARRIVALS:", total_arrivals)
print("CUSTOMERS SEATED:", total_seated)
print("SERVICE RATE:", round(service_rate, 4))
print("TOTAL REVENUE:", total_revenue)
