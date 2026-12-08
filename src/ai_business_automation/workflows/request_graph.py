"""LangGraph workflow:

START -> extract -> validate -> (invalid) ------------------> END
                             -> (needs approval) -> human_approval -> (rejected) -> END
                             |                                      -> (approved) -> execute
                             -> (auto) -----------------------------------------> execute -> END
"""
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import interrupt

from ..core.config import APPROVAL_THRESHOLD
from ..services.llm_service import extract_request, write_summary
from ..tools.business_actions import run_tool
from .state import State

MONEY_TYPES = {"invoice", "purchase", "refund"}


def _log(state: State, msg: str) -> list[str]:
    return [*state.get("log", []), msg]


# ---- nodes -----------------------------------------------------------------
def extract_node(state: State):
    req = extract_request(state["raw_text"])
    return {"extracted": req.model_dump(), "status": "extracted",
            "log": _log(state, f"Extracted as '{req.request_type}'")}


def validate_node(state: State):
    r, errors = state["extracted"], []
    if not r.get("requester"):
        errors.append("Requester name is missing")
    if r["request_type"] in MONEY_TYPES and not (r.get("amount") and r["amount"] > 0):
        errors.append("A valid amount is required")
    errors += [f"Missing: {f}" for f in r.get("missing_fields") or []]

    amount = r.get("amount") or 0
    needs_approval = amount >= APPROVAL_THRESHOLD or r.get("priority") == "high"
    status = "invalid" if errors else "validated"
    note = "Validation failed" if errors else ("Approval required" if needs_approval else "Auto-approved by policy")
    return {"errors": errors, "needs_approval": needs_approval, "status": status,
            "log": _log(state, note)}


def human_approval_node(state: State):
    # Pauses the graph here; resumes when the API calls Command(resume=...)
    decision = interrupt({"request": state["extracted"], "question": "Approve this request?"})
    approved = bool(decision.get("approved"))
    return {"approval": decision, "status": "approved" if approved else "rejected",
            "log": _log(state, "Approved by human" if approved else "Rejected by human")}


def execute_node(state: State):
    result = run_tool(state["extracted"])
    result["notification"] = write_summary(state["extracted"], result, state.get("approval"))
    return {"result": result, "status": "completed", "log": _log(state, f"Executed: {result['action']}")}


# ---- routing ---------------------------------------------------------------
def after_validate(state: State):
    if state["errors"]:
        return END
    return "human_approval" if state["needs_approval"] else "execute"


def after_approval(state: State):
    return "execute" if state["status"] == "approved" else END


def build_graph():
    g = StateGraph(State)
    g.add_node("extract", extract_node)
    g.add_node("validate", validate_node)
    g.add_node("human_approval", human_approval_node)
    g.add_node("execute", execute_node)
    g.add_edge(START, "extract")
    g.add_edge("extract", "validate")
    g.add_conditional_edges("validate", after_validate, ["human_approval", "execute", END])
    g.add_conditional_edges("human_approval", after_approval, ["execute", END])
    g.add_edge("execute", END)
    # MemorySaver = dev only. Use PostgresSaver/SqliteSaver in production.
    return g.compile(checkpointer=MemorySaver())


graph = build_graph()
