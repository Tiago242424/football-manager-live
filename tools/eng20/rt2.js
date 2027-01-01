// only corners: a corner is forced as soon as the last one is over
const S=require(process.env.SIM||'/tmp/e22/s26.js'),F=S.FMA;const POS=["GK","LB","CB","CB","RB","CM","DM","CM","LW","ST","RW"];const sq=t=>({players:POS.map((p,k)=>{const P=F.make(t+k,p,124,26,k%3);return{num:k+1,name:t+k,role:p,fm:P.a,a:F.engine(P.a,p)}}),bench:[]});
const kind=process.argv[2],N=+process.argv[3],DR=+process.argv[4]||0,X=JSON.parse(process.argv[5]||"{}"),EN=+process.env.ENG||23;let c=0,g=0,sh=0,fc={a:0,d:0,k:0,x:0},sd=0,t0=Date.now();
while(c<N){const sc=[0,1].map(t=>({tick:0,team:t,key:"corner",value:{runs:[[9,1],[5,-3],[6,4],[11,0]],aim:[9,1],kind}}));const i=sd++,m=S.createMatch(5000+i*13,sc,{engine:EN,crowd:.8,neutral:1,home:0,drill:[DR,DR],squads:[sq("H"+i),sq("A"+i)],...X});let st=0,tk=null,tm=0,tt=0,w=0,mine=0,last=0;
 while(m.phase!=="full"&&m.half===1&&c<N&&mine<16){m.step();
  if(st===0&&m.phase==="play"&&m.time>20&&m.time-last>6){const tg=mine%2,d=m.players.find(p=>p.team===tg&&p.role==="GK").x<52?1:-1,gx=d>0?105:0;m.owner=null;m.held=null;m.pending=null;m.ball.x=gx+d*.4;m.ball.y=mine%4<2?14:54;m.ball.z=.1;m.ball.vx=d*3;m.ball.vy=m.ball.vz=0;m.lastTeam=1-tg;m.lastTouch=m.players.find(p=>p.team===1-tg&&!p.off&&p.role==="CB").id;st=1;tt=m.time;continue}
  if(st===1){if(m.restart&&m.restart.type==="corner"){st=2;tk=m.restart.taker;tm=m.restart.team}else if(m.restart||m.time-tt>5){st=0;last=m.time}}
  else if(st===2&&m.phase==="play"){st=3;c++;mine++;tt=m.time;w=m.events.length;m._f=0}
  else if(st===3){if(!m._f&&m.lastTouch!==tk){m._f=1;const p=m.players[m.lastTouch];fc[p.role==="GK"?"k":p.team===tm?"a":"d"]++}if(m.phase!=="play"&&!m._f){m._f=1;fc.x++}
   for(;w<m.events.length;w++){const e=m.events[w];if((e.type==="shot"||e.type==="header")&&e.team===tm)sh++;if(e.type==="goal"&&e.team===tm)g++}
   if(m.time-tt>9){st=0;last=m.time}}
 }}
console.log(kind.padEnd(6),"drill",DR,"corners",c,"shots",(100*sh/c).toFixed(0)+"%","goals",g,(100*g/c).toFixed(1)+"%","first touch att/def/gk/none",[fc.a,fc.d,fc.k,fc.x].map(x=>Math.round(100*x/c)).join("/"),((Date.now()-t0)/1000).toFixed(0)+"s");
