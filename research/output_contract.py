"""Strict shared output contract; never scan reasoning for codes."""
import re
from dataclasses import dataclass

CODES = frozenset(f"BS0{i}" for i in range(1, 6))
INSTRUCTION = ("End with exactly one standalone final line: FINAL: NONE, "
               "FINAL: ABSTAIN, or FINAL: followed by distinct space-separated "
               "violation codes BS01 through BS05. NONE means all applicable "
               "rules pass; ABSTAIN means insufficient basis for a final answer.")

@dataclass(frozen=True)
class Result:
    status: str
    codes: frozenset = frozenset()

def parse(reply):
    if not isinstance(reply, str):
        return Result("INVALID_OUTPUT")
    lines = reply.strip().splitlines()
    markers = [line.strip() for line in lines
               if re.match(r"^\s*FINAL\s*:", line, re.I)]
    if len(markers) != 1 or not lines or markers[0] != lines[-1].strip():
        return Result("INVALID_OUTPUT")
    match = re.fullmatch(r"FINAL: (NONE|ABSTAIN|BS0[1-5](?: BS0[1-5])*)", markers[0])
    if not match:
        return Result("INVALID_OUTPUT")
    value = match.group(1)
    if value == "ABSTAIN":
        return Result("ABSTAIN")
    if value == "NONE":
        return Result("ANSWERED")
    tokens = value.split()
    if len(tokens) != len(set(tokens)):
        return Result("INVALID_OUTPUT")
    return Result("ANSWERED", frozenset(tokens))
