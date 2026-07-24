''' Kruskal’s algorithm for Minimum Spanning Tree with your own
  Disjoint-Set implementation using union by rank with path compression.
'''

#disjoint set implementation

#Initializes a new set for element x where x is its own parent 
# with rank 0
def make_set(x, parent, rank):
    parent[x] = x
    rank[x] = 0


#Combines the two sets containing x and y into a single set
def union(x,y,parent,rank):
    return link(find_set(x, parent),find_set(y, parent), parent, rank)

# Helper for UNION: Attaches the smaller rank tree to the 
# larger rank tree
def link(x, y, parent, rank):
    if x == y:
        return False
    if rank[x] > rank[y]:
        parent[y] = x
    else:
        parent[x] = y
        if rank[x] == rank[y]:
            rank[y] += 1
    return True

#Returns the root of the set containing x and 
# flattens the tree through Path Compression
def find_set(x,parent):
    if x != parent[x]: #not the root
        # Path Compression logic
        parent[x] = find_set(parent[x], parent) #the root becomes the parent
    return parent[x] #return the root

#kruskal algorithm
'''
pg 631 - intro to alg
Finds the subset of edges that connects all vertices with minimum total weight
MST-KRUSKAL(G, w)
  A = empty set
  for each vertex v in G.V
      MAKE-SET(v)
  sort the edges in E into nondecreasing order by weight w
  for each edge (u, v) in G.E, taken in nondecreasing order by weight 
      if FIND-SET(u) != FIND-SET(v)
          A = A union {(u, v)}
          UNION(u, v)
  return A
G= vertices, w = edges, A = mst
'''
def MST_kruskal(vertices, edges):
    # A = empty set
    A = []
    total_weight = 0
    
    # for each vertex v in G.V: MAKE-SET(v)
    parent = {}
    rank = {}
    for v in vertices:
        make_set(v, parent, rank)
    
    # sort the edges of G.E into nondecreasing order by weight w
    edges.sort()
    
    # for each edge (u, v) in G.E, taken in nondecreasing order by weight 
    for weight, u, v in edges:
        # if FIND-SET(u) != FIND-SET(v)
        if find_set(u, parent) != find_set(v, parent):
            # A = A union {(u, v)}
            A.append((u, v, weight))
            total_weight += weight
            
            # UNION(u, v)
            union(u, v, parent, rank)
            
    # return A
    return A, total_weight






'''(b) The Rosenkrantz, Lewis, and Stearns 2-approximation for 
 TSP with Triangle Inequality
pg 1112 - intro to alg
 APPROX-TSP-TOUR(G, c)
1 select a vertex r in G.V to be a “root” vertex
2 compute a minimum spanning tree T for G from root r
    using MST-Kruskal(G, c, r)
3 let H be a list of vertices, ordered according to when they are first visited
    in a preorder tree walk of T
4 return the hamiltonian cycle H

G = complete undirected graph- vertices, c= cost/weight- edges
'''

def approx_tsp_tour(vertices, edges):

    # 1. select a vertex r ∈ G.V to be a "root" vertex
    if not vertices:
        return []
    root = vertices[0]

    # 2. compute a minimum spanning tree T for G from root r
    # using  kruskal function
    mst_edges, _ = MST_kruskal(vertices, edges)
    
    # Build adjacency list representation of MST T for the walk
    adj = {v: [] for v in vertices}
    for u, v, weight in mst_edges:
        adj[u].append(v)
        adj[v].append(u)

    # 3. let H be a list of vertices, ordered according to when they 
    # are first visited in a preorder tree walk of T
    H = []
    visited = set()

    def preorder_walk(u):
        visited.add(u)
        H.append(u)
        # Visit neighbors in the order they were added to the adjacency list
        for v in adj[u]:
            if v not in visited:
                preorder_walk(v)

    preorder_walk(root)

    # 4. return the hamiltonian cycle H
    # (In TSP, close the loop by returning to the root)
    if H:
        H.append(root)

    #get the tour cost
    tour_cost = 0
    #  need a way to look up the weight/distance between cities
    # If edges is a list of (weight, u, v), create a lookup dictionary first
    dist_lookup = {}
    for w, u, v in edges:
        dist_lookup[tuple(sorted((u, v)))] = w
        
    for i in range(len(H) - 1):
        u, v = H[i], H[i+1]
        tour_cost += dist_lookup[tuple(sorted((u, v)))]

    return H, tour_cost # Return both the path and the cost
        


