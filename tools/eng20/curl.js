// counts link-ups per match: one-two (A>B>A within 5 s, A moved 5 m on), lay-off (forward ball into a forward, set back or square first time within 1.3 s), third man (A>B>C, C beyond both, within 4 s), overlap (wide ball to a full-back ahead of the winger who had it), combos of 3+ quick passes
const S=require(process.env.SIM),F=S.FMA;const X=JSON.parse(process.argv[2]||"{}"),eng=+(process.env.ENG||21);const POS=["GK","LB","CB","CB","RB","CM","DM","CM","LW","ST","RW"];
const sq=t=>({players:POS.map((p,k)=>{const P=F.make(t+k,p,124,26,k%3);return{num:k+1,name:t+k,role:p,fm:P.a,a:F.engine(P.a,p)}}),bench:[]});
const CY=34;const sh={n:0,bow:0,err:0,max:0,goal:0,onT:0},pa={n:0,bow:0,err:0,done:0,all:0,allDone:0};const goals=[];
for(const i of (process.argv[3]||"0,1").split(",")){const m=S.createMatch(5000+i*91,[],{engine:21,crowd:.8,neutral:1,ai:[false,false],home:0,squads:[sq("H"+i),sq("A"+i)],...X});let tr=null,lk=-1,sc=0,last=null;
while(m.phase!=="full"){m.step();const b=m.ball,k=m.kicks;
 if(tr&&(k!==tr.k||!b.w||m.owner||m.phase!=="play")){const e=tr.p[tr.p.length-1],a=tr.p[0],L=Math.hypot(e[0]-a[0],e[1]-a[1]);if(L>6){let mx=0;for(const q of tr.p){const c=Math.abs((e[0]-a[0])*(q[1]-a[1])-(e[1]-a[1])*(q[0]-a[0]))/L;if(c>mx)mx=c}
   if(tr.sh){sh.n++;sh.bow+=mx;sh.max=Math.max(sh.max,mx);const g=a[0]<e[0]?105:0;if(Math.abs(e[0]-g)<3){sh.err+=Math.abs(e[1]-tr.sh.yg);sh.en=(sh.en||0)+1}last={t:m.time,mx,L,seed:5000+i*91}}
   else{pa.n++;pa.bow+=mx;pa.max=Math.max(pa.max||0,mx);if(b.wt<=0.05||m.owner){pa.en=(pa.en||0)+1;if(tr.tx!=null&&b.wt<=.1){pa.e2=(pa.e2||0)+1;pa.err+=Math.hypot(e[0]-tr.tx,e[1]-tr.ty)}}}}tr=null}
 if(b.w&&k!==lk){lk=k;const p=m.pending;tr={k,p:[],sh:m.shot&&m.shot.live?m.shot:null,tx:p?p.tx:null,ty:p?p.ty:null}}
 if(tr)tr.p.push([b.x,b.y]);
 const g=m.score[0]+m.score[1];if(g>sc){sc=g;if(last&&m.time-last.t<1.5){sh.goal++;goals.push(last)}}}}
for(const o of [sh,pa]){o.bow=+(o.bow/o.n).toFixed(2);}sh.err=+(sh.err/(sh.en||1)).toFixed(2);pa.err=+(pa.err/(pa.e2||1)).toFixed(2);console.log(JSON.stringify({sh,pa,goals}))