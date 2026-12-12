"""CSFP-02 offline analysis. No provider or network use."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
from fractions import Fraction
from hashlib import sha256
import json
from math import comb, sqrt
from statistics import median, NormalDist
from pathlib import Path

from research.scorer import score, summarize

METHOD = "Newcombe 1998 paired score, Method 10 (continuity correction to positive phi)"
DOI = "https://doi.org/10.1002/(SICI)1097-0258(19981130)17:22%3C2635::AID-SIM954%3E3.0.CO;2-C"
SEED = "CSFP-02-diagnostic-20261211-8081acbb"
ALGORITHM = "sha256-ranked-hamilton-stratified-SRSWOR-v1"
LABELS = frozenset({
    "EVIDENCE_GROUNDING_FAILURE", "INFERENCE_FAILURE", "RULE_APPLICATION_FAILURE",
    "OUTPUT_CONTRACT_VIOLATION", "INAPPROPRIATE_ABSTENTION", "UNKNOWN_OR_INDETERMINATE",
})
CODES = {f"BS0{i}" for i in range(1, 6)}
RESOURCES = ("input_tokens", "output_tokens", "reasoning_tokens", "cached_tokens", "latency_ms")
OUTCOMES = {"EXACT_MATCH", "CODE_SET_MISMATCH", "INVALID_OUTPUT", "ABSTAIN",
            "MISSING_RESPONSE", "INCOMPLETE_RESPONSE", "TRANSPORT_CONFIGURATION_FAILURE"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()


def digest(obj):
    return sha256(canonical(obj)).hexdigest()


def exact_mcnemar(b, c):
    """Two-sided conditional binomial p, A-only=b, B-only=c."""
    require(type(b) is int and type(c) is int and min(b, c) >= 0, "Bad discordant counts")
    d = b + c
    return float(min(Fraction(1), Fraction(2 * sum(comb(d, j) for j in range(min(b,c)+1)), 2**d)))


def wilson(success, n, z):
    p = success/n
    scale = 1 + z*z/n
    center = (p+z*z/(2*n))/scale
    hw = z*sqrt(p*(1-p)/n+z*z/(4*n*n))/scale
    return (0.0 if success == 0 else center-hw, 1.0 if success == n else center+hw)


def paired_newcombe10(e, b, c, h, confidence=0.95):
    """2x2: both=e, A-only=b, B-only=c, neither=h. Direction B minus A."""
    require(all(type(k) is int and k >= 0 for k in (e,b,c,h)), "Bad paired counts")
    require(0 < confidence < 1 and (n := e+b+c+h) > 0, "Bad interval inputs")
    p, q = (e+c)/n, (e+b)/n
    z = NormalDist().inv_cdf((1+confidence)/2)
    lp, up = wilson(e+c,n,z)
    lq, uq = wilson(e+b,n,z)
    denominator = sqrt((e+c)*(e+b)*(b+h)*(c+h))
    x = e*h-b*c
    phi = (max(0,x-n/2) if x > 0 else x)/denominator if denominator else 0
    def width(x,y):
        return sqrt(max(0, x*x+y*y-2*phi*x*y))
    return max(-1,p-q-width(p-lp,uq-q)), min(1,p-q+width(up-p,q-lq))


def prospective_power(n, delta, discordance, cutoff=0.05):
    """Exact enumeration under IID multinomial model; not observed power."""
    require(0 < discordance <= 1 and abs(delta) <= discordance and n > 0, "Bad power inputs")
    result = 0.0
    q = discordance
    conditional = (q+delta)/(2*q)
    for d in range(n+1):
        mass = comb(n,d)*q**d*(1-q)**(n-d)
        for c in range(d+1):
            if exact_mcnemar(d-c,c) <= cutoff:
                result += mass*comb(d,c)*conditional**c*(1-conditional)**(d-c)
    return result


def code_list(codes):
    require(isinstance(codes,list) and all(isinstance(k,str) and k in CODES for k in codes)
            and len(codes)==len(set(codes)), "Bad reference code set")
    return codes


def _cases(manifest):
    rows = manifest.get("cases") if isinstance(manifest,dict) else manifest
    require(isinstance(rows,list) and len(rows)==100, "Need all 100 prespecified cases")
    out = {}
    for case in rows:
        k = case["case_id"]
        require(isinstance(k,str) and k and k not in out, "Duplicate or missing case ID")
        for field in ("stratum","structural_family","matched_control_group"):
            require(isinstance(case.get(field),str) and case[field], f"Missing {field}")
        code_list(case["reference_codes"])
        out[k]=case
    return out


def _pair_summary(pairs, infer=False):
    e=b=c=h=0
    for a,z in pairs:
        if a["exact"] and z["exact"]: e+=1
        elif a["exact"]: b+=1
        elif z["exact"]: c+=1
        else: h+=1
    n=e+b+c+h
    value={"n_pairs":n,"both_exact":e,"A_only":b,"B_only":c,"neither_exact":h,
           "p_A":(e+b)/n if n else None,"p_B":(e+c)/n if n else None,
           "B_minus_A":(c-b)/n if n else None}
    if infer and n:
        value.update(exact_mcnemar_p=exact_mcnemar(b,c),confidence=0.95,ci_95=paired_newcombe10(e,b,c,h),
                     ci_method=METHOD,ci_source=DOI)
    return value


def observed_category(record, parsed):
    if record is None:
        return "MISSING_RESPONSE"
    status = str(record.get("request_status", "")).lower()
    if status == "incomplete" or record.get("incomplete_details"):
        return "INCOMPLETE_RESPONSE"
    if (status.startswith("http_") or status in ("failed","transport_error","timeouterror",
                                               "model_mismatch","configuration_error","cancelled")
        or record.get("failure_retry_events")):
        return "TRANSPORT_CONFIGURATION_FAILURE"
    if parsed["status"] in {"ABSTAIN","INVALID_OUTPUT","MISSING_RESPONSE"}:
        return parsed["status"]
    return "EXACT_MATCH" if parsed["exact"] else "CODE_SET_MISMATCH"


def arm_summary(rows):
    stable = summarize(rows)
    n=len(rows)
    resource={}
    for k in RESOURCES:
        values=[]
        reasons=Counter()
        for r in rows:
            value = (r["usage"] or {}).get(k)
            if value is not None:
                require(type(value) is int and value>=0, f"Bad usage counter {k}")
                values.append(value)
            else:
                reasons[(r["usage"] or {}).get(k+"_missing_reason") or "not recorded"]+=1
        resource[k]={"sum":sum(values) if values else None,
                     "mean":sum(values)/len(values) if values else None,
                     "median":median(values) if values else None,"observed":len(values),
                     "missing_reasons":dict(reasons)}
    fp=Counter();fn=Counter()
    for r in rows:
        if r["status"]=="ANSWERED":
            fp.update(set(r["predicted"])-set(r["expected"]))
            fn.update(set(r["expected"])-set(r["predicted"]))
    return {**stable,"abstention_rate":stable["abstain"]/n if n else None,
            "invalid_output_rate":stable["invalid"]/n if n else None,
            "missing_response_rate":sum(r["status"]=="MISSING_RESPONSE" for r in rows)/n if n else None,
            "micro_f1_scope":"answered only (unchanged scorer)",
            "code_false_positives":dict(sorted(fp.items())),"code_false_negatives":dict(sorted(fn.items())),
            "transport_status":dict(Counter(r["request_status"] for r in rows)),
            "outcome_categories":dict(Counter(r["outcome_category"] for r in rows)),
            "resources":resource}


def analyze(manifest, replies, plan):
    cases=_cases(manifest)
    jobs=plan.get("jobs") if isinstance(plan,dict) else plan
    require(isinstance(jobs,list) and len(jobs)==200,"Need frozen 200-job plan")
    bound={}
    for no,job in enumerate(jobs,1):
        key=job["case_id"],job["arm"]
        require(key[0] in cases and key[1] in {"A","B"} and key not in bound and job["sequence"]==no,
                "Invalid frozen job binding")
        h=job["prompt_sha256"]
        require(isinstance(h,str) and len(h)==64 and all(x in "0123456789abcdef" for x in h),
                "Malformed frozen prompt hash")
        bound[key]=job
    reply_map={}
    for reply in replies:
        key=reply["case_id"],reply["arm"]
        require(key in bound and key not in reply_map,"Unexpected or duplicate response")
        require(all(reply[k]==bound[key][k] for k in ("sequence","prompt_sha256")),
                "Response sequence or prompt binding mismatch")
        require(reply.get("reply") is None or isinstance(reply["reply"],str),"Bad raw reply type")
        reply_map[key]=reply
    strata=defaultdict(list);families=defaultdict(list);controls=defaultdict(list)
    pairs=[];observations=[]
    for cid,case in cases.items():
        pair=[]
        for arm in "AB":
            key=cid,arm
            rec=reply_map.get(key)
            text=rec.get("reply") if rec is not None else None
            if text is not None:
                parsed=score(text,case["reference_codes"])
            else:
                parsed={"status":"MISSING_RESPONSE","expected":sorted(case["reference_codes"]),
                        "predicted":None,"exact":False,"tp":None,"fp":None,"fn":None}
            category=observed_category(rec,parsed)
            row={**parsed,"arm":arm,"case_id":cid,"stratum":case["stratum"],
                 "response_id":f"{cid}/{arm}","outcome_category":category,
                 "request_status":(rec or {}).get("request_status","NO_RECORD"),
                 "failure_retry_events":(rec or {}).get("failure_retry_events") or [],
                 "usage":(rec or {}).get("usage") or {},
                 "actual_model":(rec or {}).get("actual_model"),
                 "sequence":bound[key]["sequence"],"prompt_sha256":bound[key]["prompt_sha256"]}
            pair.append(row);observations.append(row)
        pairs.append(pair)
        strata[case["stratum"]].append(pair)
        families[case["structural_family"]].append(pair)
        controls[case["matched_control_group"]].append(pair)
    def complete(pair):
        return all(r["status"]=="ANSWERED" and r["outcome_category"] in
                   {"EXACT_MATCH","CODE_SET_MISMATCH"} for r in pair)
    family_rows={key:{**_pair_summary(rows),"complete_pairs":sum(complete(x) for x in rows)}
                 for key,rows in sorted(families.items())}
    def arm_rates(items):
        return {arm:arm_summary([p[i] for p in items]) for i,arm in enumerate("AB")}
    f=list(family_rows.values())
    differences=[r["B_minus_A"] for r in f]
    return {"scope":"exploratory synthetic frame; not equivalence or PADC/DEA validation",
            "primary":_pair_summary(pairs,True),
            "complete_pair_sensitivity":_pair_summary([p for p in pairs if complete(p)],True),
            "complete_pair_definition":"both arms answered with a valid code set, no transport/incomplete outcome",
            "by_arm":arm_rates(pairs),
            "by_stratum":{key:{"pair":_pair_summary(rows),"arms":arm_rates(rows)} for key,rows in sorted(strata.items())},
            "family_sensitivity":{"family_count":len(f),
                "family_equal_weight_p_A":sum(r["p_A"] for r in f)/len(f),
                "family_equal_weight_p_B":sum(r["p_B"] for r in f)/len(f),
                "family_equal_weight_B_minus_A":sum(differences)/len(f),
                "family_difference_range":[min(differences),max(differences)],
                "family_difference_direction":dict(Counter("B_HIGHER" if d>0 else "A_HIGHER" if d<0 else "TIED" for d in differences)),
                "families":family_rows,
                "families_with_under_two_complete_pairs":[k for k,r in family_rows.items() if r["complete_pairs"]<2]},
            "by_matched_control_group":{key:_pair_summary(rows) for key,rows in sorted(controls.items())},
            "observations":observations}


def _key_rank(domain, obj):
    return sha256(canonical([SEED,domain,obj])).digest()


def sample_second_assessment(observations):
    """Lock the 40 IDs only after observable outcomes exist, before assessment."""
    require(len(observations)==200,"Need a closed 200-response planned frame")
    cells=defaultdict(list);seen=set()
    for row in observations:
        rid=row["response_id"]
        require(isinstance(rid,str) and rid and rid not in seen,"Duplicate response ID")
        seen.add(rid)
        require(row["outcome_category"] in OUTCOMES and isinstance(row["stratum"],str) and row["stratum"],
                "Bad outcome or stratum")
        cells[row["stratum"],row["outcome_category"]].append(rid)
    quota={k:len(v)//5 for k,v in cells.items()}
    remainder=40-sum(quota.values())
    ranks=sorted(cells,key=lambda k:(-(len(cells[k])%5),_key_rank("quota",k),k))
    for k in ranks[:remainder]:
        quota[k]+=1
    selected=[]
    details=[]
    for k in sorted(cells):
        ids=sorted(cells[k],key=lambda rid:(_key_rank("within-cell",[k,rid]),rid))[:quota[k]]
        selected.extend(ids)
        details.append(dict(stratum=k[0],outcome_category=k[1],size=len(cells[k]),allocation=quota[k]))
    require(len(selected)==len(set(selected))==40,"Diagnostic allocation not 40")
    frame=sorted((r["response_id"],r["stratum"],r["outcome_category"]) for r in observations)
    return {"seed":SEED,"algorithm":ALGORITHM,"frame_sha256":digest(frame),
            "cell_allocations":details,"base_ids":sorted(selected)}


def _assessment_index(records, valid_ids):
    result={}
    for r in records:
        rid=r["response_id"]
        require(rid in valid_ids and rid not in result,"Unexpected or duplicate diagnostic assessment ID")
        labels=r["labels"]
        require(isinstance(labels,list) and all(v in LABELS for v in labels)
                and len(labels)==len(set(labels)),"Bad mechanism label set")
        require(type(r.get("disputed",False)) is bool,"Bad disputed flag")
        result[rid]=r
    return result


def diagnostic_additions(observations, lock, first):
    original=sample_second_assessment(observations)
    require(all(lock[k]==original[k] for k in original),"Diagnostic base lock does not match frozen outcomes")
    known={r["response_id"] for r in observations}
    one=_assessment_index(first,known)
    require(set(one)==known,"Close first assessment for full frame before adding cases")
    base=set(lock["base_ids"])
    extra={k for k,r in one.items() if r.get("disputed") or "UNKNOWN_OR_INDETERMINATE" in r["labels"]}
    return {"base_lock_sha256":digest(lock),"added_ids":sorted(extra-base),
            "all_second_assessment_ids":sorted(base|extra)}


def agreement(ids, first, second):
    known=set(ids)
    require(len(known)==len(ids) and known,"Need unique selected IDs")
    a=_assessment_index([r for r in first if r["response_id"] in known],known)
    b=_assessment_index(second,known)
    require(set(a)==set(b)==known,"Both assessments required for all selected IDs")
    out={}
    for label in sorted(LABELS):
        both=sum(label in a[k]["labels"] and label in b[k]["labels"] for k in known)
        one=sum(label in a[k]["labels"] for k in known)
        two=sum(label in b[k]["labels"] for k in known)
        n=len(known);neither=n-one-two+both
        agree=Fraction(both+neither,n)
        expected=Fraction(one*two+(n-one)*(n-two),n*n)
        out[label]={"n":n,"both_present":both,"first_only":one-both,"second_only":two-both,
                    "both_absent":neither,"raw_agreement":float(agree),
                    "cohen_kappa":float((agree-expected)/(1-expected)) if expected!=1 else None}
    return out


def read(path):
    with open(path,encoding="utf-8") as file:
        return json.load(file)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    subs=parser.add_subparsers(dest="action",required=True)
    for name,args in [
        ("score",("manifest","replies","plan","output")),
        ("lock-sample",("closed_analysis","output")),
        ("add-second",("closed_analysis","lock","first","output")),
        ("agreement",("selection","first","second","output")),
    ]:
        cmd=subs.add_parser(name)
        for a in args:
            cmd.add_argument(a,type=Path)
        if name=="lock-sample":
            cmd.add_argument("--confirm-outcomes-closed",required=True,action="store_true",
                             help="Custodian attests that all planned responses have a terminal disposition")
    opt=parser.parse_args()
    if opt.action=="score":
        manifest=read(opt.manifest)
        require(isinstance(manifest,dict) and manifest.get("status")=="RELEASED" and
                manifest.get("independent_validator_assessments")==1000 and
                manifest.get("released_reference_memberships")==500 and
                manifest.get("unresolved_disagreements")==0,
                "HOLD: no independently released reference manifest")
        result=analyze(manifest,read(opt.replies),read(opt.plan))
    elif opt.action=="lock-sample":
        analysis=read(opt.closed_analysis)
        result=sample_second_assessment(analysis["observations"])
        result.update(analysis_file_sha256=sha256(opt.closed_analysis.read_bytes()).hexdigest(),
                      locked_at=datetime.now(timezone.utc).isoformat())
    elif opt.action=="add-second":
        analysis=read(opt.closed_analysis);lock=read(opt.lock)
        require(lock["analysis_file_sha256"]==sha256(opt.closed_analysis.read_bytes()).hexdigest(),"Closed outcomes file drift")
        result=diagnostic_additions(analysis["observations"],lock,read(opt.first))
    else:
        result=agreement(read(opt.selection)["all_second_assessment_ids"],read(opt.first),read(opt.second))
    with opt.output.open("x",encoding="utf-8") as file:
        json.dump(result,file,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)
        file.write("\n")


if __name__=="__main__":
    main()
