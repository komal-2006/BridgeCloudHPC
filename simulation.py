
import time
import math
import multiprocessing
import statistics
import numpy as np


def calculate_bridge_stress(span, load):
    """
    Simplified educational beam model.

    Assumptions:
    - Simply supported beam
    - Uniformly distributed load
    - Rectangular cross-section
    - Linear elastic material
    """

    width = 0.5
    height = 1.0
    youngs_modulus = 200e9

    total_load = load * 1000
    distributed_load = total_load / span

    moment_of_inertia = width * height**3 / 12

    max_moment = distributed_load * span**2 / 8

    max_stress_pa = max_moment * (height / 2) / moment_of_inertia
    max_stress_mpa = max_stress_pa / 1e6

    max_deflection_m = (
        5 * distributed_load * span**4
        / (384 * youngs_modulus * moment_of_inertia)
    )

    return {
        "span_m": span,
        "load_kN": load,
        "max_stress_MPa": round(max_stress_mpa, 3),
        "max_deflection_mm": round(max_deflection_m * 1000, 3),
    }


def workload_task(task):
    """
    CPU-intensive numerical benchmark task.

    This measures computation performance. It is separate
    from the simplified bridge stress calculation.
    """

    task_id, iterations = task

    x = np.linspace(0.1, 10, iterations)
    result = np.sum(np.sin(x) ** 2 + np.cos(x) ** 2)

    return task_id, float(result)


def execute_sequential(tasks):
    """Execute all tasks in a single process."""

    return [workload_task(task) for task in tasks]


def execute_parallel(tasks, worker_count):
    """Execute tasks using local multiprocessing."""

    with multiprocessing.Pool(processes=worker_count) as pool:
        return pool.map(workload_task, tasks)


def results_are_equal(first, second):
    """Check that both execution modes produce matching results."""

    first = sorted(first)
    second = sorted(second)

    if len(first) != len(second):
        return False

    return all(
        task_id_a == task_id_b
        and math.isclose(value_a, value_b, rel_tol=1e-9, abs_tol=1e-9)
        for (task_id_a, value_a), (task_id_b, value_b)
        in zip(first, second)
    )


def run_benchmark(
    worker_count=4,
    task_count=16,
    iterations=500_000,
    repetitions=3
):
    """
    Compare sequential and parallel execution.

    Median execution times across repeated runs reduce
    the effect of unusually fast or slow individual runs.

    The function preserves the existing benchmark fields
    used by the dashboard and adds further performance metrics.
    """

    if worker_count not in (2, 4, 8):
        raise ValueError("Worker count must be 2, 4, or 8.")

    if task_count < 1:
        raise ValueError("Task count must be at least 1.")

    if iterations < 1:
        raise ValueError("Iterations must be at least 1.")

    if repetitions < 1:
        raise ValueError("Repetitions must be at least 1.")

    tasks = [
        (task_id, iterations)
        for task_id in range(task_count)
    ]

    sequential_times = []
    parallel_times = []

    sequential_results = None
    parallel_results = None

    # Warm up NumPy before recording benchmark measurements.
    workload_task((0, min(iterations, 10_000)))

    # Run both modes repeatedly to reduce timing variability.
    for _ in range(repetitions):
        start = time.perf_counter()
        current_sequential_results = execute_sequential(tasks)
        sequential_times.append(time.perf_counter() - start)

        start = time.perf_counter()
        current_parallel_results = execute_parallel(tasks, worker_count)
        parallel_times.append(time.perf_counter() - start)

        # Keep the latest results for validation.
        sequential_results = current_sequential_results
        parallel_results = current_parallel_results

    sequential_time = statistics.median(sequential_times)
    parallel_time = statistics.median(parallel_times)

    results_match = results_are_equal(
        sequential_results,
        parallel_results
    )

    speedup = (
        sequential_time / parallel_time
        if parallel_time > 0
        else 0.0
    )

    parallel_efficiency = speedup / worker_count

    return {
        "task_count": task_count,
        "worker_count": worker_count,
        "iterations_per_task": iterations,
        "repetitions": repetitions,
        "sequential_time_s": round(sequential_time, 4),
        "parallel_time_s": round(parallel_time, 4),
        "sequential_median_time_s": round(sequential_time, 4),
        "parallel_median_time_s": round(parallel_time, 4),
        "sequential_runs_s": [
            round(value, 4) for value in sequential_times
        ],
        "parallel_runs_s": [
            round(value, 4) for value in parallel_times
        ],
        "speedup": round(speedup, 3),
        "parallel_efficiency_percent": round(
            parallel_efficiency * 100, 2
        ),
        "results_match": results_match,
        "execution_environment": "Local multiprocessing",
    }


if __name__ == "__main__":
    multiprocessing.freeze_support()

    benchmark = run_benchmark(
        worker_count=2,
        task_count=4,
        iterations=50_000,
        repetitions=3
    )

    print("\n--- HPC BENCHMARK ---")
    for key, value in benchmark.items():
        print(f"{key}: {value}")
