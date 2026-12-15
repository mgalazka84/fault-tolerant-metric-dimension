#!/usr/bin/env python3
"""Independent finite checks for The maximum fault-tolerant metric dimension.

Python 3.10+ and the standard library. Run without -O. No downloads or input data.
Default: all overlaps for k=2,3,4. Optional --k5 checks the largest-overlap
example for k=5. Optional --milp solves the full distance models for k<=3
and needs scipy and numpy. The proof in the paper does not need any solver.
"""
from argparse import ArgumentParser
from itertools import combinations, product


def edge(g, a, b):
    assert a != b
    g.setdefault(a, set()).add(b)
    g.setdefault(b, set()).add(a)


def distances(g):
    # All-pairs BFS with bit sets for frontiers. No assigned coordinates are used.
    vertices = list(g)
    n = len(g)
    index = {x: i for i, x in enumerate(vertices)}
    nbr = [sum(1 << index[y] for y in g[x]) for x in vertices]
    full = (1 << n) - 1
    matrix = {}
    for i, s in enumerate(vertices):
        row = bytearray(n)
        seen = frontier = 1 << i
        level = 0
        while frontier:
            nxt = 0
            while frontier:
                bit = frontier & -frontier
                j = bit.bit_length() - 1
                frontier ^= bit
                row[j] = level
                nxt |= nbr[j]
            frontier = nxt & ~seen
            seen |= frontier
            level += 1
        assert seen == full
        matrix[s] = row
    return matrix, index


def distinguish(D, u, v):
    return {s for s, (a, b) in zip(D, zip(D[u], D[v])) if a != b}


def check_codes(D, S, cap=None):
    rows = (D[s] for s in S)
    if cap is not None:
        rows = ([min(cap, x) for x in D[s]] for s in S)
    assert len(set(zip(*rows))) == len(D)


def survives(D, T, cap):
    # One collision after deleting a landmark would refute fault tolerance.
    for z in T:
        check_codes(D, T - {z}, cap)


def independent_milp(D, k, goal):
    # One binary variable per vertex, with one full constraint for every pair.
    import numpy as np
    from scipy.optimize import Bounds, LinearConstraint, milp
    from scipy.sparse import csr_matrix
    m = np.array(list(D.values()), dtype=np.int16)
    a, b = np.triu_indices(len(D), 1)
    A = csr_matrix(m[a] != m[b], dtype=float)
    for lower, expected in ((1, k), (2, goal)):
        res = milp(np.ones(len(D)), integrality=1, bounds=Bounds(0, 1),
                   constraints=LinearConstraint(A, lower, np.inf),
                   options={"mip_rel_gap": 0.0})
        assert res.success and abs(res.fun - expected) < 1e-6
        assert abs(res.mip_dual_bound - expected) < 1e-6
        assert np.min(A @ np.rint(res.x)) >= lower
        print(f"  MILP demand {lower}: optimum {res.fun:.0f} ({len(a)} pairs)")


# In H the coordinates are (distance to r, distance to s).
POINTS = {'r': (0, 3), 's': (3, 0), 't': (3, 1), 'u': (3, 2)}
for letter, col, start, end in [('a', 1, 2, 4), ('b', 2, 1, 3),
                                ('c', 4, 1, 3), ('d', 5, 2, 3), ('e', 6, 3, 4)]:
    for row in range(start, end + 1):
        POINTS[letter + str(row)] = (col, row)

# Each line gives one vertex followed by its as-yet unlisted neighbours.
EDGES = """r a2 a3 a4
a2 b1 b2
a3 b2
a4 b3
b1 s u
b2 t u
b3 u
s t c1
t u c2
u c1 c2 c3
c1 d2
c2 c3 d2 d3
d2 e3
d3 e3 e4
e3 e4"""

