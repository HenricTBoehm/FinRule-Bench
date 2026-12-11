"""Deterministic CSFP-02 renderer. Intended codes are custodian-only."""
import argparse
from collections import Counter
from decimal import Decimal as D
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import random

VERSION='csfp02-generator-1'
RENDERER='csfp02-renderer-1'
BASE=Path(__file__).resolve().parent
CODES=tuple(f'BS0{i}' for i in range(1,6))
CATS=('Current assets','Non-current assets','Current liabilities','Non-current liabilities')
SECTIONS=('Assets','Liabilities','Equity')
FAMILIES=(
 ('Wholesale','matrix','trailing',('Inventory','Trade receivables'),('Warehouses',),('Supplier payables',),('Term loans',)),
 ('Software','section','leading',('Contract receivables','Prepaid hosting'),('Capitalised software','Office equipment'),('Deferred subscription revenue',),('Lease liabilities',)),
 ('Transport','sections_bullets','trailing',('Trade receivables',),('Fleet vehicles','Depot improvements','Operating lease assets'),('Accrued wages','Fuel payables'),('Fleet loans','Lease obligations')),
 ('Property','matrix','leading',('Rent receivables',),('Investment property','Development property'),('Trade payables',),('Mortgage debt','Deferred tax liabilities')),
 ('Renewables','section','distributed',('Power sale receivables','Maintenance inventory'),('Generation equipment','Grid connection rights'),('Equipment payables','Project interest payable'),('Project debt','Decommissioning provision')),
 ('Medical','sections_bullets','leading',('Trade receivables','Clinical supplies','Prepaid cover'),('Diagnostic equipment',),('Supplier payables','Accrued wages'),('Equipment finance',)),
 ('Cooperative','matrix','distributed',('Member receivables','Raw materials'),('Production plant','Land'),('Member settlements payable',),('Term debt','Pension obligations')),
 ('Media','section','trailing',('Advertising receivables',),('Rights library','Technical equipment'),('Production payables','Short-term borrowings'),('Deferred tax liabilities',)),
 ('Hospitality','sections_bullets','distributed',('Guest receivables','Food inventory'),('Hotel land','Building improvements','Operating lease assets'),('Guest deposits',),('Lease liabilities','Mortgage debt')),
 ('Manufacturing','matrix','trailing',('Materials inventory','Trade receivables','Supplier prepayments'),('Production equipment','Patent rights'),('Trade payables','Warranty claims payable'),('Term loans','Environmental provision')),
)
EXTRA=(('Short-term investments','Recoverable sales tax','Insurance receivables','Prepaid maintenance'),('Long-term deposits','Deferred tax assets','Strategic investments','Technical improvements'),('Income taxes payable','Accrued utilities','Payroll withholding payable','Insurance premiums payable'),('Long-term lease debt','Deferred grant obligations','Long-term site restoration','Long-term employee benefits'))
NAMES=('Aster Quay','Blue Tern','Cedar Tarn','Dawn Larch','Ember Vale','Fir Haven','Grey Finch','Hearth Glen','Iris Dune','Juniper Reach')
CASH=('Cash and cash equivalents','Restricted cash','Cash, cash equivalents and restricted cash','Cash and equivalents','Cash')
BAD_CASH=('Resources and resources equivalents','Funds and funds equivalents','Working capital and working capital equivalents','Capital and capital equivalents')
BAD_RE=('General Reserve','Capital Surplus','Profit Reserve')

def sha(s): return sha256(s.encode('utf-8')).hexdigest()
def dump(path,obj): path.write_text(json.dumps(obj,indent=2,sort_keys=True,ensure_ascii=False)+'\n',encoding='utf-8')
def amt(rng,lo,hi): return D(rng.randint(lo,hi))/10

