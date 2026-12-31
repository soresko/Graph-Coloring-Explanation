graph coloring with a genetic algorithm: explanation
1. the problem
in graph coloring we give a color to every vertex of a graph, and two vertices that are connected by an edge must not get the same color. the goal is to use as few colors as possible. the smallest possible number of colors is called the chromatic number. finding it exactly is a hard problem (np-hard), so a heuristic like a genetic algorithm is a good way to get a very good answer, but it can only give an approximation of the chromatic number.
2. the idea of a genetic algorithm
a genetic algorithm copies the idea of evolution. we have a population of possible solutions, we give every solution a score (fitness), the better ones are chosen more often to be parents, the parents are mixed to make children (crossover), the children are changed a little by chance (mutation), and the children become the next generation. after many generations the population gets better and better.
3. input and output
input: the number of vertices n and the list of edges. the vertices are numbered from 0 to n-1. the program has six built-in test graphs, and it can also read a graph from a text file, which is given as a command line argument: python graph_coloring_ga.py my_graph.txt
the file format is simple. the first line is n and every other line is one edge with two numbers. for example a cycle with 5 vertices is written like this:
5
0 1
1 2
2 3
3 4
4 0

output: for every graph the program prints the number of colors found (the approximate chromatic number), the color of every vertex, a check that the coloring is valid, the number of generations, the running time, and the best fitness of every generation.
4. how every part of the algorithm is made
encoding of a chromosome: a chromosome is a list of length n and the number at place i is the color of vertex i. for example [0, 1, 2, 0] means that vertex 0 has color 0, vertex 1 has color 1, vertex 2 has color 2 and vertex 3 has color 0. this is the simplest way and every list is a complete coloring, so crossover and mutation can never make a broken chromosome.
fitness function: the fitness is the number of bad edges, which are edges where both ends have the same color. so lower is better and 0 means that the coloring is valid. i chose this because it is simple, it is fast to calculate, and it gives a smooth score: a coloring with one bad edge is better than one with five, so the algorithm can see that it is getting closer.
initial population: 100 chromosomes where every vertex gets a random color between 0 and k-1.
selection: tournament selection with size 3. three random chromosomes are chosen and the one with the lowest fitness (the fewest bad edges) wins and becomes a parent. it is simple, it does not need any scaling of the scores, and the size 3 gives a good push towards the better ones while the weak ones still have a small chance, so the population does not become the same too early.
crossover: single point crossover with rate 0.8. a random cut point is chosen, the first child takes the colors before the point from parent 1 and the rest from parent 2, and the second child does the opposite. in 20 percent of the cases the parents are just copied. since every gene is the color of one vertex, a part of the list is a part of the graph, so the children keep good colored parts of the parents.
mutation: there are two kinds. the first one gives every gene a chance of 0.03 to get a new random color, and this keeps the variety in the population. the second one is a bit smarter: with chance 0.5 the program takes one bad edge, chooses one of its two vertices and gives it a new random color. random mutation alone is slow because most of the changes touch vertices that are already fine, so the second kind concentrates the changes where the problem is.
elitism: the 2 best chromosomes of a generation go to the next one without any change, so the best result found can never be lost.
stopping conditions: the algorithm for one number of colors stops when (1) a valid coloring is found (fitness 0), (2) the best fitness did not become better for 100 generations in a row, or (3) 300 generations are reached.
5. how the number of colors is made smaller
a genetic algorithm works with a fixed number of colors k, so the program tries to lower k step by step. it starts with k = maximum degree + 1, because a valid coloring with that many colors always exists. whenever the algorithm finds a valid coloring, the program counts how many colors the coloring really uses (it can be less than k), and tries again with one color less than that. when the algorithm can not find a valid coloring for some k, the program stops and gives the last valid coloring as the answer. the colors in the final answer are renamed to 0, 1, 2, ... and the answer is checked again with a separate function, is_valid_coloring, that looks at every edge.
6. the parameters and why
population size 100: big enough to have variety and small enough to be fast for these graphs.
crossover rate 0.8: a high value is normal, because crossover is the main way to mix good parts, but some parents are kept as they are.
mutation rate 0.03 per gene: small, so that a good chromosome is not destroyed, but big enough that new colors keep coming in. the second mutation (on bad edges) happens in half of the children.
tournament size 3, elite 2: explained above.
maximum generations 300 and stall limit 100: the graphs are small, so most successful runs end in less than 30 generations. the stall limit stops the failed tries early, which saves a lot of time, because trying to use too few colors can never succeed.
the random seed is fixed (42), so the results are the same every time the program runs. without the seed the numbers of generations would change a little from run to run.
7. test graphs and results
i tested the program on six graphs: a small graph with 6 vertices, the complete graph k6, the petersen graph (10 vertices, a famous graph), the grotzsch graph (11 vertices, it has no triangle but needs 4 colors, so it is a little harder), and two random graphs with 30 and 50 vertices. these are the results of one run:
small graph: known chromatic number 3, found 3, 103 generations in total, 0.04 seconds.
complete graph k6: known 6, found 6, 103 generations, 0.05 seconds.
petersen graph: known 3, found 3, 105 generations, 0.04 seconds.
grotzsch graph: known 4, found 4, 104 generations, 0.04 seconds.
random graph, 30 vertices and 86 edges: chromatic number not known, found 4, 228 generations, 0.17 seconds.
random graph, 50 vertices and 113 edges: chromatic number not known, found 4, 224 generations, 0.21 seconds.
for the four graphs where we know the chromatic number, the program found exactly that number and every coloring was checked as valid. the numbers of generations are around 100 because a big part of them is the last failed try (one color less than the best, which can not work), that always runs for the 100 generations of the stall limit.
8. what the results show and the limits
on the tiny graphs a valid coloring is often found in the first generation or the second one, because a random population of 100 chromosomes already contains a good one when the graph is so small. the real work of the algorithm can be seen on the random graphs. there the best fitness goes down from 13 bad edges to 0 over 25 generations, as it is printed in the output.
the result is an approximation. if the algorithm finds a valid coloring with 4 colors, we know for sure that 4 colors are enough, but if it fails with 3 colors, that does not prove that 3 colors are impossible, it only means that it did not find one. for the random graphs we do not know the real chromatic number, so we can not say that 4 is the best possible. for the other four graphs the answer matches the known value. for much bigger or harder graphs, the population size and the number of generations may need to be bigger.
9. how to run
no extra package is needed, only python 3. run python graph_coloring_ga.py to test the six built-in graphs, or python graph_coloring_ga.py my_graph.txt to color your own graph. if the file can not be read, the program shows a message and stops.
10. code: graph_coloring_ga.py
# graph coloring with a genetic algorithm
# goal: color the vertices of a graph with as few colors as possible,
# so that no two vertices that share an edge get the same color
#
# how to run:
#   python graph_coloring_ga.py             -> runs the built-in test graphs
#   python graph_coloring_ga.py my_graph.txt -> runs your own graph
#
# input file format (vertices are numbered from 0):
#   first line: the number of vertices n
#   every next line: one edge written as two numbers, for example   0 3
 
