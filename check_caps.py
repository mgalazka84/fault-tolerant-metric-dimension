#!/usr/bin/env python3
"""Exact finite checks for the distance caps in Section 5. No solver required."""

from itertools import combinations
from verify import distinguish, small, large


def minimum_resolving_set(matrix, cap):
    """Solve the hitting set problem for all capped distance comparisons."""
    verts = list(matrix)
    words = [1 << i for i in range(len(verts))]
    rows = [bytes(min(t, cap) for t in matrix[v]) for v in verts]
    masks = set()
    for x, y in combinations(rows, 2):
        masks.add(sum(b for b, a, c in zip(words, x, y) if a != c))
    assert 0 not in masks
    # Covering an inclusion-minimal mask covers all its supersets.
    needed = []
    for m in sorted(masks, key=lambda a: (a.bit_count(), a)):
        if not any(n & m == n for n in needed):
            needed.append(m)
    # Choose a member of the first uncovered mask. A disjoint family
    # of outstanding masks gives a valid lower bound on the choices left.
    def search(pending, remaining):
        if not pending:
            return []
        union = lower = 0
        for row in pending:
            if row & union == 0:
                union |= row
                lower += 1
                if lower > remaining:
                    return None
        options = [b for b in words if b & pending[0]]
        options.sort(key=lambda b: -sum((b & row) != 0 for row in pending))
        for bit in options:
            child = [m for m in pending if not (m & bit)]
            tail = search(child, remaining - 1)
            if tail is not None:
                return [bit.bit_length()-1] + tail
        return None

    for size in range(1, len(verts)+1):
        chosen = search(needed, size)
        if chosen is not None:
            assert len(set(chosen)) == size
            assert len({tuple(row[j] for j in chosen) for row in rows}) == len(verts)
            return [verts[j] for j in chosen]
    raise AssertionError('No resolving set')


def check_caps():
    # Two rooted copies of H, joined at their roots by one edge.
    _, D, _ = small(2)
    assert distinguish(D, (0, 'd3'), (0, 'e3')) & {(0, 's'), (1, 's')} == {(1, 's')}
    for L in (9, 10):
        result = len(minimum_resolving_set(D, L))
        print(f'k=2 ell=2 L={L} dimension={result}', flush=True)
        assert result == (3 if L == 9 else 2)
    # Compare p_{1,(1,0)} and p_{1,(2,0)}. Indices in Python start at zero.
    for ell in range(4):
        _, D, _ = large(3, ell)
        idx = {v: i for i, v in enumerate(D)}
        for a in (1, 2):
            row = D[0, 'p', (a, 0)]
            for choice in ('s', 'u'):
                assert tuple(row[idx[i, choice if i >= ell else 's', (0, 0)]]
                             for i in range(3)) == (2, 6+a, 6)
        for L in (7, 8):
            result = len(minimum_resolving_set(D, L))
            print(f'k=3 ell={ell} L={L} dimension={result}', flush=True)
            assert result == (5 if L == 7 else 3)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O so assertions are active.')
    check_caps()
