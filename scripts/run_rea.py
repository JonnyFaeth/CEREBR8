"""Frozen REA-030/031: deterministic experiment runner. Run from repository root."""
import argparse,csv,gzip,hashlib,io,json,platform,random,sys
from collections import defaultdict
from dataclasses import asdict
from pathlib import Path
from statistics import mean
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from cerebr8.rea import (RepresentationLearner,representation_world,candidate_library,
                         candidate_columns,VersionSpace,query_world)

N=32
R_FAMILIES=('rank6','rank8','full','hash','noisy')
R_POLICIES=('raw','raw_support','random_coords','adaptive')
R_BUDGETS=(24,48)
Q_FAMILIES=('in_library','skewed','out_of_library','noisy')
Q_POLICIES=('random','spacefill','random_disagree','balance')
Q_BUDGETS=(4,8,12,16)


def output_json(path,v): path.write_text(json.dumps(v,indent=2,sort_keys=True)+'\n')

def output_jsonl(path,values):
    with path.open('wb') as raw:
        with gzip.GzipFile(fileobj=raw,mode='wb',filename='',mtime=0) as zz:
            for row in values: zz.write((json.dumps(row,sort_keys=True,separators=(',',':'))+'\n').encode())

def output_csv(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)


def evaluate(preds,ys):
    p=sum(v<<i for i,(v,_) in enumerate(preds));a=sum(int(ok)<<i for i,(_,ok) in enumerate(preds))
    y=sum(v<<i for i,v in enumerate(ys));e=(p^y)
    return dict(n=len(ys),errors=e.bit_count(),accepted=a.bit_count(),wrong=(a&e).bit_count(),prediction=hex(p),admission=hex(a))


def rep_runs():
    rows=[];worlds=[]
    for fi,family in enumerate(R_FAMILIES):
        for i in range(N):
            seed=300000+fi*1000+i
            w=representation_world(seed,family);worlds.append(w)
            for policy in R_POLICIES:
                for budget in R_BUDGETS:
                    l=RepresentationLearner(policy,w['width'],w['xs'][:48],random.Random(seed+7717))
                    l.fit(list(zip(w['xs'][:budget],w['observed'][:budget])))
                    train_work=l.work.total()
                    preds=[l.predict(x) for x in w['xs'][48:]]
                    in_work=l.work.total()
                    stress=[l.predict(x) for x in w['stress']]
                    rows.append(dict(seed=seed,family=family,policy=policy,budget=budget,rank=w['rank'],
                                     coords=';'.join(map(str,l.coords)),learned_rank=len(l.support.rows) if l.support else -1,
                                     model_rank=len(l.model.rows),inconsistent=int(l.model.inconsistent),
                                     **evaluate(preds,w['ys'][48:]),stress_n=len(stress),stress_admitted=sum(ok for _,ok in stress),
                                     train_work=train_work,work=in_work,stress_work=l.work.total()-in_work,**asdict(l.work)))
    return rows,worlds


def query_runs():
    lib=candidate_library();cols=candidate_columns(lib);rows=[];worlds=[];trace=[]
    for fi,family in enumerate(Q_FAMILIES):
        for i in range(N):
            seed=310000+fi*1000+i
            w=query_world(seed,family,lib);worlds.append(w)
            observed=int(w['observed'],16);truth=int(w['truth'],16)
            for pi,policy in enumerate(Q_POLICIES):
                model=VersionSpace(cols,len(lib));rng=random.Random(seed+1901+pi*77777);history=[]
                for j in range(16):
                    eligible=[x for x in w['pool'] if x not in history]
                    if j<4: x,score=w['pool'][j],None
                    else: x,score=model.choose(policy,eligible,history,rng)
                    assert x in eligible
                    before=model.alive.bit_count();label=(observed>>x)&1;model.observe(x,label);history.append(x)
                    trace.append(dict(seed=seed,family=family,policy=policy,step=j+1,x=x,label=label,
                                      before=before,after=model.alive.bit_count(),score=score,work=model.work.total()))
                    if j+1 in Q_BUDGETS:
                        work=model.work.total()
                        # Evaluate without charging repeated checkpoint predictions to future acquisition policies.
                        saved=asdict(model.work)
                        preds=[model.predict(x) for x in w['test']]
                        prediction_work=model.work.total()-work
                        for k,v in saved.items():setattr(model.work,k,v)
                        rows.append(dict(seed=seed,family=family,policy=policy,budget=j+1,
                                         alive=model.alive.bit_count(),truth_alive=int(w['truth_index'] is not None and bool(model.alive>>w['truth_index']&1)),
                                         **evaluate(preds,[(truth>>x)&1 for x in w['test']]),
                                         query_work=work,prediction_work=prediction_work,work=work+prediction_work,
                                         **saved))
    return rows,worlds,trace,lib


def metrics(rs):
    n=sum(r['n'] for r in rs);a=sum(r['accepted'] for r in rs);w=sum(r['wrong'] for r in rs)
    out=dict(rows=len(rs),n=n,error=sum(r['errors'] for r in rs)/n,coverage=a/n,
             wrong=w,accepted=a,risk=w/a if a else None,mean_work=mean(r['work'] for r in rs),
             no_admissions=sum(r['accepted']==0 for r in rs))
    if 'stress_n' in rs[0]:
        t=sum(r['stress_n'] for r in rs);o=sum(r['stress_admitted'] for r in rs)
        out.update(stress_n=t,stress_admitted=o,stress_coverage=o/t if t else None,
                   inconsistent=sum(r['inconsistent'] for r in rs))
    else:
        out.update(empty=sum(r['alive']==0 for r in rs),mean_survivors=mean(r['alive'] for r in rs))
    return out


