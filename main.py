#!/usr/bin/env python3
"""Offline robots.txt parser and path evaluator."""
import argparse,json,re,sys
from pathlib import Path

def parse(text):
    groups=[]; agents=[]; rules=[]
    def flush():
        nonlocal agents,rules
        if agents: groups.append({'agents':agents,'rules':rules})
        agents=[]; rules=[]
    for raw in text.splitlines():
        line=raw.split('#',1)[0].strip()
        if not line or ':' not in line: continue
        key,val=(x.strip() for x in line.split(':',1)); key=key.lower()
        if key=='user-agent':
            if rules: flush()
            agents.append(val.lower())
        elif key in ('allow','disallow') and agents and val:
            rules.append({'kind':key,'path':val})
    flush(); return groups

def matches(pattern,path):
    if not pattern: return False
    expr='^'+re.escape(pattern).replace(r'\*','.*')
    if pattern.endswith('$'): expr=expr[:-2]+'$'
    else: expr+='.*'
    return re.match(expr,path) is not None

def allowed(groups,path,user_agent='*'):
    ua=user_agent.lower(); candidates=[]
    for g in groups:
        specificity=max((len(a) for a in g['agents'] if a=='*' or a in ua),default=-1)
        if specificity>=0: candidates.append((specificity,g['rules']))
    if not candidates: return True, None
    best=max(x[0] for x in candidates); rules=[r for s,rs in candidates if s==best for r in rs]
    hits=[r for r in rules if matches(r['path'],path)]
    if not hits: return True,None
    chosen=max(hits,key=lambda r:(len(r['path'].rstrip('$')),r['kind']=='allow'))
    return chosen['kind']=='allow',chosen

def main(argv=None):
    p=argparse.ArgumentParser(description='Evaluate robots.txt rules for a path; no network requests are made.')
    p.add_argument('file',type=Path); p.add_argument('--path',required=True); p.add_argument('--agent',default='*'); a=p.parse_args(argv)
    try: groups=parse(a.file.read_text(encoding='utf-8'))
    except OSError as e: print(f'error: {e}',file=sys.stderr); return 2
    ok,rule=allowed(groups,a.path,a.agent); print(json.dumps({'allowed':ok,'matched_rule':rule,'groups':len(groups)},indent=2)); return 0 if ok else 1
if __name__=='__main__': raise SystemExit(main())
