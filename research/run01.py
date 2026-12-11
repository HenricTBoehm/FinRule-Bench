"""Run 01 offline plan, scoring and synthetic dry-run. No model API calls.

Only an explicitly released rule/case/run configuration can produce a real plan.
The real production manifests distributed with this code remain HOLD.
"""
import argparse
import hashlib
import json
from pathlib import Path
from statistics import mean

from research.output_contract import INSTRUCTION
from research.scorer import score, summarize

ROOT = Path(__file__).resolve().parents[1]
FROZEN_RULE_BLOB = "e540d7fc0936201983276d9cef7724aa918a7d4b"
ARMS = ("A", "B")
ORDER = ("AB", "BA", "AB", "BA", "AB")
RULE_CODES = {f"BS0{i}" for i in range(1, 6)}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def git_blob(data):
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def assert_released(config, release, manifest, rule_bytes):
    """Separates technical preparation from owner and reference-release gates."""
    if config.get("status") != "GO" or manifest.get("status") != "GO" or release.get("status") != "GO":
        raise ValueError("HOLD: run configuration, productive manifest or reference release not approved")
    rs = manifest.get("rule_semantics", {})
    if rs.get("status") != "FROZEN" or not rs.get("approved_commit"):
        raise ValueError("HOLD: scientific-owner rule freeze not recorded")
    if config.get("rule_blob") != FROZEN_RULE_BLOB or git_blob(rule_bytes) != FROZEN_RULE_BLOB:
        raise ValueError("Source drift: frozen RSF-01-r3 blob mismatch")
    model = config.get("model", {})
    for key in ("provider", "model_id", "version", "max_output_tokens", "sampling"):
        if model.get(key) is None or model.get(key) == "":
            raise ValueError("HOLD: model configuration incomplete: " + key)
    if not isinstance(model["max_output_tokens"], int) or model["max_output_tokens"] <= 0:
        raise ValueError("Invalid output token ceiling")
    if config.get("order") != list(ORDER):
        raise ValueError("AB/BA order mismatch")


def prompt(arm, rules, table):
    if arm == "A":
        framing = "Evaluate BS01–BS05 conventionally. Give a brief justification for each rule. Respect unknown evidence."
    elif arm == "B":
        framing = ("Evaluate BS01–BS05. For each rule explicitly separate TABLE EVIDENCE, "
                   "INFERENCE, and RULE ASSESSMENT. Treat ambiguous evidence as uncertain. "
                   "Do not use the FINAL marker except on the terminal output line.")
    else:
        raise ValueError("Unknown arm")
    return ("FROZEN RSF-01-r3 RULES (the same in both arms):\n" + rules +
            "\n\nTASK VARIANT:\n" + framing + "\n\nSHARED FINAL CONTRACT:\n" + INSTRUCTION +
            "\n\nTABLE:\n" + table)


def build_jobs(config, cases, rules):
    if len(cases) != 5 or len({c["case_id"] for c in cases}) != 5:
        raise ValueError("Exactly five distinct cases required")
    if config.get("order") != list(ORDER):
        raise ValueError("Invalid planned order")
    jobs = []
    for index, case in enumerate(cases):
        table = case["table"]
        for arm in ORDER[index]:
            text = prompt(arm, rules, table)
            jobs.append({"run_id": config["run_id"], "sequence": len(jobs)+1,
                         "case_id": case["case_id"], "arm": arm,
                         "table_sha256": digest(table.encode("utf-8")),
                         "rule_blob": FROZEN_RULE_BLOB,
                         "model": config["model"], "prompt_sha256": digest(text.encode("utf-8")),
                         "prompt": text})
    return jobs


