import textwrap

INPUT = ""
#INPUT = "_example"

barcodes = []

with open(f"input{INPUT}.txt") as f:
    for line in f:
        barcodes.append(line.strip())


def split_parts(barcode, l):
    out = textwrap.wrap(barcode, l)
    out[-1] = out[-1].ljust(l, '?')
    return out


def comp_parts(parts):
    for idx in range(len(parts[0])):
        c = '?'
        for row in parts:
            if row[idx] != '?':
                if c == '?':
                    c = row[idx]
                else:
                    if c != row[idx]:
                        return False
    return True


cost = 0

for barcode in barcodes:
    # for each code, iterate length 1 -> len(barcode)
    # for each length, create sublists of that length, pad end with ?
    # if they all match, then this works
    # eg rgbrgbrgbr -> [rgb, rgb, rgb, r??]
    # eg o??v???y -> [o??v?, ??y??]
    #             -> [o?, ?v, ??, ?y] fails
    #             -> [o??, v?? ?y?] fails
    #             -> [o??v, ???y] fails
    for i in range(1, len(barcode) + 1):
        parts = split_parts(barcode, i)
        if comp_parts(parts):
            cost += i
            #print(barcode, i)
            break
        

print("p1", cost)

barcode_p2 = "".join(barcodes)

for i in range(1, len(barcode_p2) + 1):
    parts = split_parts(barcode_p2, i)
    if comp_parts(parts):
        print("p2", i)
        break

