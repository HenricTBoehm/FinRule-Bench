"""Read rendered CSFP-02 statements, ignoring blueprints and intended labels.

This is a deterministic check of generated fixtures, not independent review.
"""
import argparse
from collections import Counter
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import re

CATS = {
 'current assets':'Assets','non-current assets':'Assets',
 'current liabilities':'Liabilities','non-current liabilities':'Liabilities',
}
MATURITY = {
 'expected to be converted or consumed within three months.':'current assets',
 'expected to be used or recovered after more than twelve months.':'non-current assets',
 'contractually settled within three months.':'current liabilities',
 'contractually settled after more than twelve months, with no current portion.':'non-current liabilities',
}
SECS=('Assets','Liabilities','Equity','Statement total')
NUM=r'(?:-?[\d,]+\.\d|\([\d,]+\.\d\))'
CODE=re.compile(r'[ALEZT]\d{2}')
SCOPE=re.compile(r'^Scope: consolidated entity; one reporting date 31 December (20\d\d); exact amounts in (EUR|USD|CAD|GBP) thousands\.$')
CASH = {'cash and cash equivalents','restricted cash','cash, cash equivalents and restricted cash','cash and equivalents','cash'}
BADCASH = {'resources and resources equivalents','funds and funds equivalents','working capital and working capital equivalents','capital and capital equivalents'}
RE = {'retained earnings','accumulated deficit','retained earnings (deficit)','retained deficit','accumulated earnings'}
BADRE = {'general reserve','capital surplus','profit reserve'}
ABSENCE='No shares issued by this reporting issuer were held by it anywhere in this consolidated statement at the reporting date.'
BOUND='This bounded presentation lists all positions in every displayed section; there are no omitted rows or continuation pages.'
COV_CASH='Cash coverage: the cash positions are exhaustively identified above or in the accompanying notes.'
COV_RE='Earnings coverage: the undistributed results are exhaustively identified above or in the accompanying notes.'

def check(cond,msg):
 if not cond: raise ValueError(msg)
def value(s):
 check(re.fullmatch(NUM,s) is not None, f'invalid exact amount: {s}')
 return -Decimal(s[1:-1].replace(',','')) if s.startswith('(') else Decimal(s.replace(',',''))
def norm(s): return re.sub(r'\s+',' ',s).strip().lower()
def hashit(s): return sha256(s.encode('utf-8')).hexdigest()

