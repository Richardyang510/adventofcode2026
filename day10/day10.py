from pathlib import Path
from collections import deque

INPUT = "_example"
INPUT = ""

input_path = Path(__file__).resolve().parent / f"input{INPUT}.txt"

regions = []
curr_region = []

with open(input_path) as f:
    for line in f:
        s = list(line.strip())
        if len(s) == 0:
            regions.append(curr_region)
            curr_region = []
            continue
        curr_region.append(s)
    regions.append(curr_region)


def print_region(region):
    for r in region:
        print(r)
    print()


def print_regions(regions):
    for region in regions:
        print_region(region)


def find_robots(region):
    robots = []
    R = len(region)
    C = len(region[0])
    for r in range(R):
        for c in range(C):
            if region[r][c] == '@':
                robots.append((r, c))
    return robots


def search(region, robot):
    R = len(region)
    C = len(region[0])
    q = deque([(robot[0], robot[1], 0)]) # r, c, dist
    visited = set([robot])

    dirs = [(-1, 0), (1, 0), (0, -1), (0, 1)]

    while q:
        r, c, dist = q.popleft()

        if region[r][c] == 'S':
            return dist

        for dr, dc in dirs:
            nr, nc = r + dr, c + dc

            if 0 <= nr < R and 0 <= nc < C and region[nr][nc] != '#' and (nr, nc) not in visited:
                visited.add((nr, nc))
                q.append((nr, nc, dist + 1))

    # print(robot)
    # print_region(region)
    assert False, "Could not find shelter"


def search_region(region):
    robots = find_robots(region)
    cost = 0
    for robot in robots:
        cost += search(region, robot)
    return cost


def p1(regions):
    p = 1
    for region in regions:
        p *= search_region(region)
    return p


print(p1(regions))