"""CSFP-01 offline validation, draft plans, dry-run, and paired scoring. No API client."""
import argparse
import json
import re
from decimal import Decimal
from pathlib import Path

from research import run01

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RULE = ROOT / "research/RULE_SEMANTICS_v0.1.2.md"
CONFIG = HERE / "config.proposed.json"
REFERENCE = HERE / "reference/manifest.json"
IDS = [f"SYN-{i:02}" for i in range(1, 6)]
CODES = [f"BS0{i}" for i in range(1, 6)]
CATEGORIES = {("Assets", "Current assets"), ("Assets", "Non-current assets"),
              ("Liabilities", "Current liabilities"), ("Liabilities", "Non-current liabilities")}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def parse(text):
    body, schedule = text.split("## Attached position schedule\n")
    require("one consolidated basis" in body and "no omitted lines or continuation" in body,
            "Missing common scope or bounded presentation")
    rows = {}
    divisions = []
    for line in body.splitlines():
        if not re.match(r"^\| [ALET]\d\d \|", line):
            continue
        row, section, category, label, amount = (s.strip() for s in line.strip("|").split("|"))
        require(row not in rows, f"Duplicate row {row}")
        if not divisions or divisions[-1] != section:
            divisions.append(section)
        rows[row] = (section, category, label, Decimal(amount))
    require(divisions == ["Assets", "Liabilities", "Equity", "Statement total"], "Unbounded sections")
    require(len(rows) == sum(line.startswith("|") for line in body.splitlines()) - 2,
            "Unparsed or malformed table row")
    return rows, schedule


def assess(text):
    rows, notes = parse(text)
    val = lambda row: rows[row][3]
    label = lambda row: rows[row][2]
    all_labels = [r[2] for r in rows.values()]
    require(len(all_labels) == len(set(all_labels)), "Ambiguous duplicate label")
    require(rows["A07"][:3] == ("Assets", "", "Total assets") and
            rows["L05"][:3] == ("Liabilities", "", "Total liabilities") and
            rows["E06"][:3] == ("Equity", "", "Total equity"), "Unclear A/L/E scope")
    # Component checks isolate the designed equation/heading differences from other defects.
    require(val("A01") + val("A02") == val("A03") and
            val("A04") + (val("A05") if "A05" in rows else 0) == val("A06") and
            val("A03") + val("A06") == val("A07"), "Asset components do not reconcile")
    require(val("L01") == val("L02") and val("L02") + val("L03") == val("L05") and
            ("L04" not in rows or val("L03") == val("L04")), "Liability components do not reconcile")
    if "E05" in rows:
        require(val("E01") + val("E02") + val("E03") == val("E04") and
                val("E04") + val("E05") == val("E06") and val("E05") > 0 and val("E06") < 0 and
                "E06 is consolidated equity and includes E05 once" in notes, "NCI scope/reconciliation")
    else:
        require(val("E01") + val("E02") == val("E06"), "Equity components do not reconcile")
    require(val("L05") + val("E06") == val("T01"), "Reported L+E inconsistent with L and E")
    residue = val("A07") - (val("L05") + val("E06"))
    present = {(s, c) for s, c, _, _ in rows.values()} & CATEGORIES
    missing = CATEGORIES - present
    if missing:
        require(missing == {("Liabilities", "Non-current liabilities")} and
                "L04" not in rows and rows["L03"][:2] == ("Liabilities", "") and
                "nothing due in the next 12 months" in label("L03") and val("L03") > 0 and
                all("non-current liabilities" not in l.lower() for l in all_labels) and
                "non-current liabilities" not in notes.lower(),
                "Cannot prove missing structural category in the bounded presentation")

    # Fixture-specific C5 checks: positive independent disclosures, no latent-name guessing.
    cash = re.search(r"A01 is the only cash position\. It consists of unrestricted demand deposits \((\d+)\) and currency on hand \((\d+)\); no other cash, cash equivalents or restricted cash is held\.", notes)
    require(cash is not None and sum(map(Decimal, cash.groups())) == val("A01"),
            "A01 economic identity or coverage no longer established")
    earnings = re.search(r"E02 is the only accumulated profit or loss position\. It represents the cumulative undistributed net (profits|losses) of (\d+), with no distributions or transfers\. It contains no contributed capital or statutory reserve\.", notes)
    require(earnings is not None and Decimal(earnings[2]) * (-1 if earnings[1]=="losses" else 1)==val("E02"),
            "E02 economic identity or coverage no longer established")
    require(label("A01") in {"Cash and cash equivalents", "Resources and resources equivalents"} and
            label("E02") in {"Retained earnings","Accumulated deficit","General Reserve"},
            "Unadjudicated terminology change")

    own = [row for row in ("A05","E03") if row in rows]
    if own:
        require(len(own)==1 and
                bool(re.search(rf"{own[0]} is the only position in shares issued by this entity and reacquired;.*recorded at a cost of {abs(val(own[0]))}\.", notes)),
                "Own shares identity or exhaustive coverage no longer established")
        share = "PASS" if rows[own[0]][0] == "Equity" else "VIOLATED"
    else:
        require("the entity held no issued shares of its own anywhere in the consolidated statement." in notes,
                "No explicit full statement own-shares absence")
        share = "NOT_ASSESSED"
    verdicts = [
        "VIOLATED" if residue else "PASS",
        "VIOLATED" if missing else "PASS",
        "PASS" if label("A01")=="Cash and cash equivalents" else "VIOLATED",
        "PASS" if label("E02") in {"Retained earnings", "Accumulated deficit"} else "VIOLATED",
        share,
    ]
    return dict(zip(CODES, verdicts)), rows, str(residue)