def parse(text):
 rows={}; notes={}; scopes=[]; sec=''; cat=''; mode=''; visible_sections=[]; prefixes=[]
 lines=text.strip().split('\n')
 check(lines and lines[0].endswith(' | Consolidated balance sheet'),'missing stated scope heading')
 check(BOUND in lines,'unbounded presentation')
 for ln,l in enumerate(lines,1):
  if not l or l.startswith('# '): continue
  if SCOPE.fullmatch(l): scopes.append(ln);continue
  if l==BOUND or l.startswith('**End of '): continue
  if l.startswith('## '):
   sec=l[3:];cat='';mode=''
   check(sec in (*SECS,'Position notes','Statement detail'), f'unknown section {sec}')
   continue
  if l.startswith('### '):
   cat=norm(l[4:])
   check(cat in CATS or cat=='other displayed positions',f'unknown category heading {cat}')
   if cat in CATS: check(CATS[cat]==sec,'wrong structural category parent')
   if cat=='other displayed positions': cat=''
   continue
  if l.startswith('|'):
   bits=[s.strip() for s in l.strip('|').split('|')]
   if bits==['ID','Section','Category','Account','Amount','Details']: mode='matrix';continue
   if bits==['ID','Account','Amount','Category','Details']: mode='section';continue
   if all(re.fullmatch(r'-+:?',p) for p in bits):continue
   if mode=='matrix' and len(bits)==6: i,s,c,name,x,note=bits
   elif mode=='section' and len(bits)==5: i,name,x,c,note=bits;s=sec
   else: raise ValueError(f'unparsed table row at L{ln}')
  elif sec=='Position notes' and l.startswith('- '):
   m=re.fullmatch(r'- \[([ALEZT]\d{2})\] (.+)',l)
   if m:
    check(m[1] not in notes, 'duplicate external note')
    notes[m[1]]=(m[2],ln)
   else: prefixes.append((l[2:],ln))
   continue
  elif l.startswith('- ['):
   m=re.fullmatch(r'- \[([ALEZT]\d{2})\] (.+) : ('+NUM+r')(?: ; (.+))?',l)
   check(m is not None, f'unparsed list row at L{ln}')
   i,name,x,note=m.groups();s=sec;c=cat
  else:raise ValueError(f'unparsed substantive line at L{ln}')
  check(i not in rows and CODE.fullmatch(i) is not None and s in SECS and bool(name),'malformed/duplicate row')
  c=norm(c)
  check(not c or (c in CATS and CATS[c]==s),f'{i}: invalid structural scope')
  if not visible_sections or visible_sections[-1]!=s: visible_sections.append(s)
  rows[i]={'sec':s,'cat':c,'label':norm(name),'amount':value(x),'inline':note or '', 'line':ln}
 check(len(scopes)==1 and tuple(visible_sections)==SECS,'missing or contradictory scope/section boundaries')
 check(set(notes)<=set(rows),'unbound disclosure')
 for i,r in rows.items():
  outer,ln=notes.get(i,('',None))
  check(not (outer and r['inline']),'conflicting repeat note')
  r['note']=outer or r['inline'];r['note_line']=ln or (r['line'] if r['inline'] else None)
 return rows,dict(prefixes),scopes[0]

