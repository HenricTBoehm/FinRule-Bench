"""Deterministic, lossless-at-JSON-value normalization of reference assessments.

Raw source bytes are never edited; no scientific release or adjudication implied.
"""
import argparse
import hashlib
import json
from pathlib import Path
from research.validate_reference import validate


def reject_duplicate_pairs(pairs):
    obj = {}
    for k, v in pairs:
        if k in obj:
            raise ValueError("Duplicate JSON key: " + k)
        obj[k] = v
    return obj


def reject_nonfinite(value):
    raise ValueError("Non-JSON numeric value: " + value)


def reject_float(value):
    # The versioned assessment template has no floating-point data fields.
    # Reject rather than silently round a number supplied with excess precision.
    raise ValueError("Floating numeric JSON field not supported by assessment template: " + value)


def normalize(source, dest):
    source, dest = Path(source), Path(dest)
    if source.resolve() == dest.resolve() or dest.exists():
        raise ValueError("Refuse to overwrite original or existing normalized file")
    original = source.read_bytes()
    obj = json.loads(original.decode("utf-8"), object_pairs_hook=reject_duplicate_pairs,
                     parse_constant=reject_nonfinite, parse_float=reject_float)
    errors = validate(obj)
    if errors:
        raise ValueError("Invalid assessment record: " + "; ".join(errors))
    normalized = (json.dumps(obj, sort_keys=True, indent=2, ensure_ascii=False,
                             allow_nan=False) + "\n").encode("utf-8")
    recovered = json.loads(normalized)
    if recovered != obj:
        raise AssertionError("Non-lossless JSON-value normalization")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(normalized)
    return {"original": str(source), "original_sha256": hashlib.sha256(original).hexdigest(),
            "normalized": str(dest), "normalized_sha256": hashlib.sha256(normalized).hexdigest(),
            "prior_exposure": obj["prior_exposure"], "reviewer_id": obj["reviewer_id"],
            "rule_version": obj["rule_version"], "raw_preserved": source.read_bytes() == original}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("dest", type=Path)
    args = p.parse_args()
    print(json.dumps(normalize(args.source, args.dest), indent=2))


if __name__ == "__main__":
    main()
