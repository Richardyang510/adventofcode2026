INPUT = "_example"
INPUT = ""

instr = {}

with open(f"input{INPUT}.txt") as f:
    for line in f:
        l = line.strip().split(" is ")[0]
        r = line.strip().split(" is ")[1]
        instr[l] = r

# leaf nodes are "at x,y"
# "+x,+y from N" means the current node has one child N
# "between A and B" means the current node has two children A and B
# use DFS to resolve the tree

def parse_from(s):
    # ret: ((dx, dy), NODE)
    delta_str = s.split(" from ")[0].split(",")
    delta = (int(delta_str[0]), int(delta_str[1]))
    child_key = s.split(" from ")[1]
    return (delta, child_key)

def parse_between(s):
    # ret (L, R)
    return tuple(s[8:].split(" and "))

def add_tuple(t1, t2):
    return tuple(map(sum, zip(t1, t2)))

def avg_tuple(t1, t2):
    return tuple(int((a+b)/2) for a, b in zip(t1, t2))

def opp_tuple(t1, t2):
    return tuple(int(2*a - b) for a, b in zip(t1, t2))

def dfs(curr):
    # return tuple of the coordinates of curr
    if "at" in instr[curr]:
        coords_str = instr[curr][3:].split(",")
        return (int(coords_str[0]), int(coords_str[1]))
    elif "from" in instr[curr]:
        delta, child_key = parse_from(instr[curr])
        child_coord = dfs(child_key)
        if child_coord is not None:
            return add_tuple(delta, child_coord)
    elif "between" in instr[curr]:
        l, r = parse_between(instr[curr])
        l = dfs(l)
        r = dfs(r)
        if l is not None and r is not None:
            return avg_tuple(l, r)
    else:
        assert False, f"unexpected op {instr[curr]}"

s = dfs("SHOVEL")
print(f"{s[0]},{s[1]}")

# p2

# too lazy to do this smart, so just parse input again
all_nodes = {} # map from node to index

def add_node(node):
    if node not in all_nodes:
        idx = len(all_nodes)
        all_nodes[node] = idx

with open(f"input{INPUT}.txt") as f:
    for line in f:
        l = line.strip().split(" is ")[0]
        r = line.strip().split(" is ")[1]
        add_node(l)
        if "from" in r:
            _, child_key = parse_from(r)
            add_node(child_key)
        elif "between" in r:
            r1, r2 = parse_between(r)
            add_node(r1)
            add_node(r2)

# lin alg yay
# build [A | b] for each of x and y
# A is matrix of width len(all_nodes), length len(input)
A = []
# b is a vertex of size len(input)
b_x = []
b_y = []

with open(f"input{INPUT}.txt") as f:
    for line in f:
        A_row = [0] * len(all_nodes)
        l = line.strip().split(" is ")[0]
        r = line.strip().split(" is ")[1]
        if "at" in r:
            # 1L = x
            # 1L = y
            coords_str = r[3:].split(",")
            A_row[all_nodes[l]] = 1
            A.append(A_row)
            b_x.append(int(coords_str[0]))
            b_y.append(int(coords_str[1]))
        elif "from" in r:
            # 1L - 1R = dx
            # 1L - 1R = dy
            delta, child_key = parse_from(r)
            A_row[all_nodes[l]] = 1
            A_row[all_nodes[child_key]] = -1
            A.append(A_row)
            b_x.append(delta[0])
            b_y.append(delta[1])
        elif "between" in r:
            # 2l - 1r1 - 1r2 = 0
            r1, r2 = parse_between(r)
            A_row[all_nodes[l]] = 2
            A_row[all_nodes[r1]] = -1
            A_row[all_nodes[r2]] = -1
            A.append(A_row)
            b_x.append(0)
            b_y.append(0)
        else:
            assert False, f"unexpected op {r}"

# print(all_nodes)
# for a in A:
#     print(a)
# print("b")
# print(b_x)
# print(b_y)

# idr how to do RREF
import numpy as np

A_arr = np.array(A, dtype=np.float64)
bx_arr = np.array(b_x, dtype=np.float64)
by_arr = np.array(b_y, dtype=np.float64)

sol_x, _, _, _ = np.linalg.lstsq(A_arr, bx_arr, rcond=None)
sol_y, _, _, _ = np.linalg.lstsq(A_arr, by_arr, rcond=None)

if INPUT == "_example":
    col = all_nodes["SHOVEL"]
else:
    col = all_nodes["X"]
x_coord = int(round(sol_x[col]))
y_coord = int(round(sol_y[col]))
print(f"{x_coord},{y_coord}")
