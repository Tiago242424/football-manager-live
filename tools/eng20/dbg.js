const S=require(process.env.SIM),F=S.FMA,EN=+process.env.ENG||22;const POS=["GK","LB","CB","CB","RB","CM","DM","CM","LW","ST","RW"];
const sq=t=>({sp:+(process.env.SPV||0),players:POS.map((p,k)=>{const P=F.make(t+k,p,124,26,k%3);return{num:k+1,name:t+k,role:p,fm:P.a,a:F.engine(P.a,p)}}),bench:[]});
let np=0,sw=0,L30=0,poss=0,C={},O={},wsum=0,n=0;const [a,b]=process.argv[2].split(",").map(Number);
for(let i=a;i<b;i++){const m=S.createMatch(9000+i*37,[],{engine:EN,crowd:.8,neutral:1,ai:[false,false],home:0,squads:[sq("H"+i),sq("A"+i)]});let lk=m.kicks,w=null,cr=null,oo=null;n++;
 while(m.phase!=="full"){m.step();if(m.wonAt!==w){w=m.wonAt;poss++}
  if(m.kicks!==lk){lk=m.kicks;const q=m.pending;if(q&&q.t0===m.time-0.02||q&&Math.abs(q.t0-m.time)<.03){np++;if(q.L>24){const p=m.players[q.from];if(Math.abs(q.ty-p.y)>26)sw++}if(q.L>30)L30++}
   if(m.sp22&&m.sp22.go&&!m.sp22.seen){m.sp22.seen=1;m.sp22.tk=m.lastTouch;cr={S:m.sp22,t:m.time}}}
  if(cr){const b=m.ball;if(m.phase!=='play'||m.held||m.lastTouch!==cr.S.tk){const p=m.players[m.lastTouch],S0=cr.S;const k=S0.kind+":"+(m.phase!=='play'?'out ':'')+(p.team===S0.team?(p.id===S0.tk?'taker':p.id===S0.best?"best":S0.ids.includes(p.id)?"runner":"mate"):p.role==="GK"?"keeper":"def");C[k]=(C[k]||0)+1;
     cr=null}else if(cr.k0==null)cr.k0=m.kicks; if(cr&&!cr.m&&m.time>=cr.S.t0+cr.S.th){cr.m=1;const q=m.players[cr.S.best],l=cr.S.end[cr.S.ids.indexOf(q.id)];const d=Math.hypot(q.x-m.ball.x,q.y-m.ball.y);O.n=(O.n||0)+1;O.d=(O.d||0)+d;O.z=(O.z||0)+m.ball.z;O.bl=(O.bl||0)+Math.hypot(m.ball.x-l.x,m.ball.y-l.y);O.sp=(O.sp||0)+Math.hypot(q.vx,q.vy)}}
 }}
for(const k of["d","z","bl","sp"])O[k]=+(O[k]/O.n).toFixed(2);
console.log("passes",np/n,"switch",sw/n,"L30",L30/n,"poss",poss/n,O);console.log(Object.entries(C).sort((x,y)=>y[1]-x[1]).map(x=>x.join("=")).join("  "));
