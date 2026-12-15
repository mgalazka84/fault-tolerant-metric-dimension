#!/usr/bin/env python3
"""Check the graph data displayed in Figures 1–3 and Table 1, without TeX."""

from itertools import combinations
import verify


def check_edges(graph, vertices, paths):
    """Compare named paths in a diagram with the full induced edge set."""
    shown = []
    for path in paths:
        nodes = path.split()
        assert len(nodes) > 1
        for a, b in zip(nodes, nodes[1:]):
            shown.append(frozenset((vertices[a], vertices[b])))
    actual = {frozenset((u, v)) for u, v in combinations(vertices.values(), 2)
              if v in graph[u]}
    assert len(shown) == len(set(shown)) and set(shown) == actual
    return len(shown)


def bridge(graph, matrix, f):
    # The first two blocks are i and j. The third coordinate of w is 0.
    z, x = (0, 0), (-2, 0)
    assert f[x] == (-1, 1)
    vertices = {'w': ('w', 0, 1, (0,))}
    for block, side in enumerate('ij'):
        for label, kind, vector in [('s', 's', z), ('h', 'b', f[x]),
                                    ('p', 'p', x), ('q', 'q', x)]:
            vertices[label + side] = (block, kind, vector)
    bold = 'si hi pi w pj hj sj'
    assert check_edges(graph, vertices, [bold, 'pi qi w qj pj']) == 10
    labels = {'si': (0, 6), 'hi': (1, 5), 'pi': (2, 4), 'w': (3, 3),
              'pj': (4, 2), 'hj': (5, 1), 'sj': (6, 0),
              'qi': (3, 4), 'qj': (4, 3)}
    idx = {v: i for i, v in enumerate(matrix)}
    actual = {name: tuple(matrix[vertices[s]][idx[v]] for s in ('si', 'sj'))
              for name, v in vertices.items()}
    assert actual == labels
    assert len(bold.split()) - 1 == actual['sj'][0]
    print('Figure 1 passed. All 10 edges, 9 distance pairs and the shortest path agree.')


def two_pairs(graph, matrix, f):
    z, x, y = (0, 0), (-1, -1), (1, 1)
    assert f[x] == f[y] == z
    vertices = {'s': (0, 's', z), 'h': (0, 'b', z), 'u': (0, 'u', z),
                'px': (0, 'p', x), 'qx': (0, 'q', x),
                'py': (0, 'p', y), 'qy': (0, 'q', y)}
    paths = ['s h u', 'h px qx u px', 'h py qy u py']
    assert check_edges(graph, vertices, paths) == 10
    rows = [('px', 'qx', (1, 1, 0, 1, 1, 0, 0)),
            ('py', 'qy', (1, 1, 0, 0, 0, 1, 1))]
    both = set(graph)
    for p, q, dots in rows:
        expected = {v for v, dot in zip(vertices.values(), dots, strict=True) if dot}
        actual = verify.distinguish(matrix, vertices[p], vertices[q])
        assert actual == expected
        both &= actual
    assert both == {vertices['s'], vertices['h']}
    print('Figure 2 passed. All 10 edges and 14 matrix entries agree with the full graph.')


def rooted_graph():
    # The names s and u in verify.py represent sigma and omega in H.
    graph = verify.half()
    paths = ['r a2 b1 s c1 d2 e3 e4 d3', 'r a3 b2 a2', 'r a4 b3 u',
             's t u', 'b2 u c2 d2', 'c2 d3 e3', 'u c3 c2', 'b1 u c1', 'b2 t c2']
    assert check_edges(graph, {v: v for v in graph}, paths) == 27
    verify.check_half()
    print('Figure 3 and Table 1 passed.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O so assertions are active.')
    g, D, opt = verify.large(3, 3)
    assert len(g) == 186 and opt == 33
    _, _, allocation = verify.allocation(2)
    bridge(g, D, allocation)
    two_pairs(g, D, allocation)
    rooted_graph()

