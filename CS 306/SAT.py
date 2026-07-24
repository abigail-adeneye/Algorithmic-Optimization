#Satisfiability
import random


#(a) The DPLL algorithm for SAT
'''
apply unit propagation until no more simplification arepossible
- base case: emply formula- satifiable
            fomula contains an empty clause- unsatisfiable
- if a clause has only one literal, set to true
- backtrack: choose an unassigned value and give a truth value
- recursion- recursively call dpll with the assignent
            - -f it fails, backtrack and try the opposite truth value
'''
def dpll(clauses, assignment):
    #apply unit propagation
    clauses, assignment = unit_propagation(clauses, assignment)

    #base case
    #empty formula
    if not clauses:
        return True, assignment
    #empty clause- all literals in a clause were falsified
    for c in clauses:
        if len(c) == 0:
            return False, None
        
    #choose a literal from the first clause and give a truth value
    #then false if it fails
    var = abs(next(iter(clauses[0])))
    
    for val in [True, False]:
        trial_assignment = assignment.copy()
        trial_assignment[var] = val
        
        # Create a simplified formula for this choice:
        # If val is True, satisfy 'var' (remove clauses with var, remove -var from others)
        # If val is False, satisfy '-var' (remove clauses with -var, remove var from others)
        if val:
            literal = var
        else:
            literal = -var
        new_clauses = []
        for c in clauses:
            if literal not in c:
                # If -literal is in the clause, it is removed (it's 'False')
                # If -literal is NOT in the clause, c stays the same
                simplified_clause = c - {-literal} 
                new_clauses.append(simplified_clause)
        
        satisfied, final_assignment = dpll(new_clauses, trial_assignment)
        if satisfied:
            return True, final_assignment

    return False, None
#does the unit propagation     
def unit_propagation(clauses, assignment):
    while True:
        #find a unit clause- one literal
        single_lit = None
        for c in clauses:
            if len(c) == 1:
                single_lit = next(iter(c))
                break
                
        #if no unit clause, we're done
        if single_lit == None:
            break

        #update assignment
        if single_lit > 0:
            var, val = (single_lit, True)
        else:
            var, val = (-single_lit, False)
        assignment[var] = val

        #simplify the formula
        new_clauses = []
        for c in clauses:
            if single_lit not in c:
                simplified_clause = c - {-single_lit} 
                new_clauses.append(simplified_clause)
        
        clauses = new_clauses

        #if we hit an empty clause, stop and return to dpll tobacktrak
        empty_clause = False
        for c in clauses:
            if len(c) == 0:
                empty_clause = True
                break
        
        if empty_clause:
            break

    return clauses, assignment



#(b) GSAT for MAX3SAT
'''
max3sat: what is the max # of clauses we can satisfy where each clause has 3 distinct literals
1. Start with a random truth assignment
2. Repeatedly choose a variable to flip that increases the number of satisfied clauses.
3. After a certain number of flips, restart with a new random truth assignment.
4. Return the best truth assignment discovered
'''
def GSAT_for_MAX3SAT(clauses, var_list, max_flips, max_tries):
    #track the best assignment found across all tries
    best_ass = None
    max_satisfied = -1
    for _ in range(max_tries):
        #start with a random truth assignment
        assignment = {var:random.choice([True, False]) for var in var_list}    
                    
        for _ in range(max_flips):
            #check the number of satisfied clause with current assignment 
            count = count_satisfied(clauses, assignment)

            # if count is better, update best_ass and max_sat
            if count > max_satisfied:
                max_satisfied = count
                best_ass = assignment.copy()
            
            #if everything is satisfied, we can just stop and use this assignment
            if count == len(clauses):
                return best_ass, max_satisfied

            #find the best variable to flip
            best_var = [] #best variable to flip
            max_gain = -float('inf')

            for var in var_list:
                #check the gain-> count after flip- count
                assignment[var] = not assignment[var]
                new_count = count_satisfied(clauses, assignment)
                gain = new_count - count
                assignment[var] = not assignment[var] # Flip back to restore state

                if gain > max_gain:
                    max_gain = gain
                    best_var = [var]
                elif gain == max_gain:
                    best_var.append(var)


            #pick one of the best flips randomly
            var_to_flip = random.choice(best_var)
            assignment[var_to_flip] = not assignment[var_to_flip] 

    return best_ass, max_satisfied #return the best assignment found so far and the count 

#gets the number of satisfied clauses 
def count_satisfied(clauses, assignment):
    count = 0

    for clause in clauses:
        for literal in clause:
            var = abs(literal)
            val = assignment[var]
            # Clause is true if (positive literal and True) or (negative literal and False)
            if (literal > 0 and val) or (literal < 0 and not val):
                count += 1
                break # Move to next clause once one literal makes this one True
    return count




#(c) The simple randomized 7/8 approximation algorithm for MAX3SAT.
'''
In 3sat, for a clause to be false, every literal in that clause is set to false
- each literal is set to True/False with 1/2 probability.
    the prob that an specific literal fails to satisfy the clause is 1/2
- since 3 literals are distinct, the prob that all 3 fails is 
    (1/2) * (1/2) * (1/2) = 1/8
- prob that the clause is satisfied is 1-(1/8) = 7/8

CODE PART
- for every variable in the formula, toss a fair coin 
    - if heads, set the variabe to true 
    - else false
- so every variable is assigned independently with 50% prob
- i can use my count_satisfied function to check how many clauses are satisfied
'''
def seven_eight_approx(clauses, var_list):
    # Assign True/False randomly once
    assignment = {var: random.choice([True, False]) for var in var_list}
    
    # Count how many are satisfied
    count = count_satisfied(clauses, assignment)
    
    return assignment, count
    



#(d) Randomized Rounding for MAX3SAT
'''
- Translate the MAX-SAT instance into an Integer Linear Program.
- Relax the variables x_i in {0,1} to y_i in {0,1}
- solve lp to get fractional values for each variable
    - find values for y_i that maximize the # of satisfied clause
- round each var x_i to 1 with prob = fractional value y_i

'''
def random_round(clauses, var_list, prob = None):
    #If probabilities (y_i) are not provided from an LP solver, 
    #we default to 0.5 (which makes it identical to 7/8-approx).
    
    # If no LP weights provided, assume 0.5 for all
    if prob is None:
        prob = {var: 0.5 for var in var_list}
    
    assignment = {}
    for var in var_list:
        # Rounding: Set to True with probability p
        p = prob[var]
        if random.random() < p:
            assignment[var] = True
        else:
            assignment[var] = False
            
    # Count satisfied clauses
    count = count_satisfied(clauses, assignment)
    
    return assignment, count







#test dpll
'''
test_clauses = [{1},{-1,2},{-1,-3,4},{-2,3},{1,4}]
is_sat, result = dpll(test_clauses, {})

if is_sat:
    print(f"Satisfiable! Assignment: {result}")
else:
    print("Unsatisfiable")

'''

#test GSAT
'''
# Formula: (x1 or x2 or x2) AND (not x1 or x2 or x2)
# Note: Using 3 literals per clause for MAX-3SAT format
test_clauses = [{1, 2, 2}, {-1, 2, 2}]
vars_list = [1, 2]

best_ass, count = GSAT_for_MAX3SAT(test_clauses, vars_list, max_flips=10, max_tries=5)
print(f"Satisfied {count}/{len(test_clauses)} clauses.")
print(f"Best Assignment: {best_ass}")
'''