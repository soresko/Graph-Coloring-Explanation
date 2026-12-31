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

# ---------- parameters of the genetic algorithm 
population_size = 100      # how many solutions live in one generation
crossover_rate = 0.8       # chance that two parents are mixed
mutation_rate = 0.03       # chance that one gene (one vertex color) is changed randomly
conflict_mutation_rate = 0.5   # chance to also fix one bad edge on purpose
tournament_size = 3        # how many solutions fight in one tournament
elite_count = 2            # the best solutions that go to the next generation untouched
max_generations = 300      # stop after this many generations
stall_limit = 100          # stop if the best result did not improve for this many generations


# ---------- graph helpers 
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


# ---------- parts of the genetic algorithm 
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


# ---------- finding the smallest number of colors 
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


# ---------- test graphs 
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
