import heapq

INPUT = ""
# INPUT = "_example"

freq = {}

with open(f"input{INPUT}.txt") as f:
    for line in f:
        v = line.strip()
        freq[v] = freq.get(v, 0) - 1

pq = []

for elem, f in freq.items():
    heapq.heappush(pq, (f, elem))

product = 1

for i in range(3):
    v = heapq.heappop(pq)[1]
    product *= int(v)

print(product)

#p2
tmp = []

while pq:
    v = int(heapq.heappop(pq)[1])
    tmp.append(v)
    if len(tmp) > 3:
        tmp.pop(0)

print(tmp[0] * tmp[1] * tmp[2])

