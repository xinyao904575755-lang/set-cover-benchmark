"""Exact minimum set cover — minimum number of subsets covering {0..U-1}.

Reads a batch of instances and writes one minimum cover size per line
(-1 when uncoverable). Grader mode: reads the single .in file in
MAKEFUN_INPUT_DIR (fallback /input) and writes the matching .out file to
MAKEFUN_OUTPUT_DIR (fallback /output). Without those directories it reads
stdin and writes stdout (the brief's local check).

Method: bitmask branch and bound.
  * preprocessing: drop empty/duplicate sets, drop dominated sets
    (a set contained in another can never help a minimum cover),
    force sets that are the only cover of some element, repeat;
  * greedy cover as the initial incumbent, tightened by drop-one-set
    plus greedy refill; the sets it uses are tried first when branching;
  * depth-first branch and bound from above: branch on the uncovered
    element with the fewest covering sets, remember each remainder mask
    with the fewest sets used to reach it, and prune with two lower
    bounds — ceil(remaining / largest set) and a packing bound
    (elements no two of which share a set), the latter cut off as soon
    as it reaches the number of sets still allowed.
Standard library only; deterministic; no network.
"""

import os
import sys


def _solve_instance(U, raw_masks):
    full = (1 << U) - 1
    masks = []
    seen = set()
    union = 0
    for m in raw_masks:
        if m and m not in seen:
            seen.add(m)
            masks.append(m)
            union |= m
    if union != full:
        return -1
    if full in seen:
        return 1

    forced = 0
    rem = full
    # Reduction loop: dominance removal + essential-element forcing.
    while True:
        masks = sorted(masks, key=int.bit_count, reverse=True)
        kept = []
        for m in masks:
            dominated = False
            for k in kept:
                if m | k == k:
                    dominated = True
                    break
            if not dominated:
                kept.append(m)
        masks = kept
        cnt = [0] * U
        owner = [0] * U
        for m in masks:
            mm = m
            while mm:
                lsb = mm & -mm
                e = lsb.bit_length() - 1
                cnt[e] += 1
                owner[e] = m
                mm ^= lsb
        essential = None
        r = rem
        while r:
            lsb = r & -r
            e = lsb.bit_length() - 1
            if cnt[e] == 1:
                essential = owner[e]
                break
            r ^= lsb
        if essential is None:
            break
        forced += 1
        rem &= ~essential
        if not rem:
            return forced
        masks = [m & rem for m in masks if m & rem]

    if not masks:
        return -1

    maxsize = 0
    for m in masks:
        c = m.bit_count()
        if c > maxsize:
            maxsize = c

    # Per-element candidate masks and the union of elements sharing a
    # set with each element (for the packing bound).
    elem_sets = [[] for _ in range(U)]
    cover_union = [0] * U
    for m in masks:
        mm = m
        while mm:
            lsb = mm & -mm
            e = lsb.bit_length() - 1
            elem_sets[e].append(m)
            cover_union[e] |= m
            mm ^= lsb
    cand_count = [len(elem_sets[e]) for e in range(U)]

    # Greedy cover: initial incumbent and its sets (tried first).
    r = rem
    ub = 0
    gset = set()
    while r:
        best = 0
        best_gain = 0
        for m in masks:
            g = (m & r).bit_count()
            if g > best_gain:
                best_gain = g
                best = m
        if best_gain == 0:
            return -1
        gset.add(best)
        r &= ~best
        ub += 1

    # Static candidate order: sets of the greedy cover first, then by size.
    for e in range(U):
        elem_sets[e] = sorted(elem_sets[e],
                                key=lambda s: (s in gset, s.bit_count()),
                                reverse=True)

    # Packing lower bound at the root; skip the search if it meets the
    # incumbent. Packing scans elements rarest first and stops as soon
    # as `limit` is reached.
    rare_order = sorted(range(U), key=lambda e: cand_count[e])
    bits = [1 << e for e in range(U)]

    def packing(rm, limit):
        blocked = 0
        n = 0
        for e in rare_order:
            if (rm & bits[e]) and not (blocked & bits[e]):
                n += 1
                if n >= limit:
                    return n
                blocked |= cover_union[e]
        return n

    lb = packing(rem, ub)
    size_lb = (rem.bit_count() + maxsize - 1) // maxsize
    if size_lb > lb:
        lb = size_lb
    if lb >= ub:
        return forced + ub

    best = [ub]
    memo = {}
    memo_get = memo.get

    def dfs(rm, used):
        if not rm:
            if used < best[0]:
                best[0] = used
            return
        if used >= best[0]:
            return
        prev = memo_get(rm)
        if prev is not None and prev <= used:
            return
        memo[rm] = used
        room = best[0] - used
        if (rm.bit_count() + maxsize - 1) // maxsize >= room:
            return
        if packing(rm, room) >= room:
            return
        # Uncovered element with the fewest covering sets.
        be = -1
        bn = 1 << 30
        mm = rm
        while mm:
            lsb = mm & -mm
            e = lsb.bit_length() - 1
            n = cand_count[e]
            if n < bn:
                bn = n
                be = e
                if n == 1:
                    break
            mm ^= lsb
        for s in elem_sets[be]:
            dfs(rm & ~s, used + 1)
            if used + 1 >= best[0]:
                break

    dfs(rem, 0)
    return forced + best[0]


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    it = iter(nums)
    t = next(it)
    out = []
    for _ in range(t):
        U = next(it)
        M = next(it)
        masks = []
        for _ in range(M):
            k = next(it)
            m = 0
            for _ in range(k):
                m |= 1 << next(it)
            masks.append(m)
        out.append(str(_solve_instance(U, masks)))
    return "\n".join(out) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not in_dir and os.path.isdir("/input"):
        in_dir = "/input"
        out_dir = out_dir or "/output"
    if in_dir:
        names = [f for f in os.listdir(in_dir) if f.endswith(".in")]
        if names:
            name = sorted(names)[0]
            with open(os.path.join(in_dir, name), "rb") as f:
                data = f.read()
            result = solve(data)
            os.makedirs(out_dir, exist_ok=True)
            with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as f:
                f.write(result.encode())
            return
    data = sys.stdin.buffer.read()
    sys.stdout.buffer.write(solve(data).encode())


if __name__ == "__main__":
    main()
