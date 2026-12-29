import argparse
import json
from .benchmark import benchmark
from .registry import sources,validate_sources
from .simulator import make_network,simulate
from .palace import demo
from .dandi import sync_to
from .rra import experiment
from .rra_benchmark2 import experiment2
from .rra_abstraction import experiment3
from .rra_active import experiment4
from .rra_meta import experiment5
from .rra_transfer import experiment6
from .rra_continuous import experiment7
from .rra_delayed import experiment8
from .rra_flexibility import experiment9
from .rra_verification import experiment10
from .rra_audit import experiment11
from .rra_challenge import experiment12
from .rra_stopping import experiment13
from .rra_external import experiment14

def main():
    p=argparse.ArgumentParser(prog='cerebr8',description='CEREBR8 open research starter')
    sub=p.add_subparsers(dest='command',required=True)
    sub.add_parser('sources')
    sub.add_parser('palace-demo')
    model=sub.add_parser('model')
    model.add_argument('--neurons',type=int,default=64)
    model.add_argument('--steps',type=int,default=200)
    bench=sub.add_parser('benchmark')
    bench.add_argument('--neurons',type=int,default=100)
    bench.add_argument('--steps',type=int,default=350)
    sync=sub.add_parser('dandi-sync')
    sync.add_argument('--limit',type=int,default=10)
    sync.add_argument('--output',default='data/dandi_public_catalog.json')
    rra=sub.add_parser('rra')
    rra.add_argument('--output',default='experiments/rra/run')
    rra2=sub.add_parser('rra2')
    rra2.add_argument('--output',default='experiments/rra/rra002_run')
    rra3=sub.add_parser('rra3')
    rra3.add_argument('--output',default='experiments/rra/rra003_run')
    rra4=sub.add_parser('rra4')
    rra4.add_argument('--output',default='experiments/rra/rra004_run')
    rra5=sub.add_parser('rra5')
    rra5.add_argument('--output',default='experiments/rra/rra005_run')
    for k in (6,7,8,9,10,11,12,13,14):
        parser=sub.add_parser(f"rra{k}")
        parser.add_argument("--output",default=f"experiments/rra/rra{k:03d}_run")
        if k==13:
            parser.add_argument("--prior-summary",default="experiments/rra/rra012/summary.json")
            parser.add_argument("--no-trace",action="store_true")
    args=p.parse_args()
    if args.command=='sources':
        values=sources();validate_sources(values)
        result={'count':len(values),'groups':{d:len([x for x in values if x['division']==d]) for d in ('map','model','optimize','core')},'sources':values}
    elif args.command=='model':
        graph=make_network(args.neurons)
        result=simulate(graph,args.steps)
        result.pop('history');result.pop('final_potentials')
        result['data_type']='SYNTHETIC — not inferred from human or animal data'
    elif args.command=='benchmark': result=benchmark(args.neurons,args.steps)
    elif args.command=='palace-demo': result=demo()
    elif args.command=='rra': result=experiment(args.output)
    elif args.command=='rra2': result=experiment2(args.output)
    elif args.command=='rra3': result=experiment3(args.output)
    elif args.command=='rra4': result=experiment4(args.output)
    elif args.command=='rra5': result=experiment5(args.output)
    elif args.command=='rra6': result=experiment6(args.output)
    elif args.command=='rra7': result=experiment7(args.output)
    elif args.command=='rra8': result=experiment8(args.output)
    elif args.command=='rra9': result=experiment9(args.output)
    elif args.command=='rra10': result=experiment10(args.output)
    elif args.command=='rra11': result=experiment11(args.output)
    elif args.command=='rra12': result=experiment12(args.output)
    elif args.command=='rra13': result=experiment13(args.output,prior_summary=args.prior_summary,instrument=not args.no_trace)
    elif args.command=='rra14': result=experiment14(args.output)
    else:
        result={'saved_public_metadata_records':sync_to(args.output,args.limit),'path':args.output}
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