def read_released_cases(release, base):
    cases = release.get("cases", [])
    if len(cases) != 5 or len({c.get("case_id") for c in cases}) != 5:
        raise ValueError("Exactly five independent released cases required")
    patterns = []
    out = []
    for c in cases:
        codes = c.get("reference_codes")
        if not isinstance(codes, list) or set(codes) - RULE_CODES or len(set(codes)) != len(codes):
            raise ValueError("Invalid released code set")
        receipt = c.get("reference_lock_sha256")
        if not isinstance(receipt, str) or len(receipt) != 64 or any(x not in "0123456789abcdef" for x in receipt):
            raise ValueError("Missing or malformed reference lock digest")
        rel = Path(c["table_path"])
        resolved = (base / rel).resolve()
        if rel.is_absolute() or not resolved.is_relative_to(base.resolve()):
            raise ValueError("Table path must remain inside repository root")
        raw = resolved.read_bytes()
        if digest(raw) != c.get("table_sha256"):
            raise ValueError("Source drift: released table digest")
        out.append({"case_id": c["case_id"], "table": raw.decode("utf-8"),
                    "reference_codes": codes})
        patterns.append(tuple(sorted(codes)))
    nonempty = [x for x in patterns if x]
    if len(patterns) - len(nonempty) != 2 or len(nonempty) != 3 or len(set(nonempty)) != 3:
        raise ValueError("Pilot sample must have two clean and three distinct nonempty references")
    return out


def prepare_real(config_path, release_path, root=ROOT):
    config, release = load_json(config_path), load_json(release_path)
    manifest = load_json(root / "research/pilot_manifest.json")
    if config.get("status") != "GO" or release.get("status") != "GO" or manifest.get("status") != "GO":
        raise ValueError("HOLD: productive pilot has not passed separate release gates")
    rule_bytes = (root / "research/RULE_SEMANTICS_v0.1.2.md").read_bytes()
    assert_released(config, release, manifest, rule_bytes)
    cases = read_released_cases(release, root)
    jobs = build_jobs(config, cases, rule_bytes.decode("utf-8"))
    return jobs, cases


def usage(record):
    """Never infer missing provider usage/latency from token ceilings."""
    u = record.get("usage", {}) if record else {}
    result = {}
    for key in ("input_tokens", "output_tokens", "reasoning_tokens", "cached_tokens", "latency_ms"):
        value = u.get(key)
        if value is not None and (isinstance(value, bool) or not isinstance(value, int) or value < 0):
            raise ValueError("Invalid realized usage field: " + key)
        result[key] = value
        result[key + "_missing_reason"] = None if value is not None else (u.get(key + "_missing_reason") or "not reported")
    result["request_status"] = record.get("request_status", "NOT_RECORDED") if record else "NO_RECORD"
    result["failure_retry_events"] = record.get("failure_retry_events", []) if record else []
    return result


def evaluate(records, jobs, cases):
    expected = {c["case_id"]: c["reference_codes"] for c in cases}
    planned = {(j["case_id"], j["arm"]) for j in jobs}
    if len(jobs) != 10 or len(planned) != 10:
        raise ValueError("Expected ten unique planned calls")
    job_by_key = {(j["case_id"], j["arm"]): j for j in jobs}
    received = {}
    for record in records:
        k = record.get("case_id"), record.get("arm")
        if k not in planned or k in received:
            raise ValueError("Unexpected or duplicate response")
        job = job_by_key[k]
        if record.get("sequence") != job["sequence"] or record.get("prompt_sha256") != job["prompt_sha256"]:
            raise ValueError("Response sequence or prompt binding mismatch")
        received[k] = record
    rows = []
    for job in jobs:
        key = job["case_id"], job["arm"]
        rec = received.get(key)
        reply = rec.get("reply") if rec else None
        row = score(reply, expected[job["case_id"]]) if reply is not None else {
            "status": "MISSING_RESPONSE", "expected": sorted(expected[job["case_id"]]),
            "predicted": None, "exact": False, "tp": None, "fp": None, "fn": None}
        row.update({"case_id": job["case_id"], "arm": job["arm"],
                    "sequence": job["sequence"], "model": job["model"],
                    "prompt_sha256": job["prompt_sha256"], "table_sha256": job["table_sha256"],
                    "missing_record": rec is None, "usage": usage(rec)})
        rows.append(row)
    pairs = {"both_correct": 0, "only_A_correct": 0, "only_B_correct": 0, "neither_correct": 0}
    for case in cases:
        byarm = {r["arm"]: r for r in rows if r["case_id"] == case["case_id"]}
        a, b = byarm["A"]["exact"], byarm["B"]["exact"]
        pairs[("both_correct" if a and b else "only_A_correct" if a else
               "only_B_correct" if b else "neither_correct")] += 1
    by_arm = {}
    for arm in ARMS:
        arm_rows = [r for r in rows if r["arm"] == arm]
        # summarize remains the historical scorer for answered/abstain/invalid.
        stats = summarize(arm_rows)
        stats["missing_response"] = sum(r["status"] == "MISSING_RESPONSE" for r in arm_rows)
        stats["invalid_output"] = stats.pop("invalid")
        for metric in ("input_tokens", "output_tokens", "reasoning_tokens", "cached_tokens", "latency_ms"):
            observed = [r["usage"][metric] for r in arm_rows if r["usage"][metric] is not None]
            stats[metric + "_sum"] = sum(observed) if observed else None
            stats[metric + "_mean"] = mean(observed) if observed else None
            stats[metric + "_observed"] = len(observed)
        by_arm[arm] = stats
    return {"run_id": jobs[0]["run_id"], "planned_pairs": 5, "planned_calls": 10,
            "paired": pairs, "by_arm": by_arm, "records": rows}


