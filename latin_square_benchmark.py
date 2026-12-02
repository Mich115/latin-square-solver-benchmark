import os
import math
import time
import random
import matplotlib.pyplot as plt
from ortools.sat.python import cp_model

os.makedirs("assets", exist_ok=True)


def solve_latin_square_cp_sat(n: int, time_limit_sec: float = 30.0):
    model = cp_model.CpModel()
    grid = [[model.NewIntVar(1, n, f"x_{i}_{j}") for j in range(n)] for i in range(n)]

    for i in range(n):
        model.AddAllDifferent(grid[i])

    for j in range(n):
        model.AddAllDifferent([grid[i][j] for i in range(n)])

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = time_limit_sec

    start_time = time.perf_counter()
    status = solver.Solve(model)
    execution_time = time.perf_counter() - start_time

    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        result_matrix = [[solver.Value(grid[i][j]) for j in range(n)] for i in range(n)]
        return execution_time, True, result_matrix
    return execution_time, False, None


def calculate_column_conflicts(grid: list[list[int]], n: int) -> int:
    conflicts = 0
    for j in range(n):
        column = [grid[i][j] for i in range(n)]
        conflicts += n - len(set(column))
    return conflicts


def solve_latin_square_sa(
    n: int,
    max_iter: int = 1_000_000,
    initial_temp: float = 100.0,
    cooling_rate: float = 0.9995,
    seed: int = 42,
):
    rng = random.Random(seed)
    start_time = time.perf_counter()

    current_state = []
    for _ in range(n):
        row = list(range(1, n + 1))
        rng.shuffle(row)
        current_state.append(row)

    current_cost = calculate_column_conflicts(current_state, n)
    temperature = initial_temp

    if current_cost == 0:
        return (time.perf_counter() - start_time), True, current_state

    for _ in range(max_iter):
        if current_cost == 0:
            break

        r = rng.randint(0, n - 1)
        c1, c2 = rng.sample(range(n), 2)

        neighbor_state = [row.copy() for row in current_state]
        neighbor_state[r][c1], neighbor_state[r][c2] = (
            neighbor_state[r][c2],
            neighbor_state[r][c1],
        )

        neighbor_cost = calculate_column_conflicts(neighbor_state, n)
        cost_diff = neighbor_cost - current_cost

        if cost_diff <= 0 or rng.random() < math.exp(-cost_diff / temperature):
            current_state = neighbor_state
            current_cost = neighbor_cost

        temperature *= cooling_rate

        if temperature < 0.01 and current_cost > 0:
            temperature = initial_temp * 0.5

    execution_time = time.perf_counter() - start_time
    return execution_time, (current_cost == 0), current_state


def plot_benchmark_results(sizes, cp_times, sa_times):
    plt.figure(figsize=(10, 5))
    plt.plot(sizes, cp_times, marker="o", linewidth=2, label="OR-Tools CP-SAT (Exact)")
    plt.plot(sizes, sa_times, marker="s", linewidth=2, label="Simulated Annealing (Metaheuristic)")
    plt.yscale("log")
    plt.title("Latin Square Solver Scalability: OR-Tools CP-SAT vs. Simulated Annealing")
    plt.xlabel("Grid Size (N x N)")
    plt.ylabel("Execution Time [s] (Log Scale)")
    plt.xticks(sizes)
    plt.grid(True, which="both", linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    plt.savefig("assets/benchmark_comparison.png", dpi=150)
    plt.close()


def main():
    sizes = [3, 4, 8, 12, 16, 20, 24, 28]
    cp_times, sa_times = [], []

    print(f"{'Size (N)':<12}{'CP-SAT Time (s)':<20}{'CP-SAT Solved':<18}{'SA Time (s)':<16}{'SA Solved':<12}")

    for n in sizes:
        t_cp, solved_cp, _ = solve_latin_square_cp_sat(n)
        t_sa, solved_sa, _ = solve_latin_square_sa(n)
        cp_times.append(t_cp)
        sa_times.append(t_sa)
        print(f"{n:<12}{t_cp:<20.4f}{str(solved_cp):<18}{t_sa:<16.4f}{str(solved_sa):<12}")

    print("-" * 80)
    plot_benchmark_results(sizes, cp_times, sa_times)

    for sample_size in [4, 5, 6]:
        print(f"\nGenerated Latin Square ({sample_size}x{sample_size}):")
        _, _, matrix = solve_latin_square_cp_sat(sample_size)
        if matrix:
            for row in matrix:
                print("  ".join(f"{val:2d}" for val in row))


if __name__ == "__main__":
    main()