import random
import sys
import time
 
# ---------- parameters of the genetic algorithm ----------
population_size = 100      # how many solutions live in one generation
crossover_rate = 0.8       # chance that two parents are mixed
mutation_rate = 0.03       # chance that one gene (one vertex color) is changed randomly
conflict_mutation_rate = 0.5   # chance to also fix one bad edge on purpose
tournament_size = 3        # how many solutions fight in one tournament
elite_count = 2            # the best solutions that go to the next generation untouched
max_generations = 300      # stop after this many generations
stall_limit = 100          # stop if the best result did not improve for this many generations
 
 
# ---------- graph helpers ----------
def read_graph(path):
    # reads the graph from a text file, format is explained at the top
    with open(path, "r") as file:
        lines = [line.split() for line in file if line.strip() != ""]
    n = int(lines[0][0])
    edges = []
    for a, b in lines[1:]:
        edges.append((int(a), int(b)))
    return n, edges
 
 
def max_degree(n, edges):
    degree = [0] * n
    for a, b in edges:
        degree[a] += 1
        degree[b] += 1
    return max(degree)
 
 
def is_valid_coloring(edges, colors):
    # checks every edge, no two neighbors may have the same color
    for a, b in edges:
        if colors[a] == colors[b]:
            return False
    return True
 
 
