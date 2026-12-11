from pathlib import Path

INPUT = "_example"
INPUT = ""

input_path = Path(__file__).resolve().parent / f"input{INPUT}.txt"

instrs = []

with open(input_path) as f:
    for line in f:
        s = line.strip().split(" = ")[1]
        instrs.append(s)


def parse_instr(acc, instr_str):
    # instr_str is everything after the =
    instr = instr_str.split(' ')
    if len(instr) == 7:
        # if condition
        if_sign = instr[5]
        if_val = int(instr[6])

        if if_sign == ">" and acc <= if_val:
            return acc

        if if_sign == "<" and acc >= if_val:
            return acc

    # if condition passed or unconditional
    lhs = instr[0]
    op = instr[1]
    rhs = instr[2]

    return eval(f"{lhs} {op} {rhs}", {"__builtins__": {}}, {"acc": acc})

acc = 2026
for i in instrs:
    acc = parse_instr(acc, i)
print(acc)

def normalize_interval(i):
    return (min(i[0], i[1]), max(i[0], i[1]))

def normalize_intervals(intervals):
    intervals = [i for i in intervals if i is not None]
    return sorted([normalize_interval(i) for i in intervals])

def invert_expr_value(lhs, op, rhs, y):
    if lhs == "acc":
        rhs_val = int(rhs)
        return y - rhs_val if op == "+" else y + rhs_val
    if rhs == "acc":
        lhs_val = int(lhs)
        return y - lhs_val if op == "+" else lhs_val - y
    raise ValueError(f"{lhs} {op} {rhs} {y}")

def apply_to_interval(interval, instr):
    lhs, op, rhs = instr[0], instr[1], instr[2]
    i1 = invert_expr_value(lhs, op, rhs, interval[0])
    i2 = invert_expr_value(lhs, op, rhs, interval[1])
    return normalize_interval((i1, i2))

def intersect_interval(interval, instr, equal=False):
    lo, hi = min(interval), max(interval)

    if_sign = instr[5]
    if_val = int(instr[6])

    if if_sign == ">":
        # need the +1 since we are going from > to >=
        # if we are going from >= to >, we don't need it
        new_lo = max(lo, if_val + (0 if equal else 1))  
        new_hi = hi
    elif if_sign == "<":
        new_lo = lo
        new_hi = min(hi, if_val - (0 if equal else 1))
    else:
        raise ValueError

    if new_lo > new_hi:
        return None

    return (new_lo, new_hi)

def merge_intervals(intervals):
    intervals = normalize_intervals(intervals)
    if not intervals:
        return []
    merged = [intervals[0]]

    for start, end in intervals[1:]:
        prev_start, prev_end = merged[-1]
        if start <= prev_end + 1:
            merged[-1] = (prev_start, max(prev_end, end))
        else:
            merged.append((start, end))
    return merged

def work_backwards(intervals, instr):
    if len(instr) == 3:
        intervals = [apply_to_interval(i, instr) for i in intervals]
        return merge_intervals(intervals)

    # intervals = 4769 - acc if acc < 2385
    # can be rewritten as
    # intervals = acc < 2385 ? 4769 - acc : acc

    # first apply the active branch LHS op RHS (4769 - acc)
    active_branch_intervals = [i for i in intervals]
    active_branch_intervals = [apply_to_interval(i, instr) for i in active_branch_intervals]
    active_branch_intervals = [intersect_interval(i, instr) for i in active_branch_intervals]

    # preimage instr
    # acc < N becomes acc >= N
    # acc > N becomes acc <= N
    preimage_instr = [i for i in instr]
    if preimage_instr[5] == "<":
        preimage_instr[5] = ">"
    else:
        preimage_instr[5] = "<"
    else_branch_intervals = [i for i in intervals]
    else_branch_intervals = [intersect_interval(i, preimage_instr, True) for i in else_branch_intervals]

    valid_intervals = active_branch_intervals + else_branch_intervals
    valid_intervals = merge_intervals(valid_intervals)

    return valid_intervals


intervals = [[2026, 2026]]
for i_str in instrs[::-1]:
    i = i_str.split(" ")
    intervals = work_backwards(intervals, i)

num_vals = 0
for i in intervals:
    num_vals += i[1] - i[0] + 1
print(num_vals)