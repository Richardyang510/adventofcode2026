INPUT = ""
#INPUT = "_example"

grid = []

with open(f"input{INPUT}.txt") as f:
    for line in f:
        grid.append(line.strip())

num_square = 0
R_MAX = len(grid)
C_MAX = len(grid[0])

for curr_r in range(R_MAX):
    for curr_c in range(C_MAX):
        # greedy, for each cell, go right
        # then if we see another tree, try to find the other 2 corresponding ones
        if grid[curr_r][curr_c] == '#':
            # go right
            if curr_c == C_MAX - 1:
                continue
            for next_c in range(curr_c + 1, C_MAX):
                if grid[curr_r][next_c] == '#':
                    # candidate square
                    # first find the length of one side
                    l = next_c - curr_c
                    # check bot left
                    next_r = curr_r + l
                    if next_r < R_MAX and grid[next_r][curr_c] == '#' and grid[next_r][next_c] == '#':
                        num_square += 1

print(num_square)

# p2
num_square_2 = 0

def check(grid, r, c):
    if r >= 0 and r < len(grid):
        if c >= 0 and c < len(grid[0]):
            return grid[r][c] == '#'

for curr_r in range(R_MAX):
    for curr_c in range(C_MAX):
        # greedy, but now we go down and right
        if grid[curr_r][curr_c] == '#':
            for d_r in range(R_MAX - curr_r):
                for d_c in range(1, C_MAX - curr_c):
                    if d_c == 0 and d_r == 0:
                        continue
                    r_tr = curr_r + d_r
                    c_tr = curr_c + d_c
                    if not check(grid, r_tr, c_tr):
                        continue
                    r_bl = curr_r + d_c
                    c_bl = curr_c - d_r
                    if not check(grid, r_bl, c_bl):
                        continue
                    r_op = curr_r + d_r + d_c
                    c_op = curr_c + d_c - d_r
                    if not check(grid, r_op, c_op):
                        continue
                    num_square_2 += 1
                    
                    #print("tl ", curr_r, curr_c)
                    #print("tr ", r_tr, c_tr)
                    #print("bl ", r_bl, c_bl)
                    #print("op ", r_op, c_op)
                    #print()

print(num_square_2)