# ---------- parts of the genetic algorithm ----------
# chromosome = a list of length n, the number at place i is the color of vertex i
 
def fitness(chromosome, edges):
    # fitness = number of bad edges (both ends have the same color)
    # lower is better, 0 means the coloring is valid
    bad = 0
    for a, b in edges:
        if chromosome[a] == chromosome[b]:
            bad += 1
    return bad
 
 
def make_population(n, k):
    # random solutions, every vertex gets a random color from 0 to k-1
    population = []
    for _ in range(population_size):
        population.append([random.randrange(k) for _ in range(n)])
    return population
 
 
def tournament(population, scores):
    # pick a few random solutions and return the best one of them
    chosen = random.sample(range(len(population)), tournament_size)
    winner = min(chosen, key=lambda i: scores[i])
    return population[winner]
 
 
def crossover(parent1, parent2):
    # single point crossover: the children take the first part from one parent
    # and the rest from the other parent
    if len(parent1) > 1 and random.random() < crossover_rate:
        point = random.randint(1, len(parent1) - 1)
        child1 = parent1[:point] + parent2[point:]
        child2 = parent2[:point] + parent1[point:]
        return child1, child2
    return parent1[:], parent2[:]
 
 
def mutate(chromosome, edges, k):
    # 1. random mutation: some vertices get a new random color (keeps variety)
    for i in range(len(chromosome)):
        if random.random() < mutation_rate:
            chromosome[i] = random.randrange(k)
 
    # 2. conflict mutation: take one bad edge and recolor one of its ends
    if random.random() < conflict_mutation_rate:
        bad_edges = [(a, b) for a, b in edges if chromosome[a] == chromosome[b]]
        if bad_edges:
            a, b = random.choice(bad_edges)
            vertex = random.choice([a, b])
            chromosome[vertex] = random.randrange(k)
 
 
def run_ga(n, edges, k):
    # tries to find a valid coloring that uses at most k colors
    # returns: best chromosome, its fitness, best fitness of each generation, generations used
    population = make_population(n, k)
    history = []
    best = None
    best_score = None
    stall = 0
    generation = 0
 
    for generation in range(1, max_generations + 1):
        scores = [fitness(c, edges) for c in population]
        order = sorted(range(len(population)), key=lambda i: scores[i])
        generation_best = scores[order[0]]
        history.append(generation_best)
 
        if best_score is None or generation_best < best_score:
            best_score = generation_best
            best = population[order[0]][:]
            stall = 0
        else:
            stall += 1
 
        # stopping rules: valid coloring found, or no progress for a long time
        if best_score == 0 or stall >= stall_limit:
            break
 
        # next generation: keep the elite, then fill the rest with children
        new_population = [population[i][:] for i in order[:elite_count]]
        while len(new_population) < population_size:
            parent1 = tournament(population, scores)
            parent2 = tournament(population, scores)
            child1, child2 = crossover(parent1, parent2)
            mutate(child1, edges, k)
            mutate(child2, edges, k)
            new_population.append(child1)
            if len(new_population) < population_size:
                new_population.append(child2)
        population = new_population
 
    return best, best_score, history, generation
 
 
# ---------- finding the smallest number of colors ----------
def solve(name, n, edges):
    print("=" * 60)
    print(f"graph: {name}  ({n} vertices, {len(edges)} edges)")
    start_time = time.time()
 
    if len(edges) == 0:
        print("no edges, one color is enough")
        return
 
    # we start with max degree + 1 colors, a valid coloring always exists with that many
    # every time the ga succeeds we try again with fewer colors
    k = max_degree(n, edges) + 1
    best_valid = None
    best_history = None
    total_generations = 0
 
    while k >= 1:
        chromosome, score, history, generations = run_ga(n, edges, k)
        total_generations += generations
        if score == 0:
            used = len(set(chromosome))
            print(f"  k = {k}: valid coloring found in {generations} generations "
                  f"(uses {used} colors)")
            best_valid = chromosome
            best_history = history
            k = used - 1          # next try: one color less than we really used
        else:
            print(f"  k = {k}: failed, best result still has {score} bad edges "
                  f"({generations} generations)")
            break
 
    seconds = time.time() - start_time
    print()
 
    if best_valid is None:
        print("the algorithm did not find a valid coloring")
        return
 
    # rename the colors to 0, 1, 2, ... so the output is clean
    names = {}
    colors = []
    for c in best_valid:
        if c not in names:
            names[c] = len(names)
        colors.append(names[c])
 
    print("number of colors found (approx. chromatic number):", len(names))
    print("color of every vertex:")
    for vertex in range(n):
        print(f"  vertex {vertex} -> color {colors[vertex]}")
    print("coloring is valid:", is_valid_coloring(edges, colors))
    print("total generations (all tries):", total_generations)
    print(f"running time: {seconds:.2f} seconds")
    print("best fitness in each generation (last successful try):")
    print(" ", best_history)
 
 
# ---------- test graphs ----------
def small_graph():
    # 6 vertices with a triangle inside, needs 3 colors
    return 6, [(0, 1), (1, 2), (0, 2), (2, 3), (3, 4), (4, 5), (3, 5), (1, 4)]
 
 
def complete_graph(n):
    # every vertex is connected to all others, needs exactly n colors
    return n, [(a, b) for a in range(n) for b in range(a + 1, n)]
 
 
def petersen_graph():
    # famous graph with 10 vertices, chromatic number is 3
    edges = []
    for i in range(5):
        edges.append((i, (i + 1) % 5))          # outer cycle
        edges.append((i, i + 5))                # spokes
        edges.append((5 + i, 5 + (i + 2) % 5))  # inner star
    return 10, edges
 
 
def grotzsch_graph():
    # 11 vertices, has no triangles but still needs 4 colors, so it is a hard little graph
    edges = []
    for i in range(5):
        edges.append((i, (i + 1) % 5))          # a cycle of 5
        edges.append((5 + i, (i + 1) % 5))      # shadow vertex i touches the neighbors of i
        edges.append((5 + i, (i + 4) % 5))
        edges.append((5 + i, 10))               # and the last vertex
    return 11, edges
 
 
def random_graph(n, chance, seed):
    # random graph, every possible edge exists with the given chance
    rng = random.Random(seed)
    edges = [(a, b) for a in range(n) for b in range(a + 1, n) if rng.random() < chance]
    return n, edges
 
 
def main():
    random.seed(42)   # same results every run
 
    # own graph from a file
    if len(sys.argv) > 1:
        try:
            n, edges = read_graph(sys.argv[1])
        except (OSError, ValueError, IndexError) as error:
            print("could not read the graph file:", error)
            return
        solve(sys.argv[1], n, edges)
        return
 
    # built-in test graphs
    tests = [
        ("small graph", small_graph()),
        ("complete graph k6", complete_graph(6)),
        ("petersen graph", petersen_graph()),
        ("grotzsch graph", grotzsch_graph()),
        ("random graph (30 vertices)", random_graph(30, 0.2, 1)),
        ("random graph (50 vertices)", random_graph(50, 0.1, 2)),
    ]
    for name, (n, edges) in tests:
        solve(name, n, edges)
 
 
main()
11. output of the program
this is the real output of one run. to keep it short, the color of every vertex is not printed for the two random graphs here (the program prints it).
============================================================
graph: small graph  (6 vertices, 8 edges)
  k = 4: valid coloring found in 1 generations (uses 4 colors)
  k = 3: valid coloring found in 1 generations (uses 3 colors)
  k = 2: failed, best result still has 2 bad edges (101 generations)
 
number of colors found (approx. chromatic number): 3
color of every vertex:
  vertex 0 -> color 0
  vertex 1 -> color 1
  vertex 2 -> color 2
  vertex 3 -> color 0
  vertex 4 -> color 2
  vertex 5 -> color 1
coloring is valid: True
total generations (all tries): 103
running time: 0.04 seconds
best fitness in each generation (last successful try):
  [0]
============================================================
graph: complete graph k6  (6 vertices, 15 edges)
  k = 6: valid coloring found in 2 generations (uses 6 colors)
  k = 5: failed, best result still has 1 bad edges (101 generations)
 
