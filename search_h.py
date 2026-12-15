#!/usr/bin/env python3
"""Reconstruct H from its coordinates and Table 1, then solve the column tests."""

from itertools import combinations
from verify import POINTS, TABLE, distances, distinguish, edge, half, near


def rows():
    for line in TABLE.splitlines():
        x, y, *other = line.split()
        yield x, y, set(other) | {'s'}


def allowed_classes():
    # Every distance coordinate changes by at most one along an edge.
    edges = [frozenset((a,b)) for a,b in combinations(POINTS, 2)
             if near(POINTS[a], POINTS[b])]
    groups = {pair: j for j, pair in enumerate(edges)}
    # At a vertex z outside D(x,y), edges zx and zy are both present or
    # both absent. Class -1 denotes a forbidden edge.
    for x, y, witnesses in rows():
        for z in sorted(set(POINTS) - witnesses):
            i, j = sorted(groups.get(frozenset((z,v)), -1) for v in (x,y))
            if i != j:
                groups = {e: i if c == j else c for e,c in groups.items()}
    blocks = [[e for e in edges if groups[e] == j]
              for j in sorted(set(groups.values()) - {-1})]
    print(f'{len(edges)} coordinate-compatible pairs, {len(blocks)} free edge classes.')
    return blocks


def selections(blocks, target, i=0):
    if target == 0:
        yield []
    elif i < len(blocks) and 0 < target <= sum(map(len, blocks[i:])):
        yield from selections(blocks, target, i+1)
        for tail in selections(blocks, target-len(blocks[i]), i+1):
            yield blocks[i] + tail


def reconstruct():
    # No graph edges are read during this search.
    tried = 0
    for selected in selections(allowed_classes(), 27):
        tried += 1
        g = {v: set() for v in POINTS}
        for e in selected:
            x,y = sorted(e)
            edge(g, x, y)
        if any(value and not any(POINTS[u][m] == value-1 for u in g[v])
               for v,coord in POINTS.items() for m,value in enumerate(coord)):
            continue
        D,idx = distances(g)
        assert all((D['r'][j],D['s'][j]) == POINTS[v] for v,j in idx.items())
        if all(distinguish(D,x,y) == witnesses for x,y,witnesses in rows()):
            yield g
    print(f'Examined {tried} choices of 27 edges respecting adjacency equalities.')


def column_check(g):
    D,idx = distances(g)
    pairs = [distinguish(D,a,b) for a,b in combinations(g, 2)
             if D['r'][idx[a]] == D['r'][idx[b]]]
    assert set.intersection(*pairs) == {'s'}
    # For a set of size below four, a four-element extension would still work.
    def twice(subset):
        return all(len(w.intersection(subset)) >= 2 for w in pairs)
    assert not any(twice(s) for s in combinations(g, 4))
    witness = next(s for s in combinations(g, 5) if twice(s))
    print(f'{len(pairs)} within-column pairs. Only sigma resolves them alone.')
    pretty = {'s':'sigma', 'u':'omega'}
    print('Minimum double cover size 5. Example:', ' '.join(pretty.get(v,v) for v in witness))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O so assertions are active.')
    matches = list(reconstruct())
    print(f'{len(matches)} graph(s) match the fixed coordinates and all nine rows.')
    # Compare with the explicit graph only after the exhaustive search.
    assert half() in matches
    column_check(next(g for g in matches if g == half()))
