// counts link-ups per match: one-two (A>B>A within 5 s, A moved 5 m on), lay-off (forward ball into a forward, set back or square first time within 1.3 s), third man (A>B>C, C beyond both, within 4 s), overlap (wide ball to a full-back ahead of the winger who had it), combos of 3+ quick passes
const S=require(process.env.SIM),F=S.FMA;const X=JSON.parse(process.argv[2]||"{}"),eng=+(process.env.ENG||21);const POS=["GK","LB","CB","CB","RB","CM","DM","CM","LW","ST","RW"];
const sq=t=>({players:POS.map((p,k)=>{const P=F.make(t+k,p,124,26,k%3);return{num:k+1,name:t+k,role:p,fm:P.a,a:F.engine(P.a,p)}}),bench:[]});
const R={one2:0,layoff:0,third:0,overlap:0,quick:0,endShot:0,passes:0,goals:0,shots:0,xg:0,pl:0,ot:0},ids=(process.argv[3]||"0,1").split(",");
for(const i of ids){const m=S.createMatch(5000+i*91,JSON.parse(process.env.SC||"[]"),{engine:eng,crowd:.8,neutral:1,ai:[false,false],home:0,squads:[sq("H"+i),sq("A"+i)],...X});let lp=null,h=[],ls=null,lk=[-99,-99],run=0,rt=-9;
while(m.phase!=="full"){m.step();if(m.lastTeam!==undefined&&h.length&&m.lastTeam!==h[0].team){h=[];run=0}
 if(m.shot&&m.shot!==ls){ls=m.shot;const t=m.players[ls.by].team;if(m.time-lk[t]<8)R.endShot++}
 const p=m.pending;if(p&&p!==lp){lp=p;const a=m.players[p.from],b=m.players[p.to],d=(a.team===0)===(m.half===1)?1:-1;const e={team:p.team,from:p.from,to:p.to,t:m.time,ax:a.x*d,ay:a.y,bx:b.x*d,by:b.y,tx:p.tx*d,ty:p.ty,L:p.L};R.passes++;R.pl+=p.L;const q=h[h.length-1];if(q&&q.team!==e.team)h=[];
  if(q&&q.team===e.team&&q.to===e.from){const dt=e.t-q.t;let k=0;if(e.to===q.from&&dt<5&&e.tx-q.ax>4){R.one2++;k=1}
   if(/ST|LW|RW|AM/.test(a.role)&&q.tx-q.ax>5&&e.tx<e.ax+1&&e.L<16&&dt<2.6){R.layoff++;k=1}
   if(e.to!==q.from&&dt<4&&e.tx>e.ax+3&&e.tx>q.ax+8&&q.L<22&&m.runs&&m.runs[e.to]){R.third++;k=1}
   if(/B$/.test(b.role)&&b.role!=="CB"&&/LW|RW/.test(a.role)&&e.tx>e.ax+2&&Math.abs(e.ty-34)>18){R.overlap++;k=1}
   run=dt<2.6?run+1:1;if(run===3)R.quick++;if(k)lk[e.team]=e.t}else run=1;
  h.push(e);if(h.length>4)h.shift()}}
R.goals+=m.score[0]+m.score[1];const st=m.stats;R.shots+=st.shots[0]+st.shots[1];R.xg+=st.xg[0]+st.xg[1];if(m.x21)for(const k in m.x21)R['s_'+k]=(R['s_'+k]||0)+m.x21[k][0]+m.x21[k][1]}
for(const k in R)R[k]/=k==="pl"?1:ids.length;R.pl=R.pl/(R.passes*ids.length);console.log(JSON.stringify(Object.fromEntries(Object.entries(R).map(([k,v])=>[k,+v.toFixed(1)]))));
