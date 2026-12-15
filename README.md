# The maximum fault-tolerant metric dimension

Python checks for the finite graphs in *The maximum fault-tolerant metric dimension*. The programs construct the graphs in memory and provide explicit text files for the smallest examples. The proofs in the paper are self-contained.

## Quick start

Use Python 3.10 or later with assertions enabled. Run the following commands from the repository root. All six scripts use only the standard library in this mode.

```sh
python3 edge_lists.py
python3 check_figures.py
python3 search_h.py
python3 check_caps.py
python3 check_bases.py
python3 verify.py
```

For a quick test of the dimension-two construction, run `python3 verify.py --max-k 2`. A successful run of `verify.py` ends with `All requested checks passed.` A failed assertion gives a nonzero exit status.

## What the scripts check

For a graph of metric dimension $k$, let $\ell$ be the minimum size of the intersection of two metric bases, allowing the two bases to coincide. The target fault-tolerant dimension of the examples is $2k+\ell\,3^{k-1}$. In the code and logs, `h` denotes $\ell$. Indices start at zero.

| $k$ | Values of $\ell$ | Vertices per graph | Target sizes in order |
|---|---|---|---|
| 2 | 0, 1, 2 | 6, 20, 34 | 4, 7, 10 |
| 3 | 0, 1, 2, 3 | 186 | 6, 15, 24, 33 |
| 4 | 0, 1, 2, 3, 4 | 1162 | 8, 35, 62, 89, 116 |
| 5 | 5 only, optional | 6925 | 415 |

- [verify.py](verify.py) reconstructs the graphs and computes distances by breadth-first search. For $k=2$ it enumerates all metric bases and uses exact branching to exclude fault-tolerant sets below the stated size. For $k\ge 3$ it tests the coordinate allocation, distance vectors, distinguishing sets, basis intersection and robustness after each possible single loss from the proposed set. It also checks the stated distance caps. The default run covers all rows through $k=4$.
- [check_figures.py](check_figures.py) checks the finite data displayed in Figures 1 and 2 inside the 186-vertex graph with $k=\ell=3$. It compares the drawn edges, distance pairs, path length and indicator matrix with the full graph. For Figure 3 and Table 1 it verifies the 17 coordinates, 27 edges, nine sets of distinguishers and the obstruction for all 560 triples outside $\sigma$. The test data are encoded in Python. No manuscript file or TeX installation is needed.
- The internal vertex type `b` in `large()` represents a neighbour labelled $h_{i,a}$. In the rooted graph returned by `half()`, `s` and `u` represent $\sigma$ and $\omega$.

## Explicit edge lists

Each ASCII file contains one undirected edge per line, with two vertex names separated by a space. Each edge occurs once. There are no isolated vertices. The public labels use the paper's one-based indexing. In the program, block indices start at zero.

| Graph | Vertices | Edges | Diameter |
|---|---:|---:|---:|
| [H](graphs/H.edges) | 17 | 27 | 6 |
| [G₃,₀](graphs/G_3_0.edges) | 186 | 1074 | 10 |
| [G₃,₁](graphs/G_3_1.edges) | 186 | 1090 | 10 |
| [G₃,₂](graphs/G_3_2.edges) | 186 | 1106 | 10 |
| [G₃,₃](graphs/G_3_3.edges) | 186 | 1122 | 10 |

For $H$, `sigma` and `omega` are the two Greek labels in Figure 3. For the other files, `s1` is the first landmark and `u1` the other special vertex in its block. In `h1[-1,1]`, `p1[-2,0]` and `q1[-2,0]`, the two coordinates refer to positions 2 and 3. The label `w12[0]` joins blocks 1 and 2, with coordinate 0 in the remaining position. The allocation in Lemma 3.1 uses the first available coordinate as the distinguished one.

[edge_lists.py](edge_lists.py) independently reads back the files, checks the edge sets against the constructions and reports the orders, sizes and diameters. Use `python3 edge_lists.py --write` to regenerate the five files in place.

## Reconstructing the rooted graph

[search_h.py](search_h.py) gives an exhaustive reconstruction from the fixed coordinate labels, the nine rows of Table 1 and the edge count. It starts with all 39 coordinate-compatible pairs. If a third vertex has equal distances to two vertices, it must be adjacent to both or neither. The resulting constraints group the possible edges into classes. The search tests all 464 combinations of classes of total size 27. Exactly one labelled graph meets these fixed conditions. The explicit edge list in the graph generator is consulted only after the search. This is a reconstruction from the displayed data, with no assertion of uniqueness among all possible gadgets.

The script also finds the only vertex resolving all 14 within-column pairs alone and the minimum size of a set distinguishing each pair at least twice.

## All minimum bases

[check_bases.py](check_bases.py) enumerates subsets of increasing size. It checks every unordered pair of vertices using bit masks. For all seven graphs with $k=2,3$ it lists the number of minimum bases, their minimum pairwise overlap (including equal bases) and the number of vertices in all bases. It repeats the enumeration at the stated caps and checks equality of the complete families of bases.

## Distance caps

[check_caps.py](check_caps.py) uses exact integer set operations and exhaustive branching to find the smallest resolving set under each indicated cap. It forms one set of distinguishers for every vertex pair and discards redundant supersets. At each step a solution has to meet the first remaining set. Pairwise disjoint sets give a lower bound on the number of additional choices. Every returned set is checked against the full capped distance matrix.

| Construction | Cap | Metric dimension |
|---|---:|---:|
| Two joined copies of $H$ | 9 | 3 |
| Two joined copies of $H$ | 10 | 2 |
| $G_{3,\ell}$ for each $0\leq\ell\leq3$ | 7 | 5 |
| $G_{3,\ell}$ for each $0\leq\ell\leq3$ | 8 | 3 |

These are finite checks for the stated examples. The question of other constructions at smaller caps is separate.

## Reproducing the extended run

The reference run used CPython 3.12.16 and the versions in [requirements-milp.txt](requirements-milp.txt). The following commands use an isolated environment on Linux or macOS.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-milp.txt
.venv/bin/python verify.py --milp --k5
```

The `--milp` option solves two binary minimisation problems for each graph of dimension two or three. There is one variable per vertex. For each unordered pair of vertices, the sum of the variables of its distinguishers must be at least one for metric dimension and at least two for fault tolerance. The solver receives no structural lower bound. The script tests feasibility of the rounded solution and compares the numerical objective and dual bound with the expected values.

The `--k5` option adds the largest graph and can be run separately without SciPy. For $k=4,5$ the checks concern the constructions and witnesses. The lower bounds follow from the mathematical proof. All runs are deterministic in their reported graph counts and target sizes.

## Reference output

- [Full verification with both optional flags](results/checks.txt)
- [Checks of Figures 1–3 and Table 1](results/figures.txt)
- [Edge-list checks](results/edge_lists.txt)
- [Reconstruction and column tests](results/search_h.txt)
- [All minimum bases for dimensions two and three](results/bases.txt)
- [Exact checks of capped metric dimension](results/caps.txt)

To cite the exact code used in a run, select the commit in GitHub and copy its permanent URL. OpenAI's ChatGPT was used to develop the scripts and documentation.
