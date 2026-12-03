
from flask import Flask, render_template, request, jsonify
from simulation import calculate_bridge_stress, run_benchmark
import multiprocessing

app = Flask(__name__)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/simulate", methods=["POST"])
def simulate():
    try:
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({"error": "Please provide valid JSON input."}), 400

        span = float(data["span"])
        load = float(data["load"])
        workers = int(data["workers"])
        mode = data["mode"]

        task_count = int(data.get("task_count", 16))
        iterations = int(data.get("iterations", 500_000))
        repetitions = int(data.get("repetitions", 3))

        if not (10 <= span <= 500):
            return jsonify({
                "error": "Span must be between 10 and 500 metres."
            }), 400

        if not (10 <= load <= 100_000):
            return jsonify({
                "error": "Load must be between 10 and 100000 kN."
            }), 400

        if workers not in (2, 4, 8):
            return jsonify({
                "error": "Choose 2, 4, or 8 workers."
            }), 400

        if mode not in ("sequential", "parallel"):
            return jsonify({"error": "Invalid execution mode."}), 400

        if not (1 <= task_count <= 32):
            return jsonify({
                "error": "Task count must be between 1 and 32."
            }), 400

        if not (10_000 <= iterations <= 2_000_000):
            return jsonify({
                "error": "Iterations must be between 10000 and 2000000."
            }), 400

        if not (1 <= repetitions <= 5):
            return jsonify({
                "error": "Repetitions must be between 1 and 5."
            }), 400

        bridge = calculate_bridge_stress(span, load)

        benchmark = run_benchmark(
            worker_count=workers,
            task_count=task_count,
            iterations=iterations,
            repetitions=repetitions
        )

        selected_time = (
            benchmark["sequential_time_s"]
            if mode == "sequential"
            else benchmark["parallel_time_s"]
        )

        return jsonify({
            "bridge": bridge,
            "benchmark": benchmark,
            "selected_mode": mode,
            "selected_execution_time_s": selected_time
        })

    except (KeyError, TypeError, ValueError, OverflowError):
        return jsonify({
            "error": "Please provide valid simulation inputs."
        }), 400


if __name__ == "__main__":
    multiprocessing.freeze_support()
    app.run(debug=True)