# The first two entries are the pair. The rest are its distinguishers except s.
TABLE = """a2 a3 a2 a3 b1
b1 b3 a2 a4 b1 b3
a3 a4 a3 a4 b2 b3 t
d2 d3 c1 d2 d3 e4
e3 e4 c1 d2 e3 e4
c1 c2 c1 c2 c3 d3 e4 t
c1 c3 c1 c2 c3 d2 d3 e3
c2 c3 c2 c3 d2 d3 e3 e4 t
s u a3 a4 b2 b3 c2 c3 d3 e4 u"""


def half():
    g = {}
    for line in EDGES.splitlines():
        a, *others = line.split()
        for b in others:
            edge(g, a, b)
    return g


def check_half():
    g = half()
    D, idx = distances(g)
    assert set(g) == set(POINTS) and sum(map(len, g.values())) == 54
    assert {v: (D['r'][i], D['s'][i]) for v, i in idx.items()} == POINTS
    sets = []
    for line in TABLE.splitlines():
        a, b, *others = line.split()
        assert D[a][idx['r']] == D[b][idx['r']]
        assert distinguish(D, a, b) == set(others) | {'s'}
        sets.append(set(others))
    assert not set.intersection(*sets)
    V = set(g) - {'s'}
    def covers(z):
        return all(set(z) & w for w in sets)
    assert not any(covers(z) for z in combinations(V, 3))
    assert covers(['t', 'u', 'b1', 'c1'])
    print("H: all 17 labels, 27 edges, 9 exact rows and 560 triples checked.")


def small(h):
    g, B, C, T, options = {}, set(), set(), set(), []
    for i in range(2):
        part = half() if i < h else {'r': {'s', 'u'}, 's': {'r'}, 'u': {'r'}}
        for v in part:
            for w in part[v]:
                edge(g, (i, v), (i, w))
        B.add((i, 's'))
        C.add((i, 's' if i < h else 'u'))
        options.append([(i, 's')] if i < h else [(i, 's'), (i, 'u')])
        T.update((i, v) for v in (['s', 't', 'u', 'b1', 'c1'] if i < h else ['s', 'u']))
    edge(g, (0, 'r'), (1, 'r'))
    D, idx = distances(g)
    # Exhaust all metric bases and the full two-cover problem in pure Python.
    bases = {frozenset((a, b)) for a, b in combinations(g, 2)
             if len(set(zip(D[a], D[b]))) == len(g)}
    assert bases == {frozenset(x) for x in product(*options)}
    assert not any(len(set(row)) == len(g) for row in D.values())
    constraints = {sum(1 << idx[v] for v in distinguish(D, a, b))
                   for a, b in combinations(g, 2)}
    constraints = sorted(constraints, key=int.bit_count)
    def feasible(chosen, left):
        for mask in constraints:
            count = (mask & chosen).bit_count()
            if count >= 2:
                continue
            if left < 2 - count:
                return False
            choices = mask & ~chosen
            while choices:
                bit = choices & -choices
                if feasible(chosen | bit, left - 1):
                    return True
                choices ^= bit
            return False
        return True
    assert not feasible(0, 3 + 3*h)
    assert len(B & C) == h
    assert len(T) == 4 + 3*h
    for basis in bases:
        check_codes(D, basis, 10)
    survives(D, T, 10)
    return g, D, len(T)


def cube(m, r):
    return product(range(-r, r+1), repeat=m)


def near(a, b):
    return all(abs(x-y) <= 1 for x, y in zip(a, b))


def allocation(d):
    assert d >= 2
    A = list(cube(d, 1))
    X = [x for x in cube(d, 2) if any(x)]
    f = {}
    for a in A:
        for e in (-1, 1):
            x = tuple(t+e for t in a)
            if any(x):
                assert x not in f
                f[x] = a
    for e in (-1, 1):
        x = (0,) + (2*e,)*(d-1)
        y = (-e,) + (2*e,)*(d-1)
        assert f[x] == (-e,) + (e,)*(d-1) and y not in f
        f[y], f[x] = f[x], (e,)*d
    for x in X:
        f.setdefault(x, tuple(max(-1, min(1, t)) for t in x))
    assert len(f) == 5**d-1
    for a in A:
        fibre = [x for x in X if f[x] == a]
        assert len(fibre) >= 2 and all(near(x, a) for x in fibre)
        assert all(t == 1 or any(x[j] == t-1 for x in fibre) for j,t in enumerate(a))
    return A, X, f