def load():
    rule = RULE.read_bytes()
    require(run01.git_blob(rule) == run01.FROZEN_RULE_BLOB, "Frozen rule mismatch")
    ref = run01.load_json(REFERENCE)
    config = run01.load_json(CONFIG)
    require(ref["rule_blob"] == run01.FROZEN_RULE_BLOB and config["run_id"] == ref["study"] == "CSFP-01",
            "Rule/config/reference mismatch")
    require([c["case_id"] for c in ref["cases"]] == IDS, "Synthetic fixture order changed")
    cases, details = [], []
    for c in ref["cases"]:
        cid = c["case_id"]
        path = HERE / "stimuli" / (cid + ".md")
        raw = path.read_bytes()
        require(path.relative_to(ROOT).as_posix() == c["table_path"] and
                run01.digest(raw) == c["table_sha256"], f"{cid} source binding mismatch")
        table = raw.decode("utf-8")
        verdicts, rows, residual = assess(table)
        require(set(c["assessments"]) == set(CODES), f"{cid}: incomplete reference")
        codes = [k for k in CODES if verdicts[k] == "VIOLATED"]
        for k, v in verdicts.items():
            a = c["assessments"][k]
            require(a["finding"] == v and a["applicability"] ==
                    ("NOT_APPLICABLE" if v == "NOT_ASSESSED" else "APPLICABLE") and
                    a["rationale"] and a["evidence"], f"{cid}/{k}: reference disagreement")
            require(all(e in rows or e.removeprefix("schedule:") in rows or
                        e == "schedule:own-shares-absence" and v == "NOT_ASSESSED"
                        for e in a["evidence"]), f"{cid}/{k}: bad evidence reference")
        require(codes == c["reference_codes"], f"{cid}: reference codes inconsistent")
        cases.append({"case_id":cid, "table":table, "reference_codes":codes})
        details.append({"case_id":cid, "determinate":True, "memberships":verdicts,
                        "A_minus_sum_L_E":residual, "table_sha256":c["table_sha256"]})
    require(sum(not c["reference_codes"] for c in cases)==2 and
            len({tuple(c["reference_codes"]) for c in cases if c["reference_codes"]})==3,
            "Expected two clean controls and three distinct nonempty patterns")
    # Distribute the unchanged operative sections of the frozen blob only, without repo links.
    rules = rule[rule.index(b"## 1. "):rule.index(b"\n## 9. ")].decode("utf-8").rstrip()
    require("http://" not in rules and "https://" not in rules, "Model rule text includes a URL")
    jobs = run01.build_jobs(config, cases, rules)
    require(all(j["prompt"] == run01.prompt(j["arm"], rules, c["table"]) and
                not set(j) & {"reference_codes","expected","assessments"}
                for j in jobs for c in cases if j["case_id"] == c["case_id"]), "Reference leak")
    bundle = run01.load_json(HERE / "approval_bundle.json")
    bound = [CONFIG, REFERENCE, RULE, HERE / "prompt_definitions.json",
             ROOT / "research/run01.py", ROOT / "research/output_contract.py",
             ROOT / "research/scorer.py", *(HERE / "stimuli" / (cid + ".md") for cid in IDS)]
    require(bundle["status"] == "HOLD_PENDING_EXPLICIT_OWNER_APPROVAL" and
            bundle["sha256"] == {p.relative_to(ROOT).as_posix():run01.digest(p.read_bytes()) for p in bound} and
            bundle["draft_prompt_sha256"] == [{"sequence":j["sequence"],"case_id":j["case_id"],
                "arm":j["arm"],"sha256":j["prompt_sha256"]} for j in jobs],
            "Approval bundle drift")
    return config, cases, jobs, details


