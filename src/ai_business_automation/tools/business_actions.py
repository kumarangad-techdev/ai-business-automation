"""Business actions the agent can perform. Replace the stubs with real ERP/CRM/email calls."""
import uuid


def _ref(prefix: str) -> str:
    return f"{prefix}-{uuid.uuid4().hex[:6].upper()}"


def create_invoice(r: dict) -> dict:
    return {"action": "invoice_created", "ref": _ref("INV"), "amount": r.get("amount")}


def create_purchase_order(r: dict) -> dict:
    return {"action": "purchase_order_created", "ref": _ref("PO"), "amount": r.get("amount")}


def issue_refund(r: dict) -> dict:
    return {"action": "refund_issued", "ref": _ref("RF"), "amount": r.get("amount")}


def book_leave(r: dict) -> dict:
    return {"action": "leave_booked", "ref": _ref("LV")}


def open_ticket(r: dict) -> dict:
    return {"action": "ticket_opened", "ref": _ref("TCK")}


TOOLS = {
    "invoice": create_invoice,
    "purchase": create_purchase_order,
    "refund": issue_refund,
    "leave": book_leave,
    "support": open_ticket,
}


def run_tool(req: dict) -> dict:
    fn = TOOLS.get(req["request_type"], open_ticket)
    return fn(req)
