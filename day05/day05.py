#INPUT = "_example"
INPUT = ""

buttons = []

with open(f"input{INPUT}.txt") as f:
    for line in f:
        buttons = line.strip().split()

def press(curr, button, p2=False):
    out = ""
    if button == "[oct]":
        out = str(oct(int(curr)))[2:]
    elif button == "[bksp]":
        if len(curr) == 1:
            out = "0"
        else:
            out = curr[:-1]
    elif "->" in button:
        l = button[1]
        r = button[4]
        out = curr.replace(l, r)
    elif "/" in button:
        d = button[2]
        out = str(int(curr)//int(d))
    elif "*" in button:
        m = button[2]
        out = str(int(curr)*int(m))
    else:
        if curr == "0":
            out = button[1]
        else:
            out = curr + button[1]

    if p2 and len(out) > 4:
        return curr

    return out

seen = set()

def dfs(curr, seen, presses="", depth=0):
    seen.add(curr)
    # print(presses)
    if depth == 3:
        return

    for b in buttons:
        dfs(press(curr, b), seen, presses+b, depth+1)

dfs("0", seen)
#print(seen)

s = 0
for e in seen:
    s += int(e)
print(s)

seen_p2 = set()

def dfs2(curr, seen, presses=""):
    if curr in seen:
        return
    #print(curr)
    #print(presses)
    #print(seen)
    seen.add(curr)
    for b in buttons:
        nxt = press(curr, b, True)
        if curr != nxt:
            dfs2(nxt, seen, presses+b)

# oops I should probably implement BFS
import sys
sys.setrecursionlimit(10001)

dfs2("0", seen_p2)
s = 0
for e in seen_p2:
    s += int(e)
print(s)
