# Latin Square Solver Benchmark (CP-SAT vs. Simulated Annealing)

Performance and scalability benchmark comparing exact constraint programming (**Google OR-Tools CP-SAT**) against a custom **Simulated Annealing** metaheuristic (with reheating) for generating $N \times N$ Latin Squares.

## Approach Comparison

- **Exact Constraint Programming (`solve_latin_square_cp_sat`)** - Models rows and columns as `AllDifferent` global constraints over integer decision variables $x_{i,j} \in \{1, \dots, N\}$.
- **Simulated Annealing (`solve_latin_square_sa`)** - Initializes each row as a valid random permutation (eliminating row conflicts by construction), minimizes column conflicts via pairwise element swaps, and applies geometric cooling with a reheating threshold to escape local minima.

## Scalability Benchmark

![Benchmark Comparison](assets/benchmark_comparison.png)

## Installation & Usage

```bash
pip install -r requirements.txt
python latin_square_benchmark.py