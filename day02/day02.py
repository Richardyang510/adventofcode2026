INPUT = ""
#INPUT = "_example"

m = {
        'r': 0,
        'o': 1,
        'y': 2,
        'g': 3,
        'b': 4,
        'v': 5
}

with open(f"input{INPUT}.txt") as f:
    for line in f:
        i = line.strip()

def diff(curr, nxt):
    if curr % 6 < nxt:
        return nxt - (curr % 6)
    else:
        return 6 - ((curr % 6) - nxt)

total = 0
for c in i:
    c_n = m[c]
    total += diff(total, c_n)

print(total)

#p2

moves_left = [0] * 6

for c in i:
    moves_left[m[c]] += 1

total_p2 = 0
while sum(moves_left) > 0:
    # loop through each color and take the highest one
    c_b = 0
    d_b = 0
    for idx in range(6):
        if moves_left[idx] > 0:
            d = diff(total_p2, idx)
            if d > d_b:
                d_b = d
                c_b = idx
    # move the best
    total_p2 += d_b
    # use up one of those colors
    moves_left[c_b] -= 1

print(total_p2)