def synthetic_dry_run():
    config = {"run_id": "Run01-SYNTHETIC", "order": list(ORDER),
              "model": {"provider": "simulation", "model_id": "no-model", "version": "synthetic",
                        "max_output_tokens": 400, "sampling": "none", "tool_access": []}}
    code_sets = [[], ["BS01"], ["BS03"], ["BS04"], ["BS05"]]
    cases = [{"case_id": f"SYN{i+1}", "table": f"SYNTHETIC TABLE {i+1}: A={100+i}, L=60, E={40+i}",
              "reference_codes": codes} for i, codes in enumerate(code_sets)]
    jobs = build_jobs(config, cases, "SYNTHETIC BS01–BS05 rules — TEST ONLY")
    records = []
    responses_b = ["NONE", "ABSTAIN", "BS06", "BS02", "BS05"]
    for job in jobs:
        ix = int(job["case_id"][-1]) - 1
        value = ((" ".join(code_sets[ix]) or "NONE") if job["arm"] == "A" else responses_b[ix])
        records.append({"case_id": job["case_id"], "arm": job["arm"],
                        "sequence": job["sequence"], "prompt_sha256": job["prompt_sha256"],
                        "reply": "Synthetic explanation\nFINAL: " + value,
                        "request_status": "SIMULATED", "failure_retry_events": [],
                        "usage": {"input_tokens": 80+ix, "output_tokens": 10+ix,
                                  "reasoning_tokens": None, "reasoning_tokens_missing_reason": "not instrumented",
                                  "cached_tokens": None, "cached_tokens_missing_reason": "not instrumented",
                                  "latency_ms": 100+ix}})
    return {"synthetic": True, "plan": [{k:v for k,v in j.items() if k != "prompt"} for j in jobs],
            "evaluation": evaluate(records, jobs, cases)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--synthetic-dry-run", action="store_true")
    parser.add_argument("--plan", action="store_true")
    parser.add_argument("--score", type=Path, help="JSON array of the ten call records")
    parser.add_argument("--config", type=Path, default=ROOT / "research/run01_config.json")
    parser.add_argument("--release", type=Path, default=ROOT / "research/run01_reference_release.json")
    parser.add_argument("--out", type=Path, help="write output JSON instead of stdout")
    args = parser.parse_args()
    if args.synthetic_dry_run:
        result = synthetic_dry_run()
    elif args.plan or args.score:
        jobs, cases = prepare_real(args.config, args.release)
        result = evaluate(load_json(args.score), jobs, cases) if args.score else {"jobs": jobs}
    else:
        parser.error("choose --synthetic-dry-run, --plan or --score")
    payload = json.dumps(result, indent=2, ensure_ascii=False, sort_keys=True) + "\n"
    if args.out:
        args.out.write_text(payload, encoding="utf-8")
    else:
        print(payload, end="")


if __name__ == "__main__":
    main()
