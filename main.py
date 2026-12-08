import os
from bisect import bisect_right
from itertools import accumulate


def _repunit(fields, width):
    r = 1
    covered = 1
    while covered < fields:
        step = covered if covered <= fields - covered else fields - covered
        r |= r << (step * width)
        covered += step
    return r


def _capacity_dp(ws, vs, cap, total_value):
    width = total_value.bit_length() + 1
    fields = cap + 1
    rep = _repunit(fields, width)
    mask = (1 << (fields * width)) - 1
    guard = rep << (width - 1)
    back = width - 1
    packed = 0
    for w, v in zip(ws, vs):
        cand = ((packed + v * rep) << (w * width)) & mask
        marks = ((packed | guard) - cand) & guard
        lane = marks - (marks >> back)
        packed = cand ^ ((packed ^ cand) & lane)
    return (packed >> (cap * width)) & ((1 << width) - 1)


def _value_dp(ws, vs, cap, total_value):
    width = ((cap + 1 + max(ws)).bit_length() + 1 + 7) // 8 * 8
    fields = total_value + 1
    rep = _repunit(fields, width)
    mask = (1 << (fields * width)) - 1
    guard = rep << (width - 1)
    back = width - 1
    inf = cap + 1
    packed = inf * rep - inf
    low_fill = {}
    for w, v in zip(ws, vs):
        filler = low_fill.get(v)
        if filler is None:
            filler = inf * _repunit(v, width) if v else 0
            low_fill[v] = filler
        cand = (((packed + w * rep) << (v * width)) | filler) & mask
        marks = ((packed | guard) - cand) & guard
        lane = marks - (marks >> back)
        packed = packed ^ ((packed ^ cand) & lane)
    raw = packed.to_bytes((fields * width + 7) // 8, "little")
    step = width // 8
    for value in range(total_value, -1, -1):
        if int.from_bytes(raw[value * step:(value + 1) * step], "little") <= cap:
            return value
    return 0


def _prune(codes, value_mask):
    values = [c & value_mask for c in codes]
    peaks = list(accumulate(values, max))
    return [c for c, v, p in zip(codes, values, peaks) if v == p]


def _meet_in_the_middle(ws, vs, cap, total_value):
    shift = total_value.bit_length()
    value_mask = (1 << shift) - 1
    items = [(w << shift) | v for w, v in zip(ws, vs)]
    half = len(items) // 2
    limit = ((cap + 1) << shift) - 1
    halves = []
    for part in (items[:half], items[half:]):
        codes = [0]
        for code in part:
            codes += [c + code for c in codes]
        codes.sort()
        codes = codes[:bisect_right(codes, limit)]
        halves.append(_prune(codes, value_mask))
    left, right = halves
    right_weights = [c >> shift for c in right]
    right_values = [c & value_mask for c in right]
    best = 0
    for code in left:
        idx = bisect_right(right_weights, cap - (code >> shift)) - 1
        total = (code & value_mask) + right_values[idx]
        if total > best:
            best = total
    return best


def _frontier(ws, vs, cap, total_value):
    shift = total_value.bit_length()
    value_mask = (1 << shift) - 1
    codes = [0]
    for w, v in zip(ws, vs):
        limit = ((cap - w + 1) << shift) - 1
        head = codes[:bisect_right(codes, limit)]
        item = (w << shift) | v
        codes.extend(c + item for c in head)
        codes.sort()
        codes = _prune(codes, value_mask)
    return codes[-1] & value_mask


def _solve_case(ws, vs, cap):
    if not ws or cap == 0:
        return 0
    total_weight = sum(ws)
    total_value = sum(vs)
    if total_weight <= cap:
        return total_value
    if max(ws) > cap or min(vs) == 0:
        pairs = [(w, v) for w, v in zip(ws, vs) if w <= cap and v > 0]
        if not pairs:
            return 0
        ws, vs = map(list, zip(*pairs))
        total_weight = sum(ws)
        total_value = sum(vs)
        if total_weight <= cap:
            return total_value
    if len(ws) == 1:
        return vs[0]
    if cap <= 1024 and len(ws) > 4 * (cap + 1):
        buckets = [[] for _ in range(cap + 1)]
        for w, v in zip(ws, vs):
            buckets[w].append(v)
        kept_w = []
        kept_v = []
        for w in range(1, cap + 1):
            bucket = buckets[w]
            if bucket:
                bucket.sort(reverse=True)
                take = bucket[:cap // w]
                kept_v.extend(take)
                kept_w.extend([w] * len(take))
        ws, vs = kept_w, kept_v
        total_weight = sum(ws)
        total_value = sum(vs)
        if total_weight <= cap:
            return total_value
        if len(ws) == 1:
            return vs[0]
    n = len(ws)
    cap_width = total_value.bit_length() + 1
    cap_bits = (cap + 1) * cap_width
    cap_cost = n * cap_bits if cap_bits <= 6000000 else None
    val_width = ((cap + 1 + max(ws)).bit_length() + 1 + 7) // 8 * 8
    val_bits = (total_value + 1) * val_width
    val_cost = n * val_bits if val_bits <= 6000000 else None
    mitm_cost = (1 << ((n + 1) // 2)) * 1400 if n <= 34 else None
    choices = []
    if cap_cost is not None:
        choices.append((cap_cost, 0))
    if val_cost is not None:
        choices.append((val_cost, 1))
    if mitm_cost is not None:
        choices.append((mitm_cost, 2))
    if not choices:
        return _frontier(ws, vs, cap, total_value)
    kind = min(choices)[1]
    if kind == 0:
        return _capacity_dp(ws, vs, cap, total_value)
    if kind == 1:
        return _value_dp(ws, vs, cap, total_value)
    return _meet_in_the_middle(ws, vs, cap, total_value)


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    cases = nums[0]
    pos = 1
    answers = []
    append = answers.append
    for _ in range(cases):
        n = nums[pos]
        cap = nums[pos + 1]
        pos += 2
        end = pos + 2 * n
        append(str(_solve_case(nums[pos:end:2], nums[pos + 1:end:2], cap)))
        pos = end
    return ("\n".join(answers) + "\n").encode()


def main():
    name = os.listdir("/input")[0]
    with open(os.path.join("/input", name), "rb") as fh:
        data = fh.read()
    os.makedirs("/output", exist_ok=True)
    stem = name.rsplit(".", 1)[0] if "." in name else name
    with open(os.path.join("/output", stem + ".out"), "wb") as fh:
        fh.write(solve(data))


if __name__ == "__main__":
    main()