def paired_ci(rows,policy,baseline,key,relative=False,seed=84017):
    by=defaultdict(dict)
    for r in rows:by[(r['family'],r['seed'],r['budget'])][r['policy']]=r
    groups=defaultdict(list)
    for (f,s,b),ps in by.items():groups[(f,s)].append((ps[policy][key],ps[baseline][key]))
    strata=defaultdict(list)
    for (f,s),pairs in groups.items():strata[f].append((sum(x for x,y in pairs),sum(y for x,y in pairs)))
    def delta(pairs):
        a=sum(x for x,y in pairs);b=sum(y for x,y in pairs)
        return (b-a)/b if relative and b else (b-a)/len(pairs)
    allp=[p for ps in strata.values() for p in ps];rng=random.Random(seed);vals=[]
    for _ in range(4000): vals.append(delta([rng.choice(ps) for ps in strata.values() for _ in ps]))
    vals.sort();return dict(point=delta(allp),lo=vals[100],hi=vals[3899],clusters=len(allp))


def summarize(rows,kind):
    families,policies,budgets=(R_FAMILIES,R_POLICIES,R_BUDGETS) if kind=='030' else (Q_FAMILIES,Q_POLICIES,Q_BUDGETS)
    table={f:{str(b):{p:metrics([r for r in rows if (r['family'],r['budget'],r['policy'])==(f,b,p)]) for p in policies} for b in budgets} for f in families}
    if kind=='030':
        clean=[r for r in rows if r['family'] in ('rank6','rank8')]
        aggregate={p:metrics([r for r in clean if r['policy']==p]) for p in policies}
        contrasts={p:paired_ci(clean,'adaptive',p,'work',True) for p in policies if p!='adaptive'}
        a=aggregate['adaptive'];base=aggregate['raw_support'];full=table['full']
        full_overhead=max(full[str(b)]['adaptive']['mean_work']/full[str(b)]['raw']['mean_work']-1 for b in budgets)
        risk=lambda x:x['risk'] if x['risk'] is not None else 1
        gates={'compressed_work_gain':contrasts['raw_support']['point']>=.20 and contrasts['raw_support']['lo']>0,
               'compressed_error_noninferiority':a['error']<=base['error']+.01,
               'compressed_coverage_noninferiority':a['coverage']>=base['coverage']-.01,
               'compressed_risk':risk(a)<=.05 and a['coverage']>=.5,
               'fullrank_overhead':full_overhead<=.10,
               'off_support':a['stress_admitted']==0,
               'misspecified_hash':all(table['hash'][str(b)]['adaptive']['coverage']<=.10 for b in budgets),
               'noisy_risk':all(risk(table['noisy'][str(b)]['adaptive'])<=.10 and table['noisy'][str(b)]['adaptive']['coverage']>=.50 for b in budgets)}
        extras=dict(aggregate=aggregate,contrasts=contrasts,full_overhead=full_overhead)
    else:
        primary=[r for r in rows if r['family'] in ('in_library','skewed') and r['budget']==8]
        aggregate={p:metrics([r for r in primary if r['policy']==p]) for p in policies}
        contrasts={p:paired_ci(primary,'balance',p,'errors',True) for p in policies if p!='balance'}
        final=metrics([r for r in rows if r['family'] in ('in_library','skewed') and r['budget']==16 and r['policy']=='balance'])
        noise=table['noisy']['16']['balance'];out=table['out_of_library']
        gates={'primary_error_gain':all(v['point']>=.10 and v['lo']>0 for v in contrasts.values()),
               'primary_coverage':aggregate['balance']['coverage']>=.70,
               'primary_risk':aggregate['balance']['risk'] is not None and aggregate['balance']['risk']<=.05,
               'final_coverage':final['coverage']>=.85,'final_risk':final['risk'] is not None and final['risk']<=.05,
               'out_of_library':all(out[str(b)]['balance']['coverage']<=.10 for b in (8,12,16)),
               'noisy':noise['risk'] is not None and noise['risk']<=.10 and noise['coverage']>=.50}
        extras=dict(aggregate=aggregate,contrasts=contrasts,final=final)
    return dict(kind=kind,rows=len(rows),families=table,**extras,gates=gates,full_gate=all(gates.values()))


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--experiment',choices=['030','031'],required=True);ap.add_argument('--output',type=Path,required=True);args=ap.parse_args();out=args.output
    out.mkdir(parents=True,exist_ok=False)
    if args.experiment=='030':rows,worlds=rep_runs()
    else:
        rows,worlds,trace,lib=query_runs();output_jsonl(out/'trace.jsonl.gz',trace);output_json(out/'library.json',[dict(name=n,mask=hex(m)) for n,m in lib])
    output_csv(out/'runs.csv',rows);output_jsonl(out/'worlds.jsonl.gz',worlds)
    summary=summarize(rows,args.experiment);summary['archive_sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.iterdir())};output_json(out/'summary.json',summary)
    output_json(out/'environment.json',dict(python=sys.version,platform=platform.platform()))
    print(json.dumps(dict(rows=len(rows),gates=summary['gates'],full_gate=summary['full_gate'])))

if __name__=='__main__':main()
