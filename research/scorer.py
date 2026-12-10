"""Score planned cases without treating abstention as NONE."""
from research.output_contract import parse, CODES

def score(reply, expected):
    expected = frozenset(expected)
    if not expected <= CODES:
        raise ValueError("Invalid reference code")
    result = parse(reply)
    row = {"status": result.status, "expected": sorted(expected),
           "predicted": sorted(result.codes) if result.status == "ANSWERED" else None,
           "exact": False, "tp": None, "fp": None, "fn": None}
    if result.status == "ANSWERED":
        row.update(exact=result.codes == expected, tp=len(result.codes & expected),
                   fp=len(result.codes - expected), fn=len(expected - result.codes))
    return row

def summarize(rows):
    n = len(rows)
    answered = [r for r in rows if r["status"] == "ANSWERED"]
    correct = sum(r["exact"] for r in answered)
    tp, fp, fn = (sum(r[k] for r in answered) for k in ("tp", "fp", "fn"))
    return {"planned": n, "answered": len(answered),
            "abstain": sum(r["status"] == "ABSTAIN" for r in rows),
            "invalid": sum(r["status"] == "INVALID_OUTPUT" for r in rows),
            "coverage": len(answered)/n if n else None,
            "overall_exact": correct/n if n else None,
            "answered_exact": correct/len(answered) if answered else None,
            "answered_micro_f1": 2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else None}
