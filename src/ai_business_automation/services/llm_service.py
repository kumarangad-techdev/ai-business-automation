"""Gemini access layer. Everything LLM-related lives here so it is easy to swap."""
import re
from langchain_google_genai import ChatGoogleGenerativeAI

from ..core.config import GEMINI_API_KEY, GEMINI_MODEL, MOCK_MODE
from ..schemas.business_request import BusinessRequest

EXTRACT_PROMPT = (
    "You extract structured business requests from messy text (English/Hinglish). "
    "Never invent facts: use null for unknown values and list them in missing_fields."
)


def _llm() -> ChatGoogleGenerativeAI:
    return ChatGoogleGenerativeAI(model=GEMINI_MODEL, google_api_key=GEMINI_API_KEY, temperature=0)


def _text(msg) -> str:
    c = msg.content
    if isinstance(c, str):
        return c
    return "".join(p.get("text", "") if isinstance(p, dict) else str(p) for p in c)


def extract_request(text: str) -> BusinessRequest:
    if MOCK_MODE:
        return _mock_extract(text)
    chain = _llm().with_structured_output(BusinessRequest)
    return chain.invoke([("system", EXTRACT_PROMPT), ("human", text)])


def write_summary(req: dict, result: dict, approval: dict | None) -> str:
    if MOCK_MODE:
        return f"Done: {req['summary']} -> {result.get('ref')}"
    prompt = (
        "Write a 2-sentence status update for the requester. Be factual.\n"
        f"Request: {req}\nResult: {result}\nApproval: {approval}"
    )
    try:
        return _text(_llm().invoke(prompt)).strip()
    except Exception:
        return f"Done: {req['summary']} -> {result.get('ref')}"


def _mock_extract(text: str) -> BusinessRequest:
    """Tiny heuristic extractor so the project runs without an API key."""
    low = text.lower()
    kinds = {"invoice": "invoice", "refund": "refund", "leave": "leave", "chhutti": "leave",
             "buy": "purchase", "purchase": "purchase", "laptop": "purchase", "bug": "support"}
    rtype = next((v for k, v in kinds.items() if k in low), "other")
    m = re.search(r"(?:rs\.?|inr|₹|\$|usd)?\s*(\d[\d,]*(?:\.\d+)?)", low)
    amount = float(m.group(1).replace(",", "")) if m else None
    who = re.search(r"(?:from|by|i am|i'm|mera naam)\s+([A-Z][a-zA-Z]+)", text)
    return BusinessRequest(
        request_type=rtype, requester=who.group(1) if who else None, summary=text[:90],
        amount=amount, currency="INR" if amount else None,
        priority="high" if "urgent" in low else "medium", missing_fields=[],
    )
