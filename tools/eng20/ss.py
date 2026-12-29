import json,sys
for f in sys.argv[1:]:
    L=[json.loads(l) for l in open(f) if l[0]=='{'];n=len(L)
    if not n: print(f,0);continue
    a=lambda k,t:sum(x[k][t] for x in L)/n; w=sum(x['s'][0]>x['s'][1] for x in L)/n;d=sum(x['s'][0]==x['s'][1] for x in L)/n
    print(f"{f.split('/')[-1]:12} n={n} goals {a('s',0):.2f}-{a('s',1):.2f} xg {a('xg',0):.2f}-{a('xg',1):.2f} shots {a('sh',0):.1f}-{a('sh',1):.1f} on {a('on',0):.1f}-{a('on',1):.1f} WDL {w:.0%}/{d:.0%}/{1-w-d:.0%} poss {100*sum(x['ps'][0]/sum(x['ps']) for x in L)/n:.0f}% acc {sum(sum(x['ok']) for x in L)/sum(sum(x['pa']) for x in L):.0%} pass {a('pa',0)+a('pa',1):.0f} fouls {a('f',0)+a('f',1):.0f} yel {a('y',0)+a('y',1):.1f} red {a('r',0)+a('r',1):.2f} corn {a('c',0)+a('c',1):.1f} offs {a('o',0)+a('o',1):.1f}")
