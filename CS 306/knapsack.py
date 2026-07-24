# Maximum 0-1 Knapsack:
'''
finds the highest total value of items that fits within a weight 
capacity \(W\), where each item is either fully taken (1) or left (0).
'''

import math

'''(a) The O(nW ) dynamic programming algorithm for Maximum 0-1 Knapsack 
that we discussed in CS305.

Given: budget B, set of items, each item i has a value V_i and cost C_i
Objective: Choose a subset S of items such that Sum(i in S) of V_i is
            maximized and sum(i in S) of C_i <= B

- Define optimal substructure
- define value function recursively 
- compute value function base case first
- construct a solution        

i = item we're at
v_i = value of item i
w_i = weight of item i
F = table
W= capacity/budget we're given
            
'''
#weight = lists of costs
#values = values of item
#n= number of items
def knapsack(W, weights, values, n):
    #initialize the table F with enough space
    F = [[0 for w in range(W + 1)] for i in range(n + 2)]
    
    #base case: 
    #for w = 0 to W, F[n+1,w] = 0
    for w in range (0, W+1):
        F[n+1][w] = 0
    #for i = 1 to n+1, F[i,0] = 0
    for i in range (1,n+2):
        F[i][0] = 0

    #recursive:
    #for i = n down to 1
    for i in range (n, 0, -1):
        #for w = 0 to W
        for w in range (0, W+1):
            w_i = weights[i-1]
            v_i = values[i-1]
            #if w_i <= w
            if w_i <= w:
                #F[i,w] = max(F[i+1,w-w_i]+v_i, F[i+1,w])
                F[i][w] = max(F[i+1][w-w_i]+v_i, F[i+1][w])
                
            #else F[i,w] = F[i+1,w]
            else:
                F[i][w] = F[i+1][w]
            
    #return F[1,W] #value of the optimal solution
    return F[1][W]


#(b) The O(n2 · v(a_max)) dynamic programming algorithm from the textbook based on the MinCost
#version of the problem.

def knapsack_min_cost(W, weights, values, n):
    # Calculate the upper bound of possible values
    max_val = max(values)
    total_possible_value = n * max_val
    
    # Initialize table F with infinity (since we are minimizing cost)
    # Dimensions: (n + 2) rows x (total_possible_value + 1) columns
    inf = float('inf')
    F = [[inf for v in range(total_possible_value + 1)] for i in range(n + 2)]
    
    # base case:
    # For all values v, if value is 0, cost is 0
    for i in range(1, n + 2):
        F[i][0] = 0
    # For all items n+1, if value > 0, cost is infinity
    for v in range(1, total_possible_value + 1):
        F[n + 1][v] = inf

    # recursive:
    # for i = n down to 1
    for i in range(n, 0, -1):
        # for v = 1 to total_possible_value
        for v in range(1, total_possible_value + 1):
            w_i = weights[i - 1]
            v_i = values[i - 1]
            
            # if we take the item, we need to reach value (v - v_i)
            # we use max(0, v - v_i) to handle cases where item value exceeds target
            take_val = max(0, v - v_i)
            
            # F[i,v] = min(cost of taking item i, cost of skipping item i)
            F[i][v] = min(F[i + 1][take_val] + w_i, F[i + 1][v])

    #Find the largest value v such that F[1][v] <= W
    optimal_value = 0
    for v in range(total_possible_value, -1, -1):
        if F[1][v] <= W:
            optimal_value = v
            break
            
    return optimal_value



#(c) The greedy 2-approximation for Maximum Knapsack from the textbook.
'''
- Sort: Sort all items in descending order of their value-to-weight ratios (v_i/w_i).
- Greedy Set (s_1): Add items to the knapsack in sorted order as long as they fit. Let the total value be V_1
- Maximum Item (s_2): Find the single item with the highest value (v_max).
- Result: Return max(V_1,v_max)


'''
def knapsack_greedy(W, weights, values, n):
    # Create a list of items with their density, weight, and value
    items = []
    for i in range(n):
        # We store original indices to keep track of items
        items.append({
            'density': values[i] / weights[i],
            'w': weights[i],
            'v': values[i]
        })

    #sort items in descending order
    items.sort(key=lambda x: x['density'], reverse = True)

    # Compute Candidate 1: Greedy density-based value
    greedy_value = 0
    current_weight = 0
    for item in items:
        if current_weight + item['w'] <= W:
            greedy_value += item['v']
            current_weight += item['w']

    # Compute Candidate 2: The most valuable single item that fits
    max_single_v = 0
    for i in range(n):
        if weights[i] <= W:
            if values[i] > max_single_v:
                max_single_v = values[i]

    # Return the maximum of the two candidates
    # This comparison guarantees the 2-approximation
    return max(greedy_value, max_single_v)


#(d) The FPTAS for Maximum Knapsack based on scaling with the optimal dynamic programming
#algorithm from (2) above
'''
A scheme that each algorithm runs in O(n^(k)(1/e)^d) time 
and returns a solution within (1-e) of optimal

- Given: an error tolerance, e
- scaling factor(F) = (e * v_max) / n -> scale by F
- round value: for evry item, create a new value
                v_i'=floor(v_i/F)
- run min-cost DP on scaled number
v_max= value of the most expensive item
e = epsilon
'''
def knapsack_FPTAS(W, weights, values, n, e):
    v_max = max(values)
    F = (e * v_max) / n

    #scale values by F
    scaled_values = []
    for v in values:
        scaled_values.append(int(math.floor(v/F)))

    #run min-cost dp from (b) on scaled values
    scaled_optimal = knapsack_min_cost(W,weights, scaled_values, n)

    #return the result scaled back up
    #the (1-e) approximation
    return int(scaled_optimal * F)

