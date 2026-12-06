INPUT = "_example"
INPUT = ""

adj = {}

with open(f"input{INPUT}.txt") as f:
    for line in f:
        l_node = int(line.strip().split('-')[0])
        if l_node not in adj:
            adj[l_node] = set()
        r_nodes = line.strip().split('-')[1].split(',')
        for r_node_str in r_nodes:
            r_node = int(r_node_str)
            adj[l_node].add(r_node)
            if r_node not in adj:
                adj[r_node] = set()
            adj[r_node].add(l_node)

#print(adj)

# algo
# find the corners
# bfs from each corner
# the node with the furthest distance from any corner is the middle

def find_corners(adj):
    corners = []
    for l_node, r_nodes in adj.items():
        if len(r_nodes) == 2:
            corners.append(l_node)
    return corners

corners = find_corners(adj)
assert len(corners) == 4

min_dist = {}

for l_node in adj:
    min_dist[l_node] = len(adj)

def bfs(adj, start, min_dist):
    visited = {start}
    q = [start]
    min_dist[start] = 0
    while q:
        c = q.pop(0)
        neighbors = adj[c]
        for n in neighbors:
            if n not in visited:
                visited.add(n)
                q.append(n)
                min_dist[n] = min(min_dist[n], min_dist[c] + 1)
    return min_dist

for corner in corners:
    min_dist = bfs(adj, corner, min_dist)

print(max(min_dist, key=min_dist.get))

# p2
# pick the top left corner
# for each candidate corner, there are 2 orientations
# for each corner/orientation, build the coordinate grid
# the first row is easy, follow the edges
# for the second row and on:
#   for each empty cell
#     look at the cell left and right, the value at the current cell
#     will be neighbors of the left and right cells

def build_grid(adj, cell_00, cell_01):
    grid = [[cell_00, cell_01]]
    visited = {cell_00, cell_01}
    # fill first row
    curr = cell_01
    while True:
        nxt = -1
        for n in adj[curr]:
            if n not in visited and len(adj[n]) <= 3:
                nxt = n
                break
        if nxt == -1:
            # did not find?
            print(curr, adj[curr], visited)
            assert False
        grid[0].append(nxt)
        visited.add(nxt)
        curr = nxt
        if len(adj[nxt]) == 2:
            # we reached the other corner
            break

    # fill left column
    # just gonna copy code here
    curr = cell_00
    while True:
        nxt = -1
        for n in adj[curr]:
            if n not in visited and len(adj[n]) <= 3:
                nxt = n
                break
        if nxt == -1:
            # did not find?
            print(curr, adj[curr], visited)
            assert False
        grid.append([nxt])
        visited.add(nxt)
        curr = nxt
        if len(adj[nxt]) == 2:
            break

    # now we can fill out the rest
    for r in range(1, len(grid)):
        for c in range(1, len(grid[0])):
            # look at neighbors up and left
            up = grid[r-1][c]
            left = grid[r][c-1]
            nxt = adj[up] & adj[left] - visited
            assert len(nxt) == 1, f"up={up}, left={left}, nxt={nxt}"
            (nxt,) = nxt
            grid[r].append(nxt)
            visited.add(nxt)
    
    return grid


def print_grid(g):
    for r in g:
        print(r)

def find_i(g, i):
    for r in range(len(g)):
        for c in range(len(g[0])):
            if g[r][c] == i:
                return (r, c)
    assert False, "could not find"

def pair_diff(p1, p2):
    return tuple(a - b for a, b in zip(p1, p2))

# now attempt all corners and all orientations
for corner in corners:
    for n in adj[corner]:
        g = build_grid(adj, corner, n)
        pos_1 = find_i(g, 1)
        pos_2 = find_i(g, 2)
        pos_3 = find_i(g, 3)
        
        if INPUT == "_example":
            wanted_1 = (11, 20)
            wanted_2 = (10, 22)
            wanted_3 = (12, 20)
        else:
            wanted_1 = (47, 30)
            wanted_2 = (29, 59)
            wanted_3 = (56, 35)

        # calc diff for all 3 pairs
        d1 = pair_diff(wanted_1, pos_1)
        d2 = pair_diff(wanted_2, pos_2)
        d3 = pair_diff(wanted_3, pos_3)

        if d1 == d2 and d2 == d3:
            if INPUT == "_example":
                pos_search = find_i(g, 7)
            else:
                pos_search = find_i(g, 2026)
            print(f"{pos_search[0] + d1[0]},{pos_search[1] + d1[1]}")
            break

