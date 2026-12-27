#!/usr/bin/env python3
"""Exact minimum set cover, least CPU. Stdlib only.

Input: T, then per case 'U M' + M lines 'k e0 ...'. Output min subsets or -1.
Method: bitmask branch-and-bound branching on the uncovered element with
fewest covering sets (MRV), dominated-set removal, greedy upper bounds
(seeded from every set), and lower bounds from max gain + element packing
(elements no single set covers two of each need a distinct set).
"""
import sys
sys.setrecursionlimit(10000)


def solve_one(U, masks):
    full = (1 << U) - 1
    masks = [m & full for m in masks if m & full]
    union = 0
    for m in masks:
        union |= m
    if union != full:
        return -1
    if U == 0:
        return 0
    # dedup + dominated removal: larger set dominates any subset of it
    masks = list(dict.fromkeys(masks))
    masks.sort(key=lambda m: -m.bit_count())
    kept = []
    for m in masks:
        if not any(m | k == k for k in kept):
            kept.append(m)
    masks = kept
    M = len(masks)

    # greedy upper bounds: plain + seeded with each set
    best = M + 1

    def greedy(seed=-1):
        uncovered = full
        cnt = 0
        if seed >= 0:
            uncovered &= ~masks[seed]
            cnt = 1
        while uncovered:
            bg, bm = 0, 0
            for m in masks:
                g = (m & uncovered).bit_count()
                if g > bg:
                    bg, bm = g, m
            uncovered &= ~bm
            cnt += 1
        return cnt

    best = greedy()
    if best > 1:
        for i in range(M):
            c = greedy(i)
            if c < best:
                best = c
                if best == 1:
                    return 1

    # element -> covering set indices; element -> neighbours sharing a set
    cover = [[] for _ in range(U)]
    neigh = [0] * U
    for i, m in enumerate(masks):
        mm = m
        while mm:
            lsb = mm & -mm
            e = lsb.bit_length() - 1
            cover[e].append(i)
            neigh[e] |= m
            mm ^= lsb

    seen = {}

    def search(uncovered, depth):
        nonlocal best
        if not uncovered:
            if depth < best:
                best = depth
            return
        prev = seen.get(uncovered)
        if prev is not None and prev <= depth:
            return
        seen[uncovered] = depth
        pop = uncovered.bit_count()
        maxgain = 0
        for m in masks:
            g = (m & uncovered).bit_count()
            if g > maxgain:
                maxgain = g
        # ceil(pop/maxgain) lower bound
        if depth + (pop + maxgain - 1) // maxgain >= best:
            return
        # packing lower bound: greedily pick uncovered elements pairwise
        # not co-coverable; each needs its own set
        rest = uncovered
        pack = 0
        while rest:
            lsb = rest & -rest
            e = lsb.bit_length() - 1
            pack += 1
            if depth + pack >= best:
                return
            rest &= ~neigh[e]
        if depth + pack >= best:
            return
        # MRV: uncovered element with fewest covering sets
        chosen = None
        chosen_sets = None
        rest = uncovered
        while rest:
            lsb = rest & -rest
            e = lsb.bit_length() - 1
            rest ^= lsb
            cs = cover[e]
            if chosen_sets is None or len(cs) < len(chosen_sets):
                chosen, chosen_sets = e, cs
                if len(cs) <= 1:
                    break
        # branch, largest gain first; skip gain-dominated candidates
        cands = sorted(chosen_sets,
                       key=lambda i: -(masks[i] & uncovered).bit_count())
        gains = []
        for i in cands:
            g = masks[i] & uncovered
            if any(g | h == h for h in gains):
                continue
            gains.append(g)
            search(uncovered & ~masks[i], depth + 1)

    search(full, 0)
    return best


def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data:
        return
    it = iter(data)
    t = next(it)
    out = []
    for _ in range(t):
        try:
            U = next(it); M = next(it)
        except StopIteration:
            break
        masks = []
        for _ in range(M):
            k = next(it)
            mask = 0
            for _ in range(k):
                mask |= 1 << next(it)
            masks.append(mask)
        out.append(str(solve_one(U, masks)))
    sys.stdout.write("\n".join(out) + ("\n" if out else ""))


if __name__ == "__main__":
    main()
