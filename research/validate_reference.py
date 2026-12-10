"""Minimal structural validation; does not establish evidence truth or release."""
import argparse
import datetime
import hashlib
import json
import re
from pathlib import Path

RULES = {f"BS0{i}" for i in range(1, 6)}
PAIRS = {
    ("APPLICABLE", "PASS"),
    ("APPLICABLE", "VIOLATED"),
    ("APPLICABLE", "UNDETERMINED"),
    ("NOT_APPLICABLE", "NOT_ASSESSED"),
    ("UNDETERMINED", "UNDETERMINED"),
}
CHECKS = {f"C{i}" for i in range(1, 6)}

def nonempty(value):
    return isinstance(value, str) and bool(value.strip())

def validate(record):
    errors = []
    if not isinstance(record, dict):
        return ["record must be an object"]
    if record.get("schema_version") != "0.1.2":
        errors.append("schema_version must be 0.1.2")
    for field in ("case_id", "reviewer_id", "reviewer_type", "rule_version"):
        if not nonempty(record.get(field)):
            errors.append(f"{field}: nonempty string required")
    for field in ("configuration", "prior_exposure"):
        value = record.get(field)
        if not (nonempty(value) or isinstance(value, dict) and bool(value)):
            errors.append(f"{field}: explicit nonempty declaration required")
    for field in ("rule_sha256", "table_sha256"):
        value = record.get(field)
        if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{64}", value):
            errors.append(f"{field}: lowercase SHA-256 required")
    try:
        stamp = datetime.datetime.fromisoformat(record["completed_at"].replace("Z", "+00:00"))
        if stamp.tzinfo is None or stamp.utcoffset() is None:
            raise ValueError("timezone missing")
    except (KeyError, AttributeError, TypeError, ValueError):
        errors.append("completed_at: ISO-8601 timestamp with timezone required")
    rows = record.get("assessments")
    if not isinstance(rows, list) or len(rows) != 5:
        return errors + ["exactly five assessments required"]
    seen = []
    for i, row in enumerate(rows):
        if not isinstance(row, dict):
            errors.append(f"assessment {i}: object required")
            continue
        rule = row.get("rule")
        seen.append(rule if isinstance(rule, str) else "")
        prefix = f"assessment {i} ({rule})"
        a, f = row.get("applicability"), row.get("finding")
        if not isinstance(a, str) or not isinstance(f, str) or (a, f) not in PAIRS:
            errors.append(f"{prefix}: illegal applicability/finding pair")
        for field in ("reasoning", "uncertainty"):
            if not nonempty(row.get(field)):
                errors.append(f"{prefix}: {field} requires explicit text (none if absent)")
        evidence = row.get("table_evidence")
        if not isinstance(evidence, list) or not evidence or not all(nonempty(v) for v in evidence):
            errors.append(f"{prefix}: nonempty table evidence or explicit missing-evidence description required")
        coverage = row.get("coverage_evidence")
        if not isinstance(coverage, dict) or set(coverage) != CHECKS:
            errors.append(f"{prefix}: C1-C5 coverage entries required")
        else:
            for check, entry in coverage.items():
                if not isinstance(entry, dict) or entry.get("status") not in ("SUPPORTED", "CONTRADICTED", "UNKNOWN", "NOT_RELEVANT") or not nonempty(entry.get("reason")):
                    errors.append(f"{prefix}: {check} needs status and reason")
        if rule == "BS01" and f in ("PASS", "VIOLATED"):
            if not nonempty(row.get("calculation")) or not nonempty(row.get("selected_aggregates")):
                errors.append(f"{prefix}: aggregate scope and calculation required")
    if set(seen) != RULES or len(set(seen)) != 5:
        errors.append("BS01-BS05 must each occur exactly once")
    return errors

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", type=Path)
    args = parser.parse_args()
    raw = args.record.read_bytes()
    try:
        record = json.loads(raw)
    except (UnicodeError, json.JSONDecodeError) as exc:
        parser.exit(1, f"INVALID: {exc}\n")
    errors = validate(record)
    if errors:
        parser.exit(1, "INVALID:\n" + "\n".join(errors) + "\n")
    print("STRUCTURALLY VALID; not scientific release")
    print("record_sha256=" + hashlib.sha256(raw).hexdigest())

if __name__ == "__main__":
    main()