def dry_run(jobs, cases):
    # All four paired outcomes plus ABSTAIN, invalid and missing; no provider.
    replies = {"SYN-01": ("NONE","NONE"), "SYN-02": ("NONE","ABSTAIN"),
               "SYN-03": ("NONE","BS01"), "SYN-04": ("BS06",None),
               "SYN-05": ("BS03 BS04 BS05","BS03 BS04 BS05")}
    records = []
    for j in jobs:
        x = replies[j["case_id"]][run01.ARMS.index(j["arm"])]
        if x is None:
            continue
        records.append({**{k:j[k] for k in ("case_id","arm","sequence","prompt_sha256")},
                        "reply":"Diagnostic text: BS05: OK\nFINAL: "+x,
                        "request_status":"SIMULATED","failure_retry_events":[]})
    r = run01.evaluate(records, jobs, cases)
    require(r["paired"]==dict(both_correct=2,only_A_correct=1,only_B_correct=1,neither_correct=1)
            and r["by_arm"]["B"]["abstain"]==1 and r["by_arm"]["B"]["missing_response"]==1
            and r["by_arm"]["A"]["invalid_output"]==1, "Paired dry-run failed")
    return {"planned_pairs":r["planned_pairs"],"planned_calls":r["planned_calls"],
            "paired_simulated":r["paired"],"abstain_B":1,"missing_B":1,"invalid_A":1}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    modes=parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--validate",action="store_true")
    modes.add_argument("--draft-plan",action="store_true")
    modes.add_argument("--dry-run",action="store_true")
    modes.add_argument("--score",type=Path,help="Offline score saved response records; never sends requests")
    parser.add_argument("--out",type=Path)
    args=parser.parse_args()
    config,cases,jobs,details=load()
    if args.validate:
        result={"status":"PASS","rule_blob":run01.FROZEN_RULE_BLOB,"determinate_memberships":25,"cases":details}
    elif args.draft_plan:
        result={"execution_status":"HOLD","study":config["run_id"],"jobs":jobs}
    elif args.dry_run:
        result={"synthetic":True,"model_calls":0,**dry_run(jobs,cases)}
    else:
        result=run01.evaluate(run01.load_json(args.score),jobs,cases)
    payload=json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True)+"\n"
    if args.out:
        args.out.write_text(payload,encoding="utf-8")
    else:
        print(payload,end="")


if __name__=="__main__":
    main()
