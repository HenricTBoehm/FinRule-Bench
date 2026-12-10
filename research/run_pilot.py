"""Offline prompt preparation and paired scoring; no model calls."""
import argparse
import hashlib
import json
from pathlib import Path
import re
from research.output_contract import INSTRUCTION
from research.scorer import score, summarize

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "research"
def load(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))

def git_blob(path):
    data = path.read_bytes()
    return hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()

def prepare():
    m = load("pilot_manifest.json")
    if m["status"] != "GO":
        raise ValueError("HOLD: preflight not released")
    audit = load("preflight_audit.json")
    if audit["status"] != "GO":
        raise ValueError("HOLD: audit not released")
    for path, digest in m["source_blobs"].items():
        if git_blob(ROOT/path) != digest:
            raise ValueError("Source drift: "+path)
    cases = m["cases"]
    names = [c["company"] for c in cases]
    if len(names) != 5 or len(set(names)) != 5:
        raise ValueError("Exactly five distinct approved cases required")
    if set(names) & set(load("quarantine.json")["cases"]):
        raise ValueError("Quarantined case")
    for c in cases:
        a = audit["cases"].get(c["company"], {})
        if a.get("status") != "GO" or a.get("key") != c["expected"]:
            raise ValueError("Unapproved or inconsistent case")
    md = (ROOT/"data/multi_rule_violation/BS/BS-MIXED-100.md").read_text(encoding="utf-8")
    tables = {}
    for part in re.split(r"^## ", md, flags=re.M)[1:]:
        name, _, table = part.partition("\n")
        if name.strip() in tables:
            raise ValueError("Duplicate table")
        tables[name.strip()] = table.strip()
    rules = (ROOT/"task/hard/BS/FinGPT/hard_zero_shot_BS_fingpt.py").read_text(encoding="utf-8")
    rules = "\n".join(line for line in rules.splitlines() if re.match(r"^BS0[1-5]:", line))
    if len(rules.splitlines()) != 5:
        raise ValueError("Rule extraction failed")
    jobs = []
    for i,c in enumerate(cases):
        for arm in (("A","B") if i%2==0 else ("B","A")):
            extra = ("Evaluate each rule against the supplied table. Explain your checks."
                     if arm=="A" else
                     "Identify object and scope; distinguish evidence from inference. Check each rule against the table, record uncertainty, then adjudicate the proposed violation list. Do not treat unverified findings as final.")
            jobs.append({"company":c["company"],"arm":arm,"prompt":rules+"\n"+extra+"\n"+INSTRUCTION+"\n---\n"+tables[c["company"]]})
    return jobs, cases

def evaluate(records, jobs, cases):
    expected = {c["company"]:c["expected"] for c in cases}
    planned = {(j["company"],j["arm"]) for j in jobs}
    seen = {}
    for r in records:
        k = (r["company"],r["arm"])
        if k not in planned or k in seen:
            raise ValueError("Unexpected or duplicate response")
        seen[k] = r["reply"]
    rows = {arm:[] for arm in ("A","B")}
    for company, arm in sorted(planned):
        row = score(seen.get((company,arm)), expected[company])
        row["company"] = company
        row["missing"] = (company,arm) not in seen
        rows[arm].append(row)
    return {arm:{"rows":rs,"metrics":summarize(rs)} for arm,rs in rows.items()}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--responses",type=Path,help="JSON array with company, arm, reply")
    args = p.parse_args()
    jobs,cases = prepare()
    print(json.dumps(evaluate(json.loads(args.responses.read_text(encoding="utf-8")),jobs,cases)
                     if args.responses else jobs,ensure_ascii=False,indent=2))

if __name__ == "__main__":
    main()
