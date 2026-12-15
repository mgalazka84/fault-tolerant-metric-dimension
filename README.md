# The maximum fault-tolerant metric dimension

Python checks for the finite graphs in *The maximum fault-tolerant metric dimension*. All graphs are constructed in memory. The proofs in the paper are self-contained.

## Quick start

Use Python 3.10 or later with assertions enabled. Run the following commands from the repository root. Both use only the standard library.

```sh
python3 check_figures.py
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

To cite the exact code used in a run, select the commit in GitHub and copy its permanent URL. The scripts and documentation were developed with assistance from OpenAI's ChatGPT.
