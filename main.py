"""0/1 Knapsack Blitz: an exact solver that picks the fastest exact method per case.

The brief guarantees every case meets at least one of four bounds, so an exact
answer is always reachable fast; the trick is picking, case by case, the method
that is cheap under the bound that case meets:

  1. every usable item fits  -> the answer is the sum of the values.
  2. n * W small             -> classic DP over capacities.
  3. n * total value small   -> DP over values (min weight per value).
  4. n <= 30                 -> meet in the middle on Pareto-optimal subsets.

Before any of that, items heavier than the capacity or worth nothing are
dropped — they can never be part of an optimal pack. (Note what is NOT done
here: deleting an item because some lighter item is worth more. That classic
shortcut is wrong for 0/1 knapsack — the lighter item and the heavier one can
both be taken, as the first brief example shows: (4, 40) and (6, 30) in
capacity 10 are worth 70 together, not 40. Pareto pruning is only valid over
subset sums, where a dominated pair can never lead anywhere better, and that
is where this program uses it.)

I/O follows the kit's rules, not the brief's stdin/stdout: the program reads
the batch from /input/<id>.in (the only file in /input) and writes one answer
line per case to /output/<id>.out. Run locally without /input and it falls
back to stdin/stdout, which is only for testing.

Only the standard library is used. No network, no threads, no extra processes:
CPU time is the score, and the interpreter's own start-up counts against it.
"""

import os
import sys
from bisect import bisect_right


def dp_capacity(items, cap):
    """Best value with total weight <= cap, DP over capacities.

    dp[c] is the best value packable in capacity c. The textbook backwards
    loop, one item at a time: it allocates nothing per item, which is what
    makes it the fastest of the plain-Python shapes on this machine (slice
    comprehensions and map() both lost to it in benchmarks, because their
    per-item list copies cost more than the loop saves).
    """
    dp = [0] * (cap + 1)
    for w, v in items:
        for c in range(cap, w - 1, -1):
            nv = dp[c - w] + v
            if nv > dp[c]:
                dp[c] = nv
    return dp[cap]


def dp_value(items, cap, total_value):
    """Best value with total weight <= cap, DP over values.

    dp[v] is the lightest weight that reaches value v exactly. Same backwards
    loop as dp_capacity, then the largest reachable value within cap wins.
    """
    inf = 10 ** 30
    dp = [inf] * (total_value + 1)
    dp[0] = 0
    for w, v in items:
        for value in range(total_value, v - 1, -1):
            nw = dp[value - v] + w
            if nw < dp[value]:
                dp[value] = nw
    for value in range(total_value, -1, -1):
        if dp[value] <= cap:
            return value
    return 0


def pareto_subsets(part, cap):
    """All Pareto-optimal (weight, value) subset sums of part.

    Kept sorted by weight with strictly increasing values, so no pair in the
    list is beaten by another on both axes. Pruned after every item, which
    keeps the list short on every input the brief allows.
    """
    pairs = [(0, 0)]
    for w, v in part:
        grown = [(pw + w, pv + v) for pw, pv in pairs if pw + w <= cap]
        pairs = pairs + grown
        pairs.sort()
        kept = []
        best = -1
        for pw, pv in pairs:
            if pv > best:
                kept.append((pw, pv))
                best = pv
        pairs = kept
    return pairs


def meet_in_the_middle(items, cap):
    """Exact optimum for few items: split in half, Pareto lists, binary search."""
    half = len(items) // 2
    left = pareto_subsets(items[:half], cap)
    right = pareto_subsets(items[half:], cap)
    rweights = [p[0] for p in right]
    rvalues = [p[1] for p in right]
    best = 0
    for w, v in left:
        i = bisect_right(rweights, cap - w) - 1
        if i >= 0 and v + rvalues[i] > best:
            best = v + rvalues[i]
    return best


def pareto_frontier(items, cap):
    """Exact optimum via the sparse Pareto frontier (last-resort method).

    Keeps only (weight, value) pairs no other pair beats, merging the old
    frontier with the frontier extended by each item. The list stays short
    whenever the instance has any structure at all; it is the safety net for
    a case that meets none of the three costed bounds above, which the brief
    says cannot happen, but a wrong answer is worse than a slow one.
    """
    pairs = [(0, 0)]
    for w, v in items:
        grown = [(pw + w, pv + v) for pw, pv in pairs if pw + w <= cap]
        merged = sorted(pairs + grown)
        kept = []
        best = -1
        for pw, pv in merged:
            if pv > best:
                kept.append((pw, pv))
                best = pv
        pairs = kept
    return pairs[-1][1] if pairs else 0


def solve_case(items, cap):
    """Exact maximum value of one knapsack case."""
    if cap <= 0:
        return 0
    usable = [(w, v) for w, v in items if 0 < w <= cap and v > 0]
    if not usable:
        return 0
    n = len(usable)
    total_weight = sum(w for w, _ in usable)
    total_value = sum(v for _, v in usable)
    if total_weight <= cap:
        return total_value
    if n == 1:
        return usable[0][1]

    # Cost of each exact method under the bound that case meets.
    cap_cost = n * cap if n * cap <= 2_000_000 else None
    val_cost = n * total_value if n * total_value <= 2_000_000 else None
    mitm_cost = (1 << (n // 2 + 2)) if n <= 34 else None
    if cap_cost is not None and (val_cost is None or cap_cost <= val_cost) \
            and (mitm_cost is None or cap_cost <= mitm_cost):
        return dp_capacity(usable, cap)
    if val_cost is not None and (mitm_cost is None or val_cost <= mitm_cost):
        return dp_value(usable, cap, total_value)
    if mitm_cost is not None:
        return meet_in_the_middle(usable, cap)
    return pareto_frontier(usable, cap)


def main():
    in_dir = "/input"
    if os.path.isdir(in_dir):
        names = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
        name = names[0]
        with open(os.path.join(in_dir, name), "rb") as fh:
            raw = fh.read()
        out_dir = "/output"
        os.makedirs(out_dir, exist_ok=True)
        out = open(os.path.join(out_dir, name[:-3] + ".out"), "w")
    else:
        raw = sys.stdin.buffer.read()
        out = sys.stdout

    nums = list(map(int, raw.split()))
    if not nums:
        return
    t = nums[0]
    pos = 1
    answers = []
    for _ in range(t):
        n, cap = nums[pos], nums[pos + 1]
        pos += 2
        items = [(nums[pos + 2 * i], nums[pos + 2 * i + 1]) for i in range(n)]
        pos += 2 * n
        answers.append(str(solve_case(items, cap)))
    out.write("\n".join(answers))
    if answers:
        out.write("\n")
    out.flush()


if __name__ == "__main__":
    main()
