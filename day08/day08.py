from pathlib import Path

INPUT = "_example"
INPUT = ""

input_path = Path(__file__).resolve().parent / f"input{INPUT}.txt"

seed = ""
start = ""
length = ""

with open(input_path) as f:
    for line in f:
        if "Seed" in line:
            seed = line.strip().split(" ")[-1]
        if "start" in line:
            start = int(line.strip().split(" ")[-1])
        if "length" in line:
            length = int(line.strip().split(" ")[-1])

# print(seed, start, length)

def iterate(s, i):
    return s + s[i:2*i + 1][::-1]

s = seed
i = 0
while len(s) < length + start:
    s = iterate(s, i)
    i += 1

print(s[start - 1:start + length - 1])

# p2
import math

def min_x_for_series(y: int) -> int:
    if y <= 0:
        return 0
    return (math.isqrt(8 * y - 1) + 1) // 2

def p2(seed, start, length, pad):
    target_start = start + pad - 1
    target_end = target_start + length

    needed_extra = target_end - len(seed)
    k = min_x_for_series(needed_extra)

    i = k - 1
    l = len(seed) + k*(k+1)//2
    l_prev = l - (i + 1)

    assert start + pad > l_prev, "pass falls across 2 iters"

    s = seed
    idx = 0
    while len(s) < 2 * i + 1:
        s = iterate(s, idx)
        idx += 1

    d = target_start - l_prev
    end_idx = 2 * i - d
    start_idx = end_idx - length + 1
    return s[start_idx : end_idx + 1][::-1]


print(p2(seed, start, length, 100000000000000))