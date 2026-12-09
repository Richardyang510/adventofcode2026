from pathlib import Path
import copy
import sys

sys.setrecursionlimit(20000)

INPUT = "_example"
INPUT = ""

input_path = Path(__file__).resolve().parent / f"input{INPUT}.txt"

DEBUG_PRINT = False

PRINT_COST = {
    '|': 2,
    '-': 3,
    'F': 5,
    '7': 7,
    'L': 11,
    'J': 13,
}
g = []

with open(input_path) as f:
    for line in f:
        g.append(list(line.strip()))

R = len(g)
C = len(g[0])

def print_cost(g):
    cost = 0
    for r in range(R):
        for c in range(C):
            if g[r][c] == '.' or g[r][c] == '#':
                continue
            cost += PRINT_COST[g[r][c]] * (1 + r + 1000*c)
    return cost


# Tiles that open in each direction
OPENS_UP = {'|', 'L', 'J'}
OPENS_DOWN = {'|', 'F', '7'}
OPENS_LEFT = {'-', '7', 'J'}
OPENS_RIGHT = {'-', 'F', 'L'}

PIPES = {
    '|': ('U', 'D'),
    '-': ('L', 'R'),
    'F': ('D', 'R'),
    '7': ('D', 'L'),
    'L': ('U', 'R'),
    'J': ('U', 'L'),
}

DELTAS = {
    'U': (-1, 0),
    'D': (1, 0),
    'L': (0, -1),
    'R': (0, 1),
}

OPPOSITE = {
    'U': 'D',
    'D': 'U',
    'L': 'R',
    'R': 'L',
}

# Map each 2-direction trace tile to its (dir1, dir2) pair
TRACE_DIRS = {
    '-': ('L', 'R'),
    '|': ('U', 'D'),
    'F': ('D', 'R'),
    '7': ('D', 'L'),
    'L': ('U', 'R'),
    'J': ('U', 'L'),
}


def possible_traces(g, r, c):
    rows = len(g)
    cols = len(g[0])

    # Whether a neighbor already opens toward (r, c), requiring (r, c) to connect back
    must = {
        'U': r > 0 and g[r - 1][c] in OPENS_DOWN,
        'D': r < rows - 1 and g[r + 1][c] in OPENS_UP,
        'L': c > 0 and g[r][c - 1] in OPENS_RIGHT,
        'R': c < cols - 1 and g[r][c + 1] in OPENS_LEFT,
    }

    # Whether (r, c) is allowed to extend in each direction (neighbor opens back or is empty '.')
    can = {
        'U': r > 0 and (g[r - 1][c] in OPENS_DOWN or g[r - 1][c] == '.'),
        'D': r < rows - 1 and (g[r + 1][c] in OPENS_UP or g[r + 1][c] == '.'),
        'L': c > 0 and (g[r][c - 1] in OPENS_RIGHT or g[r][c - 1] == '.'),
        'R': c < cols - 1 and (g[r][c + 1] in OPENS_LEFT or g[r][c + 1] == '.'),
    }

    valid = []
    for tile, (d1, d2) in TRACE_DIRS.items():
        dirs = {d1, d2}
        # Both ends must be allowed, and every forced incoming direction must be covered
        if can[d1] and can[d2] and all(not must[d] or d in dirs for d in must):
            valid.append(tile)

    return valid


def iterate(g):
    # for each '.', try to deduce its trace
    for r in range(R):
        for c in range(C):
            if g[r][c] == '.':
                candidates = possible_traces(g, r, c)
                if len(candidates) == 1:
                    g[r][c] = candidates[0]
    

def iterate_until_no_op(g):
    g_c = copy.deepcopy(g)
    iterate(g_c)

    while g_c != g:
        g = g_c
        g_c = copy.deepcopy(g)
        iterate(g_c)

    return g_c


def print_grid(g):
    for r in g:
        print(''.join(r))
    print()

g = iterate_until_no_op(g)
# print_grid(g)
print(print_cost(g))

# p2
# backtracking

def opens_toward(g, r, c, direction):
    rows, cols = len(g), len(g[0])
    if not (0 <= r < rows and 0 <= c < cols):
        return False
    return direction in PIPES.get(g[r][c], ())


def follow_trace(g, r, c, r_prev, c_prev):
    rows, cols = len(g), len(g[0])
    if not (0 <= r < rows and 0 <= c < cols):
        return None

    tile = g[r][c]
    if tile not in PIPES:
        return None

    # Identify which side of (r, c) the previous cell is on
    dr_in, dc_in = r_prev - r, c_prev - c
    in_dir = next((d for d, delta in DELTAS.items() if delta == (dr_in, dc_in)), None)
    if in_dir is None:
        return None

    d1, d2 = PIPES[tile]
    if in_dir not in (d1, d2):
        return None

    # Verify the previous tile actually connects into (r, c)
    if not opens_toward(g, r_prev, c_prev, OPPOSITE[in_dir]):
        return None

    # Step out of the other end and verify the next tile connects back
    out_dir = d2 if in_dir == d1 else d1
    dr_out, dc_out = DELTAS[out_dir]
    r_next, c_next = r + dr_out, c + dc_out

    if not opens_toward(g, r_next, c_next, OPPOSITE[out_dir]):
        return None

    return (r_next, c_next)


def find_empty_trace(g):
    # find empty trace with fewest candidates
    # return ((r, c), candidates)
    # return None if no empty traces
    best_cell = None
    best_cands = None
    for r in range(R):
        for c in range(C):
            if g[r][c] == '.':
                cands = possible_traces(g, r, c)
                if len(cands) == 1:
                    return ((r, c), cands) # optimization

                if best_cands is None or len(cands) < len(best_cands):
                    best_cell = (r, c)
                    best_cands = cands

    if best_cell is None:
        return None
    
    return best_cell, best_cands



def count_traces(g):
    cnt = 0
    for r in range(R):
        for c in range(C):
            if g[r][c] == '#':
                cnt += 1
    return R * C - cnt


def is_solution(g):
    # two conditions
    # 1: No more empty traces
    if find_empty_trace(g) is not None:
        return False
    # 2: closed loop is formed
    # start in top left and traverse and make sure we eventually end up back in the top left
    r_prev, c_prev = 0, 0
    r, c = 0, 1
    
    for _ in range(count_traces(g) - 1):
        if r == c and r == 0:
            return False # smaller loop
        r_prev_prev, c_prev_prev = r_prev, c_prev
        r_prev, c_prev = r, c
        nxt = follow_trace(g, r, c, r_prev_prev, c_prev_prev)
        if nxt is None:
            return False
        r, c = nxt
    return r == c and r == 0


def backtrack(g):
    # check if this is solution
    if is_solution(g):
        return True

    # find first empty trace
    first_empty_trace = find_empty_trace(g)
    if first_empty_trace is None:
        return False

    (r, c), candidates = first_empty_trace

    if DEBUG_PRINT:
        print("empty", r, c, "candidates", candidates)

    for candidate in candidates:
        # explore path
        g[r][c] = candidate

        if DEBUG_PRINT:
            print("trying candidate", candidate)

        # dfs
        if backtrack(g):
            return True

        # dead end, reset and backtrack
        g[r][c] = '.'

    return False

# sol = backtrack(g)
# print(print_cost(g))