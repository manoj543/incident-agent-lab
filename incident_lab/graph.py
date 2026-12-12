"""The supervisor owns the routing and enforces the revision limit."""

from typing import Literal, NotRequired, TypedDict

from langgraph.graph import END, START, StateGraph

from incident_lab.workers import Evidence, Review, Workers

MAX_REVISIONS = 1


class IncidentState(TypedDict):
    incident: str
    evidence: NotRequired[Evidence]
    plan: NotRequired[str]
    review: NotRequired[Review]
    drafts: NotRequired[int]
    status: NotRequired[Literal["approved", "needs_human_review"]]


def build_graph(workers: Workers):
    def investigate(state: IncidentState):
        return {"evidence": workers.investigate(state["incident"])}

    def draft(state: IncidentState):
        review = state.get("review")
        plan = workers.draft(
            state["incident"], state["evidence"], state.get("plan", ""),
            review.feedback if review else "",
        )
        if not plan.strip():
            raise ValueError("The planner returned an empty plan.")
        return {"plan": plan, "drafts": state.get("drafts", 0) + 1}

    def review(state: IncidentState):
        return {"review": workers.review(state["incident"], state["evidence"], state["plan"])}

    def supervisor(state: IncidentState):
        if state["review"].approved:
            return {"status": "approved"}
        if state["drafts"] > MAX_REVISIONS:
            return {"status": "needs_human_review"}
        return {}

    def next_step(state: IncidentState) -> Literal["draft", "__end__"]:
        return END if "status" in state else "draft"

    graph = StateGraph(IncidentState)
    graph.add_node("investigate", investigate)
    graph.add_node("draft", draft)
    graph.add_node("review", review)
    graph.add_node("supervisor", supervisor)
    graph.add_edge(START, "investigate")
    graph.add_edge("investigate", "draft")
    graph.add_edge("draft", "review")
    graph.add_edge("review", "supervisor")
    graph.add_conditional_edges("supervisor", next_step)
    return graph.compile()