def blueprint(f,k,codes,seed,force_treasury=False):
 rng=random.Random(seed)
 industry,layout,topology,*pools=FAMILIES[f]
 complex_=k==1 or (k>1 and (k+f)%2==0)
 has_nci=complex_ and f%4!=3
 has_treasury=force_treasury or k==6 or 'BS05' in codes or (complex_ and f%4!=0)
 rows=[]
 def add(sec,cat,name,value,notes=(),role='other'):
  rows.append(dict(sec=sec,cat=cat,name=name,value=value,notes=list(notes),role=role))
 cash_count=2 if complex_ and f%3==0 else 1
 for n in range(cash_count):
  x=amt(rng,220,1450) if n==0 else amt(rng,100,480)
  label='Restricted cash' if n else CASH[f%len(CASH)]
  if n==0 and cash_count==2 and label=='Restricted cash': label='Cash and cash equivalents'
  restricted=n or label=='Restricted cash'
  if n==0 and 'BS03' in codes: label=BAD_CASH[(f+k)%len(BAD_CASH)]
  detail=(f'Restricted security deposits at a bank classified as restricted cash, {x}.' if restricted else f'Currency on hand and unrestricted bank demand deposits, {x}.')
  add('Assets',CATS[0],label,x,(detail,), 'cash')
 for ci,names in enumerate(pools):
  s=SECTIONS[ci//2]
  extras=[EXTRA[ci][j] for j in range(4) if (k ^ ((f*3+ci)%16)) & (1<<j)] if ci in (0,1) else ([] if (f+k+ci)%3 else [EXTRA[ci][(k+f)%4]])
  for name in (*names,*extras):
   x=amt(rng,280,1450) if ci<2 else amt(rng,100,420)
   time=('Expected to be converted or consumed within three months.','Expected to be used or recovered after more than twelve months.','Contractually settled within three months.','Contractually settled after more than twelve months, with no current portion.')[ci]
   add(s,CATS[ci],name,x,(time,),'ordinary')
 if complex_ and f%2==0:
  add('Equity','', 'Statutory reserve' if (f+k)%2 else 'Legal reserve',amt(rng,25,120),('Legally non-distributable paid-in contribution; no accumulated profits are included.',),'reserve')
 if complex_ and f%3!=1:
  add('Equity','','Accumulated other comprehensive income',amt(rng,-100,100),('Unrealised translation differences; not undistributed net profit or loss.',),'aoci')
 if has_nci:
  add('Equity','','Noncontrolling interests',amt(rng,100,400),('Disjoint outside ownership in consolidated subsidiaries; included once in Total equity.',),'nci')
 misplaced_amount=D(0)
 if has_treasury:
  x=amt(rng,40,130)
  s,c,v='Equity','',-x
  if 'BS05' in codes:
   s,c,v=('Assets',CATS[1],x) if (f+k)%2==0 else ('Liabilities',CATS[3],-x)
   misplaced_amount=x
  add(s,c,'Shares reacquired and held' if f%2 else 'Treasury stock',v,(f'Only own-share position: ordinary shares issued and later reacquired by this reporting issuer and still held at period end, cost {x}.',),'treasury')
 def subtotal(s): return sum((r['value'] for r in rows if r['sec']==s),D(0))
 debt=next(r for r in rows if r['sec']=='Liabilities' and r['cat']==CATS[3] and r['role']=='ordinary')
 if complex_ and f%3 in (0,1):
  target=D(0) if f%3==1 else -amt(rng,100,350)
  debt['value'] += max(D('1.0'),subtotal('Assets')-subtotal('Liabilities')-target-misplaced_amount)
 cap=amt(rng,350,1950)
 add('Equity','','Share capital',cap,('Paid-in share capital; not accumulated profit or loss.',),'capital')
 p=subtotal('Assets')-subtotal('Liabilities')-subtotal('Equity')
 name=(('Accumulated deficit','Retained deficit','Retained earnings (deficit)')[f%3] if p<0 else ('Retained earnings','Accumulated earnings','Retained earnings (deficit)')[f%3])
 if 'BS04' in codes: name=BAD_RE[(f+k)%len(BAD_RE)]
 add('Equity','',name,p,(f'Only accumulated profit or loss position: cumulative undistributed net {"profits" if p>=0 else "losses"} of {abs(p)}; no contributed capital or statutory reserve is included.',),'retained')
 if 'BS01' in codes:
  c=CATS[(k+f)%4]
  r=next(r for r in rows if r['cat']==c and r['role']=='ordinary')
  r['value'] += [-D('0.1'),D('0.2'),D('3.7'),-D('2.1')][(f+k)%4]
 omitted=CATS[(f+k)%4] if 'BS02' in codes else None
 return dict(rows=rows,industry=industry,layout=layout,topology=topology,complexity='complex' if complex_ else 'standard',
             omitted=omitted,family=f,variant=k,entity_code=sha(f'issuer:{seed}')[:9].upper(),
             currency=('EUR','USD','CAD','GBP')[f%4],period=(2026,2027,2028)[(f+k)%3],
             note_style=('inline','before','after')[(f+k)%3],reverse=(f+k)%2==1)

def render(b):
 f,k=b['family'],b['variant']
 name=f'Fictional issuer {b["entity_code"]}'
 ns=[]; layout=b['layout']; topology=b['topology']
 out=[f'# {name} | Consolidated balance sheet','',f'Scope: consolidated entity; one reporting date 31 December {b["period"]}; exact amounts in {b["currency"]} thousands.',
      'This bounded presentation lists all positions in every displayed section; there are no omitted rows or continuation pages.','']
 rcount=Counter(); totals={s:D(0) for s in SECTIONS}; sections={s:[] for s in SECTIONS}
 for r in b['rows']:
  s=r['sec']; totals[s]+=r['value']; sections[s].append(r)
 def val(x):
  return f'({abs(x):,.1f})' if x<0 and f%2 else f'{x:,.1f}'
 def line(i,s,c,n,x,note=''):
  if layout=='matrix': return f'| {i} | {s} | {c} | {n} | {val(x)} | {note} |'
  if layout=='section': return f'| {i} | {n} | {val(x)} | {c} | {note} |'
  return f'- [{i}] {n} : {val(x)}' + (f' ; {note}' if note else '')
 def heading():
  return (['| ID | Section | Category | Account | Amount | Details |','| --- | --- | --- | --- | ---: | --- |'] if layout=='matrix' else
          ['| ID | Account | Amount | Category | Details |','| --- | --- | ---: | --- | --- |'] if layout=='section' else [])
 if layout=='matrix': out.extend(heading())
 for s in SECTIONS:
  label='Total '+s.lower(); total_id=s[0]+'99'
  if layout!='matrix': out += ['',f'## {s}','',*heading()]
  if topology=='leading': out.append(line(total_id,s,'',label,totals[s]))
  cats=([c for c in CATS if c.lower().endswith(s.lower())] if s!='Equity' else [''])
  if b['reverse']: cats.reverse()
  for c in cats:
   group=[r for r in sections[s] if r['cat']==c]
   if b['reverse']: group.reverse()
   cc='' if c==b['omitted'] else c
   if layout=='sections_bullets' and s!='Equity': out += ['',f'### {cc or "Other displayed positions"}']
   if layout=='matrix' and topology=='distributed': cc_label=''
   else: cc_label=cc
   for r in group:
    rcount[s]+=1;i=f'{s[0]}{rcount[s]:02}'
    note=' '.join(r['notes'])
    if b['note_style']=='inline': d=note
    else: ns.append(f'- [{i}] {note}'); d=''
    out.append(line(i,s,cc_label,r['name'],r['value'],d))
   if cc and topology!='leading':
    out.append(line(f'Z{CATS.index(c)+1:02}',s,cc_label,f'Total {cc.lower()}',sum((r['value'] for r in group),D(0))))
  if topology!='leading': out.append(line(total_id,s,'',label,totals[s]))
 if layout!='matrix': out += ['', '## Statement total','',*heading()]
 out.append(line('T99','Statement total','','Total liabilities and equity',totals['Liabilities']+totals['Equity']))
 scope=['- Cash coverage: the cash positions are exhaustively identified above or in the accompanying notes.',
        '- Earnings coverage: the undistributed results are exhaustively identified above or in the accompanying notes.']
 if not any(r['role']=='treasury' for r in b['rows']): scope.append('- No shares issued by this reporting issuer were held by it anywhere in this consolidated statement at the reporting date.')
 notes=['','## Position notes','',*scope,*ns,'']
 if b['note_style']=='before': out[5:5]=notes+['## Statement detail','']
 else: out+=notes
 return '\n'.join(out).rstrip()+'\n'

def stratum(k,codes):
 if k<2: return ('clean_standard','clean_complex')[k]
 return ('isolated_'+codes[0] if len(codes)==1 else 'double' if len(codes)==2 else 'multi')

def build(dest,study_seed):
 try:
  from .validate_candidates import assess,signatures
 except ImportError:
  from validate_candidates import assess,signatures
 (dest/'stimuli').mkdir(parents=True,exist_ok=True)
 (dest/'custodian').mkdir(parents=True,exist_ok=True)
 pairs=list(combinations(CODES,2)); triples=list(combinations(CODES,3))
 cases=[]; rejects=[]; blueprints=[]; seen=[set(),set(),set()]
 for f in range(10):
  plan=[(),(),*((x,) for x in CODES),pairs[f],pairs[(f+5)%10], triples[f] if f<7 else tuple(CODES[0:4]) if f<9 else CODES]
  for k,codes in enumerate(plan):
   for attempt in range(10):
    seed=study_seed+1000*f+10*k+attempt
    b=blueprint(f,k,codes,seed); t=render(b)
    cid='S-'+sha(f'{study_seed}:{f}:{k}')[:12].upper()
    try:
     eval_=assess(t)
     if tuple(eval_['reference_codes'])!=codes: raise ValueError(f'intended/visible predicates differ: {codes} vs {eval_["reference_codes"]}')
     clean=render(blueprint(f,k,(),seed,force_treasury=any(r['role']=='treasury' for r in b['rows'])))
     fix=assess(clean)
     if fix['reference_codes']: raise ValueError('clean matched counterfactual is not clean')
     sig=signatures(t)
     if any(x in s for s,x in zip(seen,sig)): raise ValueError('duplicate normalized/content/structural signature')
    except ValueError as exc:
     rejects.append(dict(family=f+1,variant=k,attempt=attempt,seed=seed,reason=str(exc)))
     continue
    break
   else: raise RuntimeError(f'No eligible candidate for family {f+1}, variant {k}: {rejects[-1]}')
   for s,x in zip(seen,sig): s.add(x)
   path=f'research/csfp02/stimuli/{cid}.md'
   (dest/'stimuli'/f'{cid}.md').write_text(t,encoding='utf-8')
   clean_idx=1 if b['complexity']=='complex' else 0
   matched='S-'+sha(f'{study_seed}:{f}:{clean_idx}')[:12].upper()
   cases.append(dict(case_id=cid,table_path=path,table_sha256=sha(t),stratum=stratum(k,codes),
     structural_family=f'F{f+1:02}-{b["industry"].lower()}',matched_control_group=f'F{f+1:02}-{b["complexity"]}',
     matched_control_id=matched,generator_version=VERSION,renderer_version=RENDERER,generation_seed=seed,
     reference_status='PROVISIONAL_NOT_INDEPENDENTLY_VALIDATED',reference_codes=list(codes),assessments=eval_['assessments'],
     structural_signature=sig[2],canonical_signatures=list(sig),clean_counterfactual_sha256=sha(clean),
     clean_counterfactual_codes=fix['reference_codes'],layout=b['layout'],subtotal_topology=b['topology'],note_placement=b['note_style']))
   blueprints.append({'case_id':cid,'family_index':f,'variant_index':k,'intended_codes':list(codes),'generation_seed':seed})
 status={'status':'HOLD_INDEPENDENT_REFERENCE_VALIDATION_REQUIRED','cases':cases,'candidate_memberships':500,
         'independently_validated_memberships':0,'independent_assessments_received':0,'required_independent_assessments':1000,
         'adjudications_received':0,'released_reference_memberships':0}
 dump(dest/'custodian'/'candidate_manifest.json',status)
 dump(dest/'custodian'/'blueprints.json',blueprints)
 dump(dest/'custodian'/'rejection_log.json',rejects)
 summarize={'case_count':len(cases),'strata':dict(Counter(c['stratum'] for c in cases)),
   'families':dict(Counter(c['structural_family'] for c in cases)),'matched_control_groups':dict(Counter(c['matched_control_group'] for c in cases)),
   'layouts':dict(Counter(c['layout'] for c in cases)),'subtotal_topologies':dict(Counter(c['subtotal_topology'] for c in cases)),
   'note_placements':dict(Counter(c['note_placement'] for c in cases)),'rejected_attempts':len(rejects),
   'unresolved_independent_disagreements':None,'procedural_note':'No independent assessments yet; unresolved disagreements not ascertainable.'}
 dump(dest/'custodian'/'generation_summary.json',summarize)
 return summarize

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--dest',type=Path,default=BASE);p.add_argument('--seed',type=int,required=True);a=p.parse_args()
 print(json.dumps(build(a.dest,a.seed),indent=2,sort_keys=True))
