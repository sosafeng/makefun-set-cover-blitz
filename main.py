#!/usr/bin/env python3
"""Exact minimum set cover, least CPU. Stdlib only.

Input: T, then per case 'U M' + M lines 'k e0 ...'. Output min subsets or -1.
Method: essential-set reduction (an element covered by exactly one set
forces that set; take it, renumber the rest, repeat), dominated-set
removal, greedy upper bounds (seeded from every set, skipped once the
lower bound is met) with redundant-set pruning, and bitmask
branch-and-bound branching on the uncovered element with fewest covering
sets (MRV), with lower bounds from max gain + element packing (elements
no single set covers two of each need a distinct set).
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
    def prune(ms):
        # dedup + dominated removal: larger set dominates any subset of it
        ms = list(dict.fromkeys(ms))
        ms.sort(key=lambda m: -m.bit_count())
        kept = []
        for m in ms:
            if not any(m | k == k for k in kept):
                kept.append(m)
        return kept

    masks = prune(masks)

    # Essential-set reduction: an element covered by exactly one set forces
    # that set into every cover. Take all such sets, drop the elements they
    # cover, renumber the survivors compactly, and repeat (new uniques can
    # appear). Sparse/structured cases often collapse to nothing here.
    forced = 0
    while True:
        cnt = [0] * U
        owner = [-1] * U
        for i, m in enumerate(masks):
            mm = m
            while mm:
                lsb = mm & -mm
                e = lsb.bit_length() - 1
                cnt[e] += 1
                owner[e] = i
                mm ^= lsb
        take = {owner[e] for e in range(U) if cnt[e] == 1}
        if not take:
            break
        forced += len(take)
        covered = 0
        for i in take:
            covered |= masks[i]
        rest = full & ~covered
        if not rest:
            return forced
        remap = {}
        mm = rest
        while mm:
            lsb = mm & -mm
            remap[lsb.bit_length() - 1] = len(remap)
            mm ^= lsb
        new_masks = []
        for m in masks:
            nm = 0
            mm = m & rest
            while mm:
                lsb = mm & -mm
                nm |= 1 << remap[lsb.bit_length() - 1]
                mm ^= lsb
            if nm:
                new_masks.append(nm)
        U = len(remap)
        full = (1 << U) - 1
        masks = prune(new_masks)
    M = len(masks)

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

    # Root lower bound: max-gain ceiling and element packing (two orders:
    # lowest-bit, and smallest neighbourhood first for a larger packing).
    def packing(min_neigh):
        rest = full
        pack = 0
        while rest:
            if min_neigh:
                e, best_n = -1, U + 1
                mm = rest
                while mm:
                    lsb = mm & -mm
                    c = lsb.bit_length() - 1
                    n = (neigh[c] & rest).bit_count()
                    if n < best_n:
                        e, best_n = c, n
                    mm ^= lsb
            else:
                e = (rest & -rest).bit_length() - 1
            pack += 1
            rest &= ~neigh[e]
        return pack

    maxsize = max(m.bit_count() for m in masks)
    lower = max((U + maxsize - 1) // maxsize,
                packing(False), packing(True))

    # Greedy upper bounds: plain + seeded with each set, but stop as soon
    # as the lower bound is met (then it is provably optimal, no search).
    # Each greedy cover is pruned of redundant sets before scoring.
    def greedy(seed=-1, limit=M + 1):
        uncovered = full
        chosen = []
        if seed >= 0:
            uncovered &= ~masks[seed]
            chosen.append(masks[seed])
        while uncovered:
            bg, bm = 0, 0
            for m in masks:
                g = (m & uncovered).bit_count()
                if g > bg:
                    bg, bm = g, m
            uncovered &= ~bm
            chosen.append(bm)
        if len(chosen) > limit:
            return len(chosen)  # pruning cannot beat the incumbent enough
        # redundant-set pruning via per-element coverage counts
        cnt = [0] * U
        for m in chosen:
            mm = m
            while mm:
                lsb = mm & -mm
                cnt[lsb.bit_length() - 1] += 1
                mm ^= lsb
        kept = 0
        for m in chosen:
            mm = m
            redundant = True
            while mm:
                lsb = mm & -mm
                if cnt[lsb.bit_length() - 1] < 2:
                    redundant = False
                    break
                mm ^= lsb
            if redundant:
                mm = m
                while mm:
                    lsb = mm & -mm
                    cnt[lsb.bit_length() - 1] -= 1
                    mm ^= lsb
            else:
                kept += 1
        return kept

    best = greedy()
    if best > lower:
        # masks are size-sorted; seeding with a small set almost never wins,
        # so seed only the largest ones (upper-bound heuristic only -- the
        # exact search below still proves optimality).
        for i in range(min(M, 24)):
            c = greedy(i, best)
            if c < best:
                best = c
                if best <= lower:
                    break
    if best <= lower:
        return forced + best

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
    return forced + best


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
