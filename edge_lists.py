#!/usr/bin/env python3
"""Check or regenerate the five explicit undirected edge lists in graphs/."""

from argparse import ArgumentParser
from pathlib import Path
from verify import edge, half, large, distances

ROOT = Path(__file__).resolve().parent / 'graphs'


def name(v):
    if isinstance(v, str):
        return {'s': 'sigma', 'u': 'omega'}.get(v, v)
    if v[0] == 'w':
        _, i, j, z = v
        return f'w{i+1}{j+1}[{z[0]}]'
    i, kind, x = v
    if kind in ('s','u'):
        return f'{kind}{i+1}'
    prefix = 'h' if kind == 'b' else kind
    return f'{prefix}{i+1}[{x[0]},{x[1]}]'


def check(key, g, n, m, write):
    path = ROOT / (key + '.edges')
    labels = {name(v): v for v in g}
    assert len(labels) == len(g) == n
    pairs = sorted((name(x), name(y)) for x in g for y in g[x] if name(x) < name(y))
    assert len(pairs) == m
    text = ''.join(f'{a} {b}\n' for a,b in pairs)
    if write:
        path.parent.mkdir(exist_ok=True)
        path.write_text(text, encoding='ascii')
    records = path.read_text(encoding='ascii')
    assert records == text, f'Edge list differs from generation for {key}'
    other = {}
    for line in records.splitlines():
        a,b = line.split()
        edge(other, labels[a], labels[b])
    assert other == g
    D, _ = distances(other)
    diameter = max(map(max,D.values()))
    print(f'{key}: {n} vertices, {m} edges, diameter {diameter}. Round trip passed.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O so assertions are active.')
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true',help='Regenerate the edge lists before testing.')
    write = parser.parse_args().write
    check('H', half(), 17, 27, write)
    for ell in range(4):
        graph, _, _ = large(3,ell)
        check(f'G_3_{ell}', graph, 186, 1074+16*ell, write)
