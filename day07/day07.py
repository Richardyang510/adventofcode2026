#INPUT = "_example"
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
# some of the edges are missing, so now we need to do bidirectional

