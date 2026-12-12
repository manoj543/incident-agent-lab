import argparse
import os
import sys

from incident_lab.graph import build_graph
from incident_lab.workers import demo_workers, live_workers

DEMO_INCIDENT = "Kafka consumer lag increased after a traffic spike."


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the incident-response agent workflow.")
    parser.add_argument("incident", nargs="?", help="Incident description (live mode).")
    parser.add_argument("--demo", action="store_true", help="Run the scripted Kafka case.")
    parser.add_argument("--model", default=os.getenv("OLLAMA_MODEL", "qwen3:4b"))
    parser.add_argument("--base-url", default=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"))
    args = parser.parse_args()

    if args.demo and args.incident is not None:
        parser.error("--demo uses a fixed example. Omit the incident argument.")
    if not args.demo and not (args.incident or "").strip():
        parser.error("Provide an incident description or use --demo.")

    try:
        workers = demo_workers() if args.demo else live_workers(args.model, args.base_url)
        graph = build_graph(workers)
        incident = DEMO_INCIDENT if args.demo else args.incident.strip()
        for mode, event in graph.stream(
            {"incident": incident}, stream_mode=["updates", "values"]
        ):
            if mode == "updates":
                for node in event:
                    print(f"Completed {node}", file=sys.stderr)
            else:
                result = event
    except Exception as exc:
        print(f"Workflow failed ({type(exc).__name__}): {exc}", file=sys.stderr)
        return 1

    status = result["status"]
    sources = result["evidence"].sources
    review = result["review"]
    plan = result["plan"]
    print(f"Status: {status}")
    print(f"Runbooks: {', '.join(sources) or 'none retrieved'}")
    print(f"Reviewer: {review.feedback}")
    print(f"\n{plan}")
    return 0 if status == "approved" else 2


if __name__ == "__main__":
    raise SystemExit(main())
