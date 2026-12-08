from typing import TypedDict


class State(TypedDict, total=False):
    raw_text: str
    extracted: dict
    errors: list[str]
    needs_approval: bool
    approval: dict
    result: dict
    status: str
    log: list[str]
