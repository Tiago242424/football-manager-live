import json,sys,statistics as S
R=json.load(open(sys.argv[1]))
out={k:round(S.mean(r[k] for r in R),2) for k in ['deadPct','depth','width','nearBall','clumpPairs','stillPct','sprintPct','avgSpeed']}
for k in ['passes','ok','shots','dribbles','fouls']: out[k]=round(S.mean(sum(r[k]) for r in R),1)
out['xg']=round(S.mean(sum(r['xg']) for r in R),2); out['goals']=round(S.mean(sum(r['score']) for r in R),2); print(out)
