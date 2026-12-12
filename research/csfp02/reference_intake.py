"""CSFP-02 blind packet production and structural intake; never releases references."""
import argparse
from datetime import datetime
import json
from pathlib import Path
import zipfile

from research.csfp02 import prepare as p
from research.validate_reference import validate

HERE, ROOT = p.HERE, p.ROOT
TEMPLATE = ROOT / "research/reference_assessment_template.json"
CODES = {f"BS0{i}" for i in range(1,6)}


def packet(path):
    pack, bundle = p.verify()
    ids = {x["case_id"] for x in pack["jobs"]}
    rule = (p.operative_rules() + "\n").encode()
    rulesha = p.sha(p.RULE.read_bytes())
    with zipfile.ZipFile(path, "x", zipfile.ZIP_DEFLATED) as z:
        z.writestr("ASSESS_INDEPENDENTLY.md", f"""# CSFP-02 reference assessment packet
You received only opaque IDs, the rendered statements, operative frozen rules, and a blank form.
Work alone. Use no repository, search, generator, case metadata, other reviewer, or responses.
Submit one completed JSON record per case (same reviewer ID throughout your pass), with all
five rules independently adjudged and each supported by concrete row/schedule evidence.
Use the words and fields of the template and document C1–C5 evidence, any competing identity,
and uncertainty. Use UNDETERMINED rather than force a conclusion. Record any prior exposure.
The assigned position schedule may be separate or inline; substantive material is not redacted.
Declare pass, identity and exposure in the handoff receipt separately. Do not send one pass
to the other reviewer. The coordinator locks both raw returns before comparison.
Rule version RSF-01-r3; full canonical rule SHA-256: {rulesha}.
Distributed operative sections SHA-256: {p.sha(rule)}. Compute each table SHA-256 from the exact file.
""")
        z.writestr("frozen_rules_sections_1_to_8.md",rule)
        z.writestr("blank_reference_assessment.json",TEMPLATE.read_bytes())
        for ident in sorted(ids):
            z.writestr(f"statements/{ident}.md", (HERE/"stimuli"/(ident+".md")).read_bytes())


def read_pass(folder, expected, tag, rulesha):
    raw = (folder/"reviewer_receipt.json").read_bytes()
    receipt = json.loads(raw)
    p.require(receipt["pass"]==tag and bool(receipt["reviewer_id"]) and
              receipt["generator_involved"] is False and receipt["other_pass_access"] is False and
              receipt["prior_disallowed_access"] is False and receipt["source_materials_only"] is True,
              f"{tag}: missing isolation attestation")
    stamp = datetime.fromisoformat(receipt["locked_at"].replace("Z","+00:00"))
    p.require(stamp.tzinfo is not None, f"{tag}: no timezone on lock timestamp")
    got = {}
    files = sorted(folder.glob("*.json"))
    for path in files:
        if path.name=="reviewer_receipt.json":
            continue
        data = path.read_bytes()
        doc = json.loads(data)
        errors = validate(doc)
        p.require(not errors,f"{tag}/{path.name}: {errors}")
        cid=doc["case_id"]
        p.require(cid in expected and cid not in got, f"{tag}: duplicate or unknown case")
        p.require(doc["reviewer_id"]==receipt["reviewer_id"] and doc["rule_version"]=="RSF-01-r3" and
                  doc["table_sha256"]==expected[cid] and doc["rule_sha256"]==rulesha,
                  f"{tag}/{cid}: identity or source drift")
        p.require(datetime.fromisoformat(doc["completed_at"].replace("Z","+00:00"))<=stamp,
                  f"{tag}/{cid}: record postdates its lock")
        got[cid]=(doc,p.sha(data))
    p.require(set(got)==set(expected) and receipt["assessment_sha256"]=={k:v[1] for k,v in got.items()},
              f"{tag}: incomplete return or hash discrepancy")
    return receipt, got


def compare(first, second, output):
    _, bundle=p.verify()
    expected={x["case_id"]:x["table_sha256"] for x in p.read(HERE/"execution_order.json")["pairs"]}
    rulesha=p.sha(p.RULE.read_bytes())
    one,a=read_pass(first,expected,"PASS_1",rulesha)
    two,b=read_pass(second,expected,"PASS_2",rulesha)
    p.require(one["reviewer_id"]!=two["reviewer_id"], "The two passes name the same reviewer")
    diffs=[]
    unresolved=[]
    for cid in sorted(expected):
        ax={x["rule"]:(x["applicability"],x["finding"]) for x in a[cid][0]["assessments"]}
        bx={x["rule"]:(x["applicability"],x["finding"]) for x in b[cid][0]["assessments"]}
        p.require(set(ax)==set(bx)==CODES,"Rule membership count drift")
        for rule in sorted(CODES):
            item={"case_id":cid,"rule":rule,"pass_1":ax[rule],"pass_2":bx[rule],
                  "digest_1":a[cid][1],"digest_2":b[cid][1]}
            if ax[rule]!=bx[rule]: diffs.append(item)
            if "UNDETERMINED" in ax[rule] or "UNDETERMINED" in bx[rule]: unresolved.append(item)
    with output.open("xb") as f:
        f.write(p.encoded({"status":"HOLD_CUSTODIAN_ADJUDICATION_AND_RELEASE_REQUIRED",
            "structurally_checked_records":200,"structurally_checked_memberships":1000,
            "disagreements":diffs,"underdetermined":unresolved,
            "limitations":"Receipts are attestations; this tool does not prove separation, expertise, evidence adequacy, or agreement with the design allocation."}))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="mode",required=True)
    pack=sub.add_parser("packet"); pack.add_argument("out",type=Path)
    intake=sub.add_parser("compare")
    for key in ["pass_1","pass_2","out"]: intake.add_argument(key,type=Path)
    args=parser.parse_args()
    if args.mode=="packet":
        packet(args.out)
    else:
        compare(args.pass_1,args.pass_2,args.out)


if __name__=="__main__":
    main()
