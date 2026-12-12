from dataclasses import replace

from incident_lab.graph import build_graph
from incident_lab.workers import Review, demo_workers


def test_demo_revises_then_approves():
    graph = build_graph(demo_workers())
    result = graph.invoke({"incident": "Kafka lag rose."})
    assert result["drafts"] == 2
    assert result["status"] == "approved"
    assert "Verify:" in result["plan"]
    assert result["evidence"].sources == ("consumer-lag",)


def test_supervisor_stops_after_second_rejection():
    workers = replace(
        demo_workers(), review=lambda *_: Review(approved=False, feedback="Escalate.")
    )
    result = build_graph(workers).invoke({"incident": "Kafka lag rose."})
    assert result["drafts"] == 2
    assert result["status"] == "needs_human_review"


def test_supervisor_accepts_first_draft_when_approved():
    workers = replace(
        demo_workers(), review=lambda *_: Review(approved=True, feedback="Accept.")
    )
    result = build_graph(workers).invoke({"incident": "Kafka lag rose."})
    assert result["drafts"] == 1
    assert result["status"] == "approved"
