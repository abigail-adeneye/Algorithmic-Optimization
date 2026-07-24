'''
After implementing the algorithms, run the following experiments:
1. Generate 100 large random instances of Maximum Knapsack and compare
    the results of each of the Knapsack algorithms above on these instances.
2. Generate 100 large random instances of 3SAT and compare the results 
    of DPLL, GSAT and randomized MAX3SAT on these instances.
3. Run the 2-approximation for TSP on a few of the benchmarks from the
    Symmetric TSP section of TSPLIB. Only use the examples that list optimal solutions

get the average, median, minimum and maximum quality of the solutions 
returned for each of your algorithms as well as 
the average, median, minimum, and maximum running times
    
'''
import math
import time
import random
import statistics
from knapsack import knapsack, knapsack_min_cost, knapsack_greedy, knapsack_FPTAS
from SAT import dpll,GSAT_for_MAX3SAT, seven_eight_approx, random_round
from TSP import MST_kruskal, approx_tsp_tour



# generate a random instance of maximum knapsack
def generate_knapsack_instance(n=50, max_w=100, max_v=100):
    weights = []
    for _ in range(n):
        i = random.randint(1, max_w)
        weights.append(i)

    values = []
    for _ in range(n):
        i = random.randint(1, max_v)
        values.append(i)

    W = int(sum(weights) * 0.5)  # 50% capacity
    return W, weights, values, n


#generate random instances for 3sat
def generate_3sat_instance(num_vars=20, num_clauses=85):
    # Ratio ~4.26 is the hard point for 3SAT
    clauses = []
    for _ in range(num_clauses):
        c = set()
        while len(c) < 3:
            v = random.randint(1, num_vars)
            if random.random() < 0.5: v = -v
            c.add(v)
        clauses.append(c)
    return clauses, list(range(1, num_vars + 1))


# Running Experiments for knapsack algorithms
def run_knapsack_experiments():
    print("Running 100 Knapsack Experiments...")
    results = {alg: {"times": [], "values": []} for alg in ["DP", "MinCost", "Greedy", "FPTAS"]}
    
    #get 100 knapsack instances
    for _ in range(100):
        W, weights, values, n = generate_knapsack_instance()
    
        # We use Greedy value as a baseline if DP is too slow, but here we run all
        algs = [
            ("DP", lambda: knapsack(W, weights, values, n)),
            ("MinCost", lambda: knapsack_min_cost(W, weights, values, n)),
            ("Greedy", lambda: knapsack_greedy(W, weights, values, n)),
            ("FPTAS", lambda: knapsack_FPTAS(W, weights, values, n, e=0.1))
        ]
        
        for name, func in algs:
            start = time.perf_counter()
            val = func()
            end = time.perf_counter()
            results[name]["times"].append(end - start)
            results[name]["values"].append(val)
            
    return results


# Running Experiments for 3sat algorithms
def run_sat_experiments():
    print("Running 100 SAT Experiments...")
    results = {alg: {"times": [], "quality": []} for alg in ["DPLL", "GSAT", "7/8-Approx", "Random Round"]}
    
    for _ in range(100):
        clauses, var_list = generate_3sat_instance()
        
        # DPLL (Returns True/False)
        start = time.perf_counter()
        sat, _ = dpll(clauses, {})
        results["DPLL"]["times"].append(time.perf_counter() - start)
        results["DPLL"]["quality"].append(1.0 if sat else 0.0)

        # GSAT
        start = time.perf_counter()
        _, count = GSAT_for_MAX3SAT(clauses, var_list, max_flips=100, max_tries=10)
        results["GSAT"]["times"].append(time.perf_counter() - start)
        results["GSAT"]["quality"].append(count / len(clauses))

        # 7/8 Approx
        start = time.perf_counter()
        _, count = seven_eight_approx(clauses, var_list)
        results["7/8-Approx"]["times"].append(time.perf_counter() - start)
        results["7/8-Approx"]["quality"].append(count / len(clauses))

        # Randomized Rounding 
        start = time.perf_counter()
        #set probability to 0.7 for all var to simulate an LP bias
        prob = {var: 0.7 for var in var_list}
        _, count = random_round(clauses, var_list, prob)
        results["Random Round"]["times"].append(time.perf_counter() - start)
        results["Random Round"]["quality"].append(count / len(clauses))

    return results

