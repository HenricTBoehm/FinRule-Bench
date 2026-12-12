"""CSFP-02 offline planner and integrity tools; no network or credentials."""
from collections import Counter
import argparse
import hashlib
import json
from pathlib import Path
import re

from research.run01 import prompt, FROZEN_RULE_BLOB, git_blob

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RULE = ROOT / "research/RULE_SEMANTICS_v0.1.2.md"
SEED = "CSFP-02/order/2026-12-11/v1"
SOURCE = "c3ce92711f32cf1baec7e7ff43a0b28b2b45b12e"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def encoded(obj):
    return (json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()


def write(path, obj):
    path.write_bytes(encoded(obj))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def operative_rules():
    rule = RULE.read_bytes()
    require(git_blob(rule) == FROZEN_RULE_BLOB, "Frozen rule blob drift")
    return rule[rule.index(b"## 1. "):rule.index(b"\n## 9. ")].decode().rstrip()


def ranked(ids, purpose):
    return sorted(ids, key=lambda x: (sha(f"{SEED}/{purpose}/{x}".encode()), x))


def build():
    paths = {p.stem: p for p in (HERE / "stimuli").glob("*.md")}
    require(len(paths) == 100 and all(re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", x) for x in paths),
            "Expected 100 distinct safe case IDs")
    ids = ranked(paths, "permutation")
    ab = set(ranked(paths, "arm")[:50])
    rules = operative_rules()
    jobs, pairs = [], []
    for case in ids:
        table = paths[case].read_bytes()
        order = "AB" if case in ab else "BA"
        pairs.append({"case_id":case,"order":order,"table_sha256":sha(table)})
        for arm in order:
            text = prompt(arm,rules,table.decode())
            require(case not in text, "Unexpected case ID disclosure")
            jobs.append({"case_id":case,"arm":arm,"sequence":len(jobs)+1,
                         "prompt":text,"prompt_sha256":sha(text.encode())})
    require(Counter(x["order"] for x in pairs)=={"AB":50,"BA":50}, "Unbalanced order")
    require(len({x["table_sha256"] for x in pairs})==100,"Byte-identical stimuli")
    return {"jobs":jobs}, {"seed":SEED,"algorithm":"SHA-256 rank, separate permutation and arm domains; lowest 50 arm ranks AB",
                           "pairs":pairs}, [{k:v for k,v in j.items() if k != "prompt"} for j in jobs]


def integrity_files():
    extra = {RULE, ROOT / "research/run01.py", ROOT / "research/scorer.py",
             ROOT / "research/output_contract.py", ROOT / "research/validate_reference.py"}
    return sorted(extra | {p for p in HERE.rglob("*") if p.is_file()
                           and p.suffix != ".pyc" and "__pycache__" not in p.parts
                           and p.name != "approval_bundle.json"})


def verify(custodian=None):
    packet, order, hashes = build()
    bundle = read(HERE / "approval_bundle.json")
    require(bundle["status"] in {
                "HOLD_PENDING_INDEPENDENT_REFERENCE_AND_OWNER_ACCEPTANCE",
                "RELEASED_PENDING_EXECUTION_OWNER_ACCEPTANCE"} and
            bundle["accepted_protocol_commit"]==SOURCE,"Unexpected preparation status")
    require(bundle["public_sha256"]=={p.relative_to(ROOT).as_posix():sha(p.read_bytes()) for p in integrity_files()},
            "Public integrity drift")
    require(read(HERE / "execution_order.json")==order and bundle["jobs_sha256"]==sha(encoded(packet)) and
            bundle["draft_prompts"]==hashes,"Order or prompt drift")
    if custodian:
        for name, digest in bundle["custodian_sha256"].items():
            require(Path(name).name==name and sha((custodian / name).read_bytes())==digest,
                    f"Custodian digest mismatch: {name}")
    return packet, bundle


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--custodian",type=Path,help="Also verify private custodian files")
    cli.add_argument("--draft-jobs",type=Path,help="Export model-only transport packet for offline review; never execute")
    opts=cli.parse_args()
    packet, bundle=verify(opts.custodian)
    if opts.draft_jobs:
        with opts.draft_jobs.open("xb") as f:
            f.write(encoded(packet))
    print(f"PASS: {len(bundle['public_sha256'])} public files, 200 prompts, 100 pairs (50 AB/50 BA)."
          f" Custodian files: {len(bundle['custodian_sha256']) if opts.custodian else 'not checked'}. Execution HOLD.")


if __name__=="__main__":
    main()
