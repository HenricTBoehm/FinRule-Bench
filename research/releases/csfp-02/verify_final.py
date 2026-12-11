"""Public and optional local-artifact checks. No network, approval or model execution."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
import sys
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0,str(ROOT))
from research.csfp02 import prepare as p, client

def verify(debian=None, reference=None, receipt=None):
    f=p.read(HERE/'final-approval-bundle.json')
    p.require(f['study_id']=='CSFP-02' and f['reference_status']=='RELEASED_CUSTODIAN_ONLY'
              and f['experimental_execution']=='HOLD' and f['execution_authorized'] is False,
              'Unexpected checkpoint status')
    packet,baseline=p.verify()
    jobs=client.validate_jobs(packet)
    p.require(len(jobs)==200 and Counter(x['order'] for x in p.read(p.HERE/'execution_order.json')['pairs'])=={'AB':50,'BA':50},
              'Job inventory or order drift')
    p.require(f['execution_config']==p.read(p.HERE/'execution_config.json')
              and f['job_packet_sha256']==p.sha(p.encoded(packet))==baseline['jobs_sha256']
              and f['score_plan_sha256']==p.sha(p.encoded(dict(jobs=baseline['draft_prompts']))),
              'Configuration, prompt packet or score plan drift')
    names={q.name for q in HERE.iterdir() if q.is_file() and q.name!='final-approval-bundle.json'}
    p.require(set(f['release_files_sha256'])==names and
              all(p.sha((HERE/k).read_bytes())==h for k,h in f['release_files_sha256'].items()),
              'Release-directory integrity drift')
    a=p.read(HERE/'analysis-lock.json')
    p.require(a['reference_manifest_sha256']==f['reference_manifest_sha256'] and
              a['score_plan_sha256']==f['score_plan_sha256'] and a['job_packet_sha256']==f['job_packet_sha256'] and
              a['diagnostic_sampling']['selection_status']=='NOT_GENERATED_NO_TERMINAL_OUTCOMES' and
              'base_ids' not in a['diagnostic_sampling'] and
              all(p.sha((ROOT/k).read_bytes())==h for k,h in a['code_sha256'].items()),'Analysis lock drift')
    if debian:
        p.require(p.sha(debian.read_bytes())==f['debian_transport_zip_sha256'],'Debian ZIP mismatch')
        with zipfile.ZipFile(debian) as z:
            p.require(z.testzip() is None and set(z.namelist())=={'README.md','jobs.json','transport_core.py',
                      'run_csfp02.py','execution_config.json','transport-manifest.json'}, 'Unexpected Debian ZIP members')
            p.require(z.read('transport-manifest.json')==(HERE/'transport-manifest.json').read_bytes()
                      and z.read('jobs.json')==p.encoded(packet),'Frozen Debian transport changed')
    if reference:
        p.require(p.sha(reference.read_bytes())==f['reference_manifest_sha256'],'Restricted reference digest mismatch')
    if receipt:
        p.require(p.sha(receipt.read_bytes())==f['reference_release_receipt_sha256'],'Release receipt digest mismatch')
    return f

if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('--debian',type=Path)
    cli.add_argument('--reference',type=Path,help='Restricted custodian machine only')
    cli.add_argument('--release-receipt',type=Path)
    args=cli.parse_args()
    verify(args.debian,args.reference,args.release_receipt)
    print(f'PASS: 200 prompt and plan bindings; 50 AB / 50 BA. Reference: restricted release. Execution HOLD.')
    print('Final approval bundle SHA-256:',p.sha((HERE/'final-approval-bundle.json').read_bytes()))
