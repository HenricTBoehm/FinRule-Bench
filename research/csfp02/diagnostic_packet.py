"""Create blinded single-response diagnostic packets; offline, only after closure."""
import argparse
import hashlib
import hmac
from pathlib import Path
import secrets
import zipfile

from research.csfp02 import prepare as p
from research.csfp02.analysis import LABELS, sample_second_assessment

def make(analysis_path, replies_path, lock_path, out, mapping, selection_path=None, mapping_in=None):
    doc, replies, lock = map(p.read,(analysis_path,replies_path,lock_path))
    rows = doc["observations"]
    expected = sample_second_assessment(rows)
    p.require(all(lock[k]==expected[k] for k in expected) and
              lock["analysis_file_sha256"]==p.sha(analysis_path.read_bytes()),"No matching closed outcome lock")
    by_id={x["response_id"]:x for x in rows}
    response = {}
    for r in replies:
        key=f"{r['case_id']}/{r['arm']}"
        p.require(key in by_id and key not in response,"Misbound response")
        p.require(all(r[k]==by_id[key][k] for k in ("sequence","prompt_sha256")),"Response provenance mismatch")
        response[key]=r
    if mapping_in:
        a=p.read(mapping_in)
        p.require(a["analysis_file_sha256"]==lock["analysis_file_sha256"] and
                  set(a["opaque_to_internal"].values())==set(by_id),"Private diagnostic mapping drift")
        opaque={v:k for k,v in a["opaque_to_internal"].items()}
    else:
        key=secrets.token_bytes(32)
        opaque={rid:hmac.new(key,rid.encode(),hashlib.sha256).hexdigest()[:24] for rid in by_id}
    selected=list(by_id) if selection_path is None else p.read(selection_path)["all_second_assessment_ids"]
    p.require(len(set(selected))==len(selected) and set(selected)<=set(by_id),"Invalid selection")
    with zipfile.ZipFile(out,"x",zipfile.ZIP_DEFLATED) as z:
        z.writestr("frozen_rules.md",p.operative_rules()+"\n")
        z.writestr("INSTRUCTIONS.md",
          "Assess only the supplied single response, statement, and parser output. Do not compare arms or infer hidden reasoning. "
          "Label only supported mechanisms; use UNKNOWN_OR_INDETERMINATE if necessary. "
          "Return response_id using the opaque ID, assessor_id, labels, evidence_by_label and disputed.\n\n"
          "Allowed labels: "+", ".join(sorted(LABELS))+".\n")
        z.writestr("blank_assessment.json",(p.HERE/"templates/diagnostic_assessment.json").read_bytes())
        for rid in sorted(selected,key=opaque.get):
            row=by_id[rid]
            table=(p.HERE/"stimuli"/(row["case_id"]+".md")).read_text(encoding="utf-8")
            packet={"response_id":opaque[rid],"statement":table,"raw_reply":response.get(rid,{}).get("reply"),
                    "parser_output":{"status":row["status"],"predicted_codes":row["predicted"]}}
            z.writestr(f"responses/{opaque[rid]}.json",p.encoded(packet))
    with mapping.open("xb") as f:
        f.write(p.encoded({"analysis_file_sha256":lock["analysis_file_sha256"],
                           "opaque_to_internal":{v:k for k,v in opaque.items()}}))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ["analysis","replies","lock","out","mapping_out"]: parser.add_argument(key,type=Path)
    parser.add_argument("--selection",type=Path);parser.add_argument("--mapping-in",type=Path)
    args=parser.parse_args()
    make(args.analysis,args.replies,args.lock,args.out,args.mapping_out,args.selection,args.mapping_in)

if __name__=="__main__":
    main()