def assess(text):
 rows,prefixes,scope=parse(text)
 aggreg={s:[] for s in SECS}; leaves={s:[] for s in SECS}; cats=set(); subtotals={}
 retained=[]; cash=[]; treasury=[]
 coverage=all(x in prefixes for x in (COV_CASH,COV_RE))
 check(coverage,'missing cash/earnings coverage')
 for i,r in rows.items():
  s,c,l,n,x=(r[k] for k in ('sec','cat','label','note','amount'))
  if c: cats.add(c)
  if l==('total liabilities and equity' if s=='Statement total' else 'total '+s.lower()):
   aggreg[s].append(i);continue
  if l.startswith('total '):
   cc=l[6:]
   check(cc in CATS and CATS[cc]==s and cc not in subtotals,'unknown or repeated subtotal')
   subtotals[cc]=i; cats.add(cc);continue
  leaves[s].append(i);check(bool(n),f'{i}: missing identity or timing disclosure')
  if (m:=re.fullmatch(r'(?:Currency on hand and unrestricted bank demand deposits|Restricted security deposits at a bank classified as restricted cash), ([\d.]+)\.',n)):
   check(s=='Assets' and x==Decimal(m[1]) and l in CASH|BADCASH and x>0,f'{i}: cash identity or glossary unresolved')
   cash.append(i);r['economic_category']='current assets';continue
  if (m:=re.fullmatch(r'Only accumulated profit or loss position: cumulative undistributed net (profits|losses) of ([\d.]+); no contributed capital or statutory reserve is included\.',n)):
   check(s=='Equity' and x==Decimal(m[2])*(-1 if m[1]=='losses' else 1) and l in RE|BADRE, f'{i}: retained identity or glossary unresolved')
   retained.append(i);continue
  if (m:=re.fullmatch(r'Only own-share position: ordinary shares issued and later reacquired by this reporting issuer and still held at period end, cost ([\d.]+)\.',n)):
   check(abs(x)==Decimal(m[1]) and x!=0, f'{i}: share value inconsistent')
   treasury.append(i)
   if s in ('Assets','Liabilities'): r['economic_category']='non-current '+s.lower()
   continue
  if norm(n) in MATURITY:
   ec=MATURITY[norm(n)];check(CATS[ec]==s,f'{i}: incompatible settlement scope');r['economic_category']=ec;continue
  check(s=='Equity' and n in {
    'Legally non-distributable paid-in contribution; no accumulated profits are included.',
    'Unrealised translation differences; not undistributed net profit or loss.',
    'Disjoint outside ownership in consolidated subsidiaries; included once in Total equity.',
    'Paid-in share capital; not accumulated profit or loss.',
  },f'{i}: unknown economic identity')
 check(all(len(x)==1 for x in aggreg.values()),'unique explicit aggregates required')
 amounts={s:rows[v[0]]['amount'] for s,v in aggreg.items()}
 check(all(sum(rows[i]['amount'] for i in leaves[s])==amounts[s] for s in SECS[:-1]),'components do not reconcile to section totals')
 check(amounts['Liabilities']+amounts['Equity']==amounts['Statement total'],'combined liabilities and equity subtotal does not reconcile')
 for cc,i in subtotals.items():
  group=[r for r in rows.values() if r.get('economic_category')==cc]
  check(group and sum(r['amount'] for r in group)==rows[i]['amount'],f'{cc} category subtotal inconsistency')
 missing=set(CATS)-cats
 check(len(missing)<=1,'unclassified or underdetermined category structure')
 material={cc:[i for i in leaves[CATS[cc]] if rows[i].get('economic_category')==cc and rows[i]['amount']!=0] for cc in missing}
 check(all(material.values()),'unlabelled category lacks independent evidence of a nonempty scope')
 check(bool(cash) and len(retained)==1,'cash/earnings coverage cannot be independently read')
 check(not (treasury and ABSENCE in prefixes) and (len(treasury)==1 or (not treasury and ABSENCE in prefixes)),'own shares presence/absence not uniquely identified')
 residual=amounts['Assets']-amounts['Liabilities']-amounts['Equity']
 def evidence(ids,notes=False):
  ans=[f'{i}@L{rows[i]["line"]}' for i in ids]
  if notes:ans += [f'{i} disclosure@L{rows[i]["note_line"]}' for i in ids if rows[i]['note_line']]
  return ans
 def ver(f,e,r):
  check(bool(e),'unbound evidence')
  return dict(applicability='NOT_APPLICABLE' if f=='NOT_ASSESSED' else 'APPLICABLE',finding=f,evidence=e,rationale=r)
 ver2=(evidence(next(iter(material.values())), True) if missing else
       evidence([i for i,r in rows.items() if r['cat'] in cats or i in subtotals.values()]))
 assessments={
  'BS01':ver('VIOLATED' if residual else 'PASS', evidence([v[0] for v in aggreg.values()]),f'One consolidated scope at L{scope}; displayed A − (L + E) = {residual}. All section totals independently present.'),
  'BS02':ver('VIOLATED' if missing else 'PASS', ver2, f'Structural labels independently found: {", ".join(sorted(cats))}.'+(f' Missing structural label {next(iter(missing))}; bounded statement contains independently identified nonempty positions.' if missing else '')),
  'BS03':ver('VIOLATED' if any(rows[i]['label'] in BADCASH for i in cash) else 'PASS',evidence(cash,True),f'Table and note establish currency/deposit or restricted-cash composition, independently of label; display labels: {[rows[i]["label"] for i in cash]}.'),
  'BS04':ver('VIOLATED' if any(rows[i]['label'] in BADRE for i in retained) else 'PASS',evidence(retained,True),f'Independent disclosure establishes accumulated undistributed result, not contributed capital/statutory reserve; display label: {rows[retained[0]]["label"]}.'),
  'BS05':ver('VIOLATED' if any(rows[i]['sec']!='Equity' for i in treasury) else 'PASS' if treasury else 'NOT_ASSESSED',
             evidence(treasury,True) if treasury else [f'explicit consolidated absence@L{prefixes[ABSENCE]}'],
             f'Only observed issuer-reacquired shares are displayed in {rows[treasury[0]]["sec"]}.' if treasury else 'Explicit statement-scoped absence across all sections and bounded consolidated presentation.'),
 }
 return {'assessments':assessments,'reference_codes':[k for k,a in assessments.items() if a['finding']=='VIOLATED'],'equity':str(amounts['Equity'])}

