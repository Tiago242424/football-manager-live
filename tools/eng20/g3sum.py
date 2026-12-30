import json,sys
T={}
def add(a,b):
    for k,v in b.items():
        if isinstance(v,dict): add(a.setdefault(k,{}),v)
        elif isinstance(v,list): a[k]=[x+y for x,y in zip(a.get(k,[0]*len(v)),v)]
        else: a[k]=a.get(k,0)+v
for f in sys.argv[1:]:
    for l in open(f):
        if l.startswith('{'): add(T,json.loads(l))
        else: print(l.strip()[:300])
n=T['n']; print('n',n,'goals/m %.2f'%(sum(T['g'])/n),T['g'],'xg/m %.2f'%(sum(T['xg'])/n),'shots %.1f on %.1f cor %.1f off %.1f'%(T['shots']/n,T['on']/n,sum(T['cor'])/n,T['off']/n),'corner goals',T['corG'],'of',T['cor'])
for k in('x','how','st','kind','ks'): print(k,T[k])

print('acc %.1f'%(100*T['acc'][0]/T['acc'][1]),'passes',T['acc'][1]//n,*['%s %.1f'%(k,T[k]/n) for k in('f','y','rd','cr')],'over: played/kept',T['ov'][:2])
print('rules/m',{k:round(v/n,1) for k,v in sorted(T['r'].items())})
