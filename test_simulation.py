
from simulation import calculate_bridge_stress, run_benchmark
import multiprocessing


def main():
    # Test the bridge calculations
    bridge = calculate_bridge_stress(
        span=100,
        load=500
    )

    print("\n--- BRIDGE SIMULATION ---")
    print("Span:", bridge["span_m"], "m")
    print("Load:", bridge["load_kN"], "kN")
    print("Maximum bending stress:",
          bridge["max_stress_MPa"], "MPa")
    print("Maximum deflection:",
          bridge["max_deflection_mm"], "mm")

    # Test sequential vs parallel execution
    print("\n--- HPC BENCHMARK ---")

    benchmark = run_benchmark(
        worker_count=2,
        task_count=4,
        iterations=50_000
    )

    for key, value in benchmark.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    multiprocessing.freeze_support()
    main()
