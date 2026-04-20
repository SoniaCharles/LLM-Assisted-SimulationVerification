import csv
import time
from typing import Callable

from data_parser import ( 
    build_example_systems, 
    build_harder_example_systems, 
    build_failure_example_systems, 
    build_medium_example_systems
)
from llm_integration import (
    build_llm_prompt,
    generate_candidate_relation,
    generate_candidate_relation_with_refinement,
    ollama_generator
)
from transition_system import TransitionSystem
from verifier import verify_simulation


def real_generator(prompt: str) -> str:
    return ollama_generator(prompt, model="gemma3:latest")


def validate_systems(K1: TransitionSystem, K2: TransitionSystem):
    K1.validate()
    K2.validate()


def run_single_pass(
    case_name: str,
    run_id: int,
    K1: TransitionSystem,
    K2: TransitionSystem,
    generator: Callable[[str], str],
):
    start = time.perf_counter()

    try:
        relation, raw_output = generate_candidate_relation(
            K1, K2, text_generator=generator
        )
        valid, message = verify_simulation(K1, K2, relation)
        runtime = time.perf_counter() - start

        return {
            "test_case": case_name,
            "run_id": run_id,
            "mode": "single_pass",
            "success": valid,
            "iterations_used": 1,
            "runtime_sec": round(runtime, 6),
            "final_relation": str(relation),
            "raw_output": raw_output,
            "message": message,
        }
    except Exception as e:
        runtime = time.perf_counter() - start
        return {
            "test_case": case_name,
            "run_id": run_id,
            "mode": "single_pass",
            "success": False,
            "iterations_used": 1,
            "runtime_sec": round(runtime, 6),
            "final_relation": "",
            "raw_output": "",
            "message": f"ERROR: {e}",
        }


def run_refinement(
    case_name: str,
    run_id: int,
    K1: TransitionSystem,
    K2: TransitionSystem,
    generator: Callable[[str], str],
    max_iters: int = 3,
):
    start = time.perf_counter()

    try:
        result = generate_candidate_relation_with_refinement(
            K1,
            K2,
            text_generator=generator,
            max_iters=max_iters,
        )
        runtime = time.perf_counter() - start

        history = result.get("history", [])
        first_raw_output = history[0]["raw_output"] if history else ""
        last_raw_output = history[-1]["raw_output"] if history else ""

        return {
            "test_case": case_name,
            "run_id": run_id,
            "mode": "refinement",
            "success": result["success"],
            "iterations_used": result["iterations_used"],
            "runtime_sec": round(runtime, 6),
            "final_relation": str(result["final_relation"]),
            "raw_output": last_raw_output,
            "first_raw_output": first_raw_output,
            "message": result["final_message"],
        }
    except Exception as e:
        runtime = time.perf_counter() - start
        return {
            "test_case": case_name,
            "run_id": run_id,
            "mode": "refinement",
            "success": False,
            "iterations_used": 0,
            "runtime_sec": round(runtime, 6),
            "final_relation": "",
            "raw_output": "",
            "first_raw_output": "",
            "message": f"ERROR: {e}",
        }


def save_results_csv(results, filename="experiment_results_real.csv"):
    fieldnames = [
        "test_case",
        "run_id",
        "mode",
        "success",
        "iterations_used",
        "runtime_sec",
        "final_relation",
        "raw_output",
        "first_raw_output",
        "message",
    ]

    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)


def print_summary(results):
    print("\n=== Experiment Summary ===")
    print(
        f"{'Case':<12} {'Run':<5} {'Mode':<12} {'Success':<8} {'Iters':<6} {'Time(s)':<10}"
    )
    print("-" * 62)

    for row in results:
        print(
            f"{row['test_case']:<12} "
            f"{row['run_id']:<5} "
            f"{row['mode']:<12} "
            f"{str(row['success']):<8} "
            f"{row['iterations_used']:<6} "
            f"{row['runtime_sec']:<10}"
        )

    total = len(results)
    successes = sum(1 for r in results if r["success"])
    print("\nTotal runs:", total)
    print("Successful runs:", successes)
    print("Success rate:", f"{(successes / total * 100):.1f}%" if total else "0.0%")

    print("\n=== Per-Case Breakdown ===")
    case_names = sorted(set(r["test_case"] for r in results))
    for case in case_names:
        case_rows = [r for r in results if r["test_case"] == case]
        case_successes = sum(1 for r in case_rows if r["success"])
        print(
            f"{case}: {case_successes}/{len(case_rows)} successful "
            f"({(case_successes / len(case_rows) * 100):.1f}%)"
        )


def print_compact_analysis(results):
    print("\n=== Compact Analysis ===")

    single_rows = [r for r in results if r["mode"] == "single_pass"]
    refine_rows = [r for r in results if r["mode"] == "refinement"]

    if single_rows:
        s_ok = sum(1 for r in single_rows if r["success"])
        print(
            f"Single-pass success rate: {s_ok}/{len(single_rows)} "
            f"({(s_ok / len(single_rows) * 100):.1f}%)"
        )

    if refine_rows:
        r_ok = sum(1 for r in refine_rows if r["success"])
        avg_iters = sum(r["iterations_used"] for r in refine_rows) / len(refine_rows)
        print(
            f"Refinement success rate: {r_ok}/{len(refine_rows)} "
            f"({(r_ok / len(refine_rows) * 100):.1f}%)"
        )
        print(f"Average refinement iterations: {avg_iters:.2f}")

    repaired = 0
    comparable = 0
    for case in sorted(set(r["test_case"] for r in results)):
        max_run = max(r["run_id"] for r in results if r["test_case"] == case)
        for run_id in range(1, max_run + 1):
            single = next(
                (r for r in results if r["test_case"] == case and r["run_id"] == run_id and r["mode"] == "single_pass"),
                None,
            )
            refine = next(
                (r for r in results if r["test_case"] == case and r["run_id"] == run_id and r["mode"] == "refinement"),
                None,
            )
            if single and refine:
                comparable += 1
                if (not single["success"]) and refine["success"]:
                    repaired += 1

    if comparable:
        print(f"Runs improved by refinement/repair: {repaired}/{comparable}")


def show_one_prompt_example():
    """
    Optional helper so you can confirm the exact prompt format once.
    """
    K1, K2 = build_example_systems()
    prompt = build_llm_prompt(K1, K2)
    print("\n=== Sample Prompt Preview ===")
    print(prompt[:800], "...\n")


def main():
    runs_per_case = 3
    max_iters = 3

    # Turn this to True if you want to preview one prompt before experiments.
    preview_prompt = False

    if preview_prompt:
        show_one_prompt_example()

    test_cases = [
        ("small", build_example_systems()),
        ("medium", build_medium_example_systems()),
        ("hard", build_harder_example_systems()),
        ("failure_case", build_failure_example_systems()),
    ]

    for _, (K1, K2) in test_cases:
        validate_systems(K1, K2)

    results = []

    for case_name, (K1, K2) in test_cases:
        print(f"\n=== Running case: {case_name} ===")
        for run_id in range(1, runs_per_case + 1):
            print(f"Run {run_id}/{runs_per_case} - single_pass")
            results.append(
                run_single_pass(case_name, run_id, K1, K2, real_generator)
            )

            print(f"Run {run_id}/{runs_per_case} - refinement")
            results.append(
                run_refinement(case_name, run_id, K1, K2, real_generator, max_iters=max_iters)
            )

    save_results_csv(results)
    print_summary(results)
    print_compact_analysis(results)

    print("\nSaved detailed results to experiment_results_real.csv")


if __name__ == "__main__":
    main()