# print results
def print_stats(name, data_dict):
    print(f"\n=== {name} Statistics ===")
    print(f"{'Algorithm':<12} | {'Metric':<10} | {'Avg':<8} | {'Median':<8} | {'Min':<8} | {'Max':<8}")
    print("-" * 65)
    for alg, data in data_dict.items():
        for metric in ["times", "values" if "Knapsack" in name else "quality"]:
            vals = data[metric]
            label = "Time (s)" if metric == "times" else "Quality"
            print(f"{alg:<12} | {label:<10} | {statistics.mean(vals):.4f} | {statistics.median(vals):.4f} | {min(vals):.4f} | {max(vals):.4f}")



def run_tsp_experiment(file_path):
    # 1. Read the file instead of writing it down
    coords = load_tsp_file(file_path)
    
    # The rest of the logic remains the same
    nodes = list(coords.keys())

    if file_path == "CS 306/att532.tsp":
        optimal_val = 27686  # From TSPLIB Symmetric TSPs
    elif file_path == "CS 306/a280.tsp":
        optimal_val = 2579
        #can add more elif for the optimal value if testing more tsp files
    
    # Pre-build edges using the ATT and EUC formula
    edges = []
    for i in range(len(nodes)):
        for j in range(i + 1, len(nodes)):
            u, v = nodes[i], nodes[j]

            #the .tsp files have different distance formula
            if file_path == "CS 306/att532.tsp":
                w = get_dist_att(coords[u], coords[v])
            elif file_path == "CS 306/a280.tsp":
                w= get_dist_euc(coords[u], coords[v])
            #can add more elif if using more files
            
            edges.append((w, u, v))
    
    results = {"2-Approx": {"times": [], "quality": []}}
    
    for i in range(20):
        current_nodes = nodes[i:] + nodes[:i]
        start = time.perf_counter()
        _, cost = approx_tsp_tour(current_nodes, edges)
        results["2-Approx"]["times"].append(time.perf_counter() - start)
        results["2-Approx"]["quality"].append(cost / optimal_val)
        
    return results
#function to load the tsp file
def load_tsp_file(filename):
    coords = {}
    with open(filename, 'r') as f:
        lines = f.readlines()
        
        start_reading = False
        for line in lines:
            line = line.strip()
            if line == "NODE_COORD_SECTION":
                start_reading = True
                continue
            if line == "EOF" or line == "-1":
                break
            
            if start_reading:
                parts = line.split()
                if len(parts) >= 3:
                    node_id = int(parts[0])
                    x = float(parts[1])
                    y = float(parts[2])
                    coords[node_id] = (x, y)
    return coords

#distance formula for att532
def get_dist_att(c1, c2):
    """Specific distance formula for the att532 TSPLIB instance (ATT)."""
    xd = c1[0] - c2[0]
    yd = c1[1] - c2[1]
    rij = math.sqrt((xd * xd + yd * yd) / 10.0)
    tij = int(rij + 0.5)
    
    if tij < rij:
        return tij + 1
    else:
        return tij
    
#distance formula for a280
def get_dist_euc(c1, c2):
    """Standard 2D Euclidean distance (EUC_2D) used by a280."""
    xd = c1[0] - c2[0]
    yd = c1[1] - c2[1]
    # Calculate straight-line distance and round to the nearest integer
    return int(math.sqrt(xd * xd + yd * yd) + 0.5)



#start the experiments
if __name__ == "__main__":
    k_results = run_knapsack_experiments()
    s_results = run_sat_experiments()
    t_results = run_tsp_experiment("CS 306/att532.tsp")
    t1_results = run_tsp_experiment("CS 306/a280.tsp")

    
    print_stats("Knapsack", k_results)
    print_stats("SAT", s_results)
    print_stats("TSP att532", t_results)
    print_stats("TSP a280", t1_results)