#!/usr/bin/env python3
"""Exhaust all minimum resolving sets of the dimension-two and -three examples."""

from itertools import combinations
from verify import small, large


def bases(D, cap):
    # Each landmark gives one bit for every pair it distinguishes. Pack
    # a byte per pair into a single integer to test unions by bitwise OR.
    vertices = list(D)
    pairs = list(combinations(range(len(D)), 2))
    universe = int.from_bytes(bytes([1])*len(pairs), 'little')
    masks = []
    for v in vertices:
        row = D[v] if cap is None else [min(a,cap) for a in D[v]]
        masks.append(int.from_bytes(bytes(row[i] != row[j] for i,j in pairs), 'little'))
    for size in (1, 2, 3):
        solutions = []
        # A short prefix of the mask rejects most failures cheaply.
        test = (1 << 512) - 1
        target = universe & test
        quick = [mask & test for mask in masks]
        for choice in combinations(range(len(vertices)), size):
            if size == 3:
                a,b,c = choice
                if (quick[a] | quick[b] | quick[c]) != target:
                    continue
            union = 0
            for i in choice:
                union |= masks[i]
            if union == universe:
                solutions.append(frozenset(vertices[i] for i in choice))
        if solutions:
            return set(solutions)
    raise AssertionError('No resolving set of size at most three')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O so assertions are active.')
    for k,L in ((2,10),(3,8)):
        for ell in range(k+1):
            _, D, _ = small(ell) if k == 2 else large(k,ell)
            B = bases(D, None)
            assert all(len(b) == k for b in B)
            assert B == bases(D,L)
            intersection = min(len(b & c) for b in B for c in B)
            forced = len(set.intersection(*(set(b) for b in B)))
            assert len(B) == 2**(k-ell) and intersection == forced == ell
            print(f'k={k} ell={ell} bases={len(B)} minimum_overlap={intersection} '
                  f'forced={forced} unchanged_at_cap={L}', flush=True)
