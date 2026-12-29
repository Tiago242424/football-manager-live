import json,sys
fs=sys.argv[1:];C=[[json.loads(l) for l in open(f) if l[0]=='{'] for f in fs]
ks=[];[ks.append(k) for c in C for r in c for k in r if k not in ks]
print(' '*16+''.join(f"{f.split('/')[-1][:12]:>13}" for f in fs))
for k in ks:
    row=[]
    for c in C:
        v=[r[k] for r in c if r.get(k) is not None]; row.append(f"{sum(v)/len(v):13.2f}" if v else ' '*13)
    print(f"{k:16}"+''.join(row))