number of colors found (approx. chromatic number): 6
color of every vertex:
  vertex 0 -> color 0
  vertex 1 -> color 1
  vertex 2 -> color 2
  vertex 3 -> color 3
  vertex 4 -> color 4
  vertex 5 -> color 5
coloring is valid: True
total generations (all tries): 103
running time: 0.05 seconds
best fitness in each generation (last successful try):
  [1, 0]
============================================================
graph: petersen graph  (10 vertices, 15 edges)
  k = 4: valid coloring found in 1 generations (uses 4 colors)
  k = 3: valid coloring found in 2 generations (uses 3 colors)
  k = 2: failed, best result still has 3 bad edges (102 generations)
 
number of colors found (approx. chromatic number): 3
color of every vertex:
  vertex 0 -> color 0
  vertex 1 -> color 1
  vertex 2 -> color 2
  vertex 3 -> color 0
  vertex 4 -> color 2
  vertex 5 -> color 2
  vertex 6 -> color 2
  vertex 7 -> color 0
  vertex 8 -> color 1
  vertex 9 -> color 1
coloring is valid: True
total generations (all tries): 105
running time: 0.04 seconds
best fitness in each generation (last successful try):
  [2, 0]
============================================================
graph: grotzsch graph  (11 vertices, 20 edges)
  k = 6: valid coloring found in 1 generations (uses 5 colors)
  k = 4: valid coloring found in 1 generations (uses 4 colors)
  k = 3: failed, best result still has 1 bad edges (102 generations)
 
number of colors found (approx. chromatic number): 4
color of every vertex:
  vertex 0 -> color 0
  vertex 1 -> color 1
  vertex 2 -> color 2
  vertex 3 -> color 1
  vertex 4 -> color 2
  vertex 5 -> color 3
  vertex 6 -> color 3
  vertex 7 -> color 3
  vertex 8 -> color 0
  vertex 9 -> color 3
  vertex 10 -> color 1
coloring is valid: True
total generations (all tries): 104
running time: 0.04 seconds
best fitness in each generation (last successful try):
  [0]
============================================================
graph: random graph (30 vertices)  (30 vertices, 86 edges)
  k = 10: valid coloring found in 2 generations (uses 10 colors)
  k = 9: valid coloring found in 5 generations (uses 9 colors)
  k = 8: valid coloring found in 7 generations (uses 8 colors)
  k = 7: valid coloring found in 8 generations (uses 7 colors)
  k = 6: valid coloring found in 9 generations (uses 6 colors)
  k = 5: valid coloring found in 19 generations (uses 5 colors)
  k = 4: valid coloring found in 25 generations (uses 4 colors)
  k = 3: failed, best result still has 2 bad edges (153 generations)
 
number of colors found (approx. chromatic number): 4
color of every vertex:
coloring is valid: True
total generations (all tries): 228
running time: 0.17 seconds
best fitness in each generation (last successful try):
  [13, 12, 12, 10, 10, 10, 8, 8, 8, 8, 8, 6, 5, 4, 4, 3, 3, 3, 2, 2, 1, 1, 1, 1, 0]
============================================================
graph: random graph (50 vertices)  (50 vertices, 113 edges)
  k = 12: valid coloring found in 3 generations (uses 12 colors)
  k = 11: valid coloring found in 5 generations (uses 11 colors)
  k = 10: valid coloring found in 5 generations (uses 10 colors)
  k = 9: valid coloring found in 6 generations (uses 9 colors)
  k = 8: valid coloring found in 5 generations (uses 8 colors)
  k = 7: valid coloring found in 14 generations (uses 7 colors)
  k = 6: valid coloring found in 13 generations (uses 6 colors)
  k = 5: valid coloring found in 19 generations (uses 5 colors)
  k = 4: valid coloring found in 26 generations (uses 4 colors)
  k = 3: failed, best result still has 3 bad edges (128 generations)
 
number of colors found (approx. chromatic number): 4
color of every vertex:
coloring is valid: True
total generations (all tries): 224
running time: 0.21 seconds
best fitness in each generation (last successful try):
  [15, 15, 13, 13, 12, 11, 10, 9, 8, 7, 6, 5, 5, 5, 4, 3, 3, 2, 2, 2, 1, 1, 1, 1, 1, 0]
