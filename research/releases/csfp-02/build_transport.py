"""Build the CSFP-02 transport-only ZIP from the verified preparation checkout."""
import argparse
import io
import json
from pathlib import Path
import subprocess
import sys
import zipfile

PIN = "0918b54116e788330d053e6a72d1f5b3e4edcf15"
INFO = """# CSFP-02 transport for Debian

**HOLD. This ZIP conveys no authorization.** No run, API preflight, or credential
setup is needed to verify it. This archive contains only transport code, frozen
model-facing jobs, execution configuration, hashes, and these instructions.
There are no reference answers, strata, custody artifacts or API credentials.

Requires Python 3.10+ and Linux. After extracting into a new directory:

    python3 -B run_csfp02.py --offline-check

This verifies the files, model settings, and all 200 prompt hashes in their
frozen 50 AB / 50 BA order. Compare the printed transport-manifest SHA-256 with
the one supplied independently by the coordinator. The source commit in the
manifest is where the frozen prompts came from, not a live authorization.

Do not run live before the owner explicitly accepts the exact final approval
bundle and, separately, authorizes experimental execution. Obtain and verify,
out of band, the approved Git SHA, approval-record SHA-256, final-bundle SHA-256,
and the exact owner approval record and sanitized independent-release receipt.
These are not included. Do not construct your own GO record. Confirm project
access with appropriate Responses permission and funding. Set OPENAI_API_KEY
locally using your secret manager or silent shell prompt, never in the archive,
chat or command history.

Only after the above conditions are met:

    python3 -B run_csfp02.py --preflight \\
      --approval owner-approval.json --release-receipt reference-release-receipt.json \\
      --expect-commit APPROVED_GIT_SHA --expect-approval-sha256 OWNER_APPROVAL_SHA256 \\
      --expect-final-bundle-sha256 FINAL_BUNDLE_SHA256

Then use the same arguments with --execute instead of --preflight, once only
and only if still explicitly authorized. The GET preflight does not generate
text; support for the exact snapshot and request configuration is still an
execution gate. No alternate model, no retries or restarts, and no replacement
cases. The client stops on proven authorization, quota, configuration, or model
failure and records the remaining jobs as not sent. Other attempt failures
remain failures and are not retried. The archive has no analysis code and
cannot access references.

The default output location is ~/.local/state/csfp02. Preserve it even on
interruption. A started request may have been transmitted even without a
response. A populated run directory prevents accidental re-execution at that
location. The returned raw JSON, attempt ledger, usage and replies.json
are private run data; transfer them to the scorer via the agreed channel.
"""

def git(repo, *args):
    return subprocess.check_output(["git","-C",str(repo),*args],stderr=subprocess.DEVNULL)

def build(repo, runner):
    assert git(repo,"rev-parse","HEAD").decode().strip() == PIN, "Unrecognized preparation checkout"
    assert not git(repo,"status","--porcelain","--untracked-files=no"), "Preparation checkout changed"
    sys.dont_write_bytecode=True
    sys.path.insert(0,str(repo))
    from research.csfp02 import prepare as p
    packet,_=p.verify()
    source=git(repo,"show",f"{PIN}:research/csfp02/client.py")
    old=b"if __name__ == '__main__':\n    sys.exit(main())\n"
    assert source.endswith(old), "Unexpected transport core source"
    # Preserve the approved release client internals; block use of the older
    # standalone CLI, which does not enforce the extra final transport binding.
    safe=b"if __name__ == '__main__':\n    raise SystemExit('HOLD: use run_csfp02.py with exact final owner authorization')\n"
    entries={"run_csfp02.py":runner,"transport_core.py":source[:-len(old)]+safe,
             "jobs.json":p.encoded(packet),
             "execution_config.json":git(repo,"show",f"{PIN}:research/csfp02/execution_config.json"),
             "README.md":INFO.encode()}
    manifest={"format":"CSFP-02-transport-v1","study_id":"CSFP-02","status":"HOLD","transport_source_commit":PIN,
              "files_sha256":{k:p.sha(v) for k,v in sorted(entries.items())}}
    raw=p.encoded(manifest)
    entries["transport-manifest.json"]=raw
    output=io.BytesIO()
    with zipfile.ZipFile(output,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for name,value in sorted(entries.items()):
            info=zipfile.ZipInfo(name,date_time=(2026,12,11,0,0,0))
            info.create_system=3
            info.external_attr=(0o100644 if name!="run_csfp02.py" else 0o100755)<<16
            z.writestr(info,value,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    with zipfile.ZipFile(output,"r") as z:
        assert set(z.namelist()) == set(entries) and z.testzip() is None
        assert all(z.read(k)==v for k,v in entries.items())
    data=output.getvalue()
    return data,raw,{"zip_sha256":p.sha(data),"zip_bytes":len(data),"transport_manifest_sha256":p.sha(raw),
                     "jobs_sha256":p.sha(entries["jobs.json"]),"source_commit":PIN,"planned_jobs":200,"live_calls":0}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo",type=Path,required=True)
    parser.add_argument("--runner",type=Path,required=True)
    parser.add_argument("--zip",type=Path)
    parser.add_argument("--manifest",type=Path)
    args=parser.parse_args()
    data,manifest,details=build(args.repo.resolve(),args.runner.read_bytes())
    for path,raw in ((args.zip,data),(args.manifest,manifest)):
        if path:
            with path.open("xb") as f:
                f.write(raw)
    print(json.dumps(details,sort_keys=True))

if __name__=="__main__":
    main()