def signatures(text):
 rows,pre,_=parse(text)
 regular=[r for r in rows.values() if not r['label'].startswith('total ')]
 # Ignore headline, year, cosmetic spacing and digit formatting for canonical content.
 canonical=sorted((r['sec'],r['cat'],r['label'],str(r['amount']),norm(r['note'])) for r in rows.values())
 # A normalized structural duplicate requires the same substantive row topology and coverage,
 # not absolute numbers, title, display order or typography.
 topo=sorted((r['sec'],r['cat'],r['label']) for r in regular)
 return (hashit(text),hashit(repr(canonical)),hashit(repr(topo)))

def validate_directory(dst):
 manifest=json.loads((dst/'custodian/candidate_manifest.json').read_text(encoding='utf-8'))
 cs=manifest['cases']
 want={'clean_standard':10,'clean_complex':10,**{f'isolated_BS0{i}':10 for i in range(1,6)},'double':20,'multi':10}
 check(Counter(c['stratum'] for c in cs)==want,'incorrect case allocation')
 check(len({c['case_id'] for c in cs})==len(cs)==100,'duplicate or missing cases')
 check(set((dst/'stimuli').glob('*.md'))=={dst/'stimuli'/f"{c['case_id']}.md" for c in cs}, 'stimulus count/binding drift')
 check(manifest['status'].startswith('HOLD') and manifest['independent_assessments_received']==0,'candidate file masquerades as released reference')
 by_id={c['case_id']:c for c in cs};seen=(set(),set(),set())
 families={s:set() for s in want}
 equity_signs=Counter()
 for c in cs:
  st,cid=c['stratum'],c['case_id']
  raw=(dst/'stimuli'/f'{cid}.md').read_bytes();t=raw.decode('utf-8')
  check(sha256(raw).hexdigest()==c['table_sha256'],f'{cid} custody hash mismatch')
  check(all(x not in t for x in (cid,'BS01','BS02','BS03','BS04','BS05','CSFP','generator','reference_codes')),
        f'{cid} leaked custodian metadata')
  scored=assess(t)
  check(scored['reference_codes']==c['reference_codes'] and scored['assessments']==c['assessments'],f'{cid} assessments disagree')
  val=Decimal(scored['equity']);equity_signs['positive' if val>0 else 'negative' if val<0 else 'zero']+=1
  scan=signatures(t)
  check(tuple(c['canonical_signatures'])==scan and c['structural_signature']==scan[2],f'{cid} structural signature mismatch')
  for bucket,sig in zip(seen,scan):
   check(sig not in bucket,f'{cid} duplicate signature');bucket.add(sig)
  pair=by_id[c['matched_control_id']]
  check(not pair['reference_codes'] and pair['matched_control_group']==c['matched_control_group'],f'{cid} missing matched clean group')
  families[st].add(c['structural_family'])
 check(all(len(group)==10 for group in families.values()),'a stratum is not spread across ten topology families')
 check(all(equity_signs[k] for k in ('positive','negative','zero')),'lack of equity sign diversity')
 return dict(candidate_cases=100,candidate_memberships=500,equity_signs=dict(equity_signs),
             independent_assessments_received=0,required_independent_assessments=1000,
             released_reference_memberships=0,unresolved_independent_disagreements=None,
             status='HOLD_INDEPENDENT_REFERENCE_VALIDATION_REQUIRED')

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--dest',type=Path,default=Path(__file__).parent);a=p.parse_args()
 print(json.dumps(validate_directory(a.dest),indent=2,sort_keys=True))
