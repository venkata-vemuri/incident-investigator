"""Run every scenario N times against the real model and score the reports.
Usage: python evals/run_eval.py --runs 3     (needs ANTHROPIC_API_KEY set for this session only)"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from investigator.agent import investigate  # noqa: E402
from investigator.evalchecks import check_report, model_part  # noqa: E402
from investigator.incident import all_scenarios, load_incident  # noqa: E402
from investigator.llm import make_client, model_name  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=3)
    args = ap.parse_args()
    client, model = make_client(), model_name()
    totals = {"in": 0, "out": 0, "calls": 0}
    failures = []
    print(f"model: {model}, runs per incident: {args.runs}\n")
    for path in all_scenarios():
        incident = load_incident(path)
        passed, steps = {}, []
        for _ in range(args.runs):
            r = investigate(incident, client, model)
            totals["in"] += r.input_tokens
            totals["out"] += r.output_tokens
            steps.append(len(r.tool_calls))
            totals["calls"] += 1
            for name, ok in check_report(incident, r.text, r.hit_step_cap).items():
                passed[name] = passed.get(name, 0) + int(ok)
                if not ok:
                    failures.append((incident.id, name, model_part(r.text)))
        print(incident.id, f"(tool calls per run: {steps})")
        for name, n in passed.items():
            print(f"  {'ok  ' if n == args.runs else 'FAIL'} {name}: {n}/{args.runs}")
    print(f"\nreviews: {totals['calls']}, input tokens: {totals['in']}, output tokens: {totals['out']}")
    if failures:
        print("\n--- first failing report ---")
        i, name, text = failures[0]
        print(f"{i} / {name}\n{text}")


if __name__ == "__main__":
    main()
