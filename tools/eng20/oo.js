// only one-on-ones: the striker is put clean through, 27 m out
const S=require(process.env.SIM||'/tmp/e22/s26.js'),F=S.FMA;const POS=["GK","LB","CB","CB","RB","CM","DM","CM","LW","ST","RW"];
const N=+process.argv[2],X=JSON.parse(process.argv[3]||"{}"),q=+process.argv[4]||124,kq=+process.argv[5]||124;const sq=t=>({players:POS.map((p,k)=>{const P=F.make(t+k,p,p==="GK"?kq:p==="ST"?q:124,26,k%3);return{num:k+1,name:t+k,role:p,fm:P.a,a:F.engine(P.a,p)}}),bench:[]});
let n=0,g=0,H={},T={},sd=0,D=0,KO=0,nd=0;
while(n<N){const i=sd++,m=S.createMatch(7000+i*13,[],{engine:+process.env.ENG||23,crowd:.8,neutral:1,home:0,squads:[sq("H"+i),sq("A"+i)],...X});let st=0,last=0,mine=0,tt=0,w=0,tm=0;
 while(m.half===1&&m.phase!=="full"&&n<N&&mine<20){m.step();
  if(st===0&&m.phase==="play"&&m.time>15&&m.time-last>4&&!m.held){tm=mine%2;const P=m.players,d=P.find(p=>p.team===tm&&p.role==="GK").x<52?1:-1,gx=d>0?105:0,o=P.find(p=>p.team===tm&&p.role==="ST"&&!p.off),k=P.find(p=>p.team!==tm&&p.role==="GK");if(!o)break;const y=34+((mine*7)%17-8);
    o.x=gx-d*27;o.y=y;o.vx=d*6.5;o.vy=0;o.cool=0;k.x=gx-d*5;k.y=34+(y-34)*.15;k.cool=0;for(const p of P)if(p.team!==tm&&p!==k&&(p.x-o.x)*d>-4){p.x=o.x-d*(4+Math.abs(p.y-34)*.15);}
    m.ball.x=o.x+d*.6;m.ball.y=y;m.ball.z=0;m.ball.vx=d*6.5;m.ball.vy=m.ball.vz=0;m.pending=null;m.offs=null;m.shot=null;m.owner={id:o.id,t:.3};m.lastTouch=o.id;m.lastTeam=tm;st=1;n++;mine++;tt=m.time;w=m.events.length;continue}
  if(st===1){let done=m.time-tt>9;for(;w<m.events.length;w++){const e=m.events[w];if(e.team===tm&&(e.type==="shot"||e.type==="header")&&!st.s){const h=e.how||"plain";(H[h]=H[h]||[0,0,0])[0]++;if(e.onT)H[h][1]++;D+=e.d||0;nd++;var ev=e}if(e.type==="goal"&&e.team===tm){g++;if(ev)H[ev.how||"plain"][2]++;done=1}else if(e.team!==tm&&/smother|save/.test(e.type))T[e.type]=(T[e.type]||0)+1}
   if(done||m.phase!=="play"&&m.time-tt>1){st=0;last=m.time}}}}
console.log("one-on-ones",n,"goals",g,(100*g/n).toFixed(0)+"%","shot dist",(D/nd).toFixed(1),JSON.stringify(H),JSON.stringify(T));