def large(k, h):
    d, K = k-1, range(k)
    A, X, f = allocation(d)
    zero = (0,)*d
    g, labels, blocks, required = {}, {}, [], []
    B, C, T = set(), set(), set()
    for i in K:
        W = set()
        def node(kind, depth, x):
            v = (i, kind, x)
            vector = [6+b for b in x]
            vector.insert(i, depth)
            labels[v] = tuple(vector)
            W.add(v)
            return v
        s, u = node('s', 0, zero), node('u', 2, zero)
        H = {a: node('b', 1, a) for a in A}
        for v in H.values():
            edge(g, s, v)
            edge(g, u, v)
        for x in X:
            p, q = node('p', 2, x), node('q', 3, x)
            edge(g, p, q)
            edge(g, p, H[f[x]])
            if i < h and near(x, zero):
                edge(g, u, p)
                edge(g, u, q)
            if i < h:
                required.append((p, q, {s, H[f[x]], p, q}))
        for x,y in combinations(X, 2):
            if near(x, y):
                for a,b in product('pq', repeat=2):
                    edge(g, (i, a, x), (i, b, y))
        B.add(s)
        C.add(s if i < h else u)
        T.update([s, u])
        if i < h:
            T.update(H.values())
        else:
            assert g[s] == g[u]
        blocks.append((W, s, u, set(H.values())))
    for i,j in combinations(K, 2):
        for z in cube(k-2, 1):
            v = ('w', i, j, z)
            code = [6+t for t in z]
            code.insert(i, 3)
            code.insert(j, 3)
            labels[v] = tuple(code)
            for block, target in [(i, j), (j, i)]:
                t = target - int(block < target)
                for x in X:
                    if x[t] == -2 and near(x[:t]+x[t+1:], z):
                        for kind in 'pq':
                            edge(g, v, (block, kind, x))
    D, idx = distances(g)
    assert len(g) == len(set(labels.values())) == k*(3**d+2*5**d)+k*(k-1)//2*3**(k-2)
    for v in g:
        assert labels[v] == tuple(D[s][idx[v]] for _,s,_,_ in blocks)
    for p,q,want in required:
        assert distinguish(D, p, q) == want
    for i,(W,s,u,H) in enumerate(blocks):
        if i < h:
            assert distinguish(D,s,u) <= W-H
            assert set.intersection(*(w for p,q,w in required if p in W)) == {s}
        else:
            assert distinguish(D,s,u) == {s,u}
    assert len(B & C) == h and len(T) == 2*k + h*3**d
    check_codes(D, B, 8)
    check_codes(D, C, 8)
    survives(D, T, 8)
    return g, D, len(T)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit("Run without -O so assertions are active.")
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--max-k', default=4, type=int, choices=[2,3,4])
    parser.add_argument('--k5', action='store_true')
    parser.add_argument('--milp', action='store_true')
    args = parser.parse_args()
    check_half()
    cases = [(k,h) for k in range(2,args.max_k+1) for h in range(k+1)]
    if args.k5:
        cases.append((5,5))
    for k,h in cases:
        graph, matrix, opt = small(h) if k == 2 else large(k,h)
        print(f"k={k} h={h} n={len(graph)} edges={sum(map(len,graph.values()))//2} "
              f"diameter={max(map(max,matrix.values()))} ftdim={opt} OK", flush=True)
        if args.milp and k <= 3:
            independent_milp(matrix, k, opt)
    print("All requested checks passed.")
