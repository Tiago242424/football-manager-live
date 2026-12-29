// the same team twice, one player swapped: his attribute set A or B. What changes in what he does, per match
const S=require(process.env.SIM||"/tmp/e22/s21.js"),F=S.FMA;const N=+process.argv[3]||4,O=+process.argv[4]||0;
const POS=["GK","LB","CB","CB","RB","CM","DM","CM","LW","ST","RW"];
const CASE={W:[8,"LW",{dri:18,pac:17,acc:17,fla:16,agi:16,cro:9,fin:9,pas:10,vis:9,wor:10},{dri:10,pac:11,acc:11,fla:9,agi:11,cro:12,fin:12,pas:16,vis:16,wor:14}],
 Wc:[8,"LW",{cro:18,tec:14,dri:12,fin:7,cmp:9},{cro:7,tec:14,dri:14,fin:17,cmp:16}],
 ST:[9,"ST",{str:18,bal:16,fir:15,hea:16,jum:16,tea:15,bra:15,pac:9,acc:9,otb:11},{str:8,bal:10,fir:12,hea:8,jum:8,tea:9,bra:9,pac:18,acc:18,otb:16}],
 CM:[7,"CM",{sta:18,wor:17,otb:16,acc:14,pas:12,vis:9},{sta:10,wor:10,otb:8,acc:10,pas:17,vis:17,tec:16}],
 DM:[6,"DM",{wor:18,agg:17,sta:17,tck:17,pas:9,vis:8},{wor:10,agg:7,sta:10,tck:12,pas:17,vis:17,tec:16,cmp:16}],
 FB:[4,"RB",{sta:17,otb:15,wor:16,acc:16,pac:16,cro:16,dri:15,mar:9,pos:9},{sta:10,otb:6,wor:10,acc:10,pac:11,cro:7,dri:7,mar:17,pos:17}],
 CB:[2,"CB",{pas:17,cmp:17,fir:15,vis:15,hea:10,agg:9},{pas:6,cmp:9,fir:7,vis:6,hea:17,agg:17,str:16}],
 GK:[0,"GK",{tro:18,acc:16,ecc:14,ant:15},{tro:4,acc:8,ecc:5,ant:10}]};
const k=process.argv[2],[ix,pos,A,B]=CASE[k];
for(const[nm,D]of[["A",A],["B",B]]){const T={};let gf=0,ga=0;for(let i=O;i<O+N;i++){const sq=(t,me)=>({players:POS.map((p,j)=>{const P=F.make(t+j,p,124,26,p==="ST"?2:0);if(me&&j===ix)Object.assign(P.a,D);return{num:j+1,name:t+j,role:p,fm:P.a,a:F.engine(P.a,p)}}),bench:[]});
 const m=S.createMatch(3000+i*77,[],{engine:+(process.env.ENG||20),crowd:.8,neutral:1,ai:[false,false],home:0,squads:[sq("X"+i,1),sq("Y"+i)]});let n=0,c={t:0,x:0,y:0,w:0,on:0,sw:0,box:0,front:0};while(m.phase!=="full"){m.step();if(m.phase==="play"){const p=m.players[ix],s=m.half===1?1:-1;if(m.tick%25===0&&!p.off){c.t++;c.x+=52.5+(p.x-52.5)*s;if(m.lastTeam===0){c.on++;c.w+=Math.abs(p.y-34);c.front+=52.5+(p.x-52.5)*s;if((p.x-52.5)*s>36&&Math.abs(p.y-34)<20)c.box++}}if(m.owner&&m.owner.id===ix)c.sw++}}
 const q=m.ps["X"+i+ix]||{};for(const z of["sh","pa","tk","dr","cr","ta","tw","hu","hr","g","a"])T[z]=(T[z]||0)+(q[z]||0);T.onball=(T.onball||0)+c.sw/50;T.avgx=(T.avgx||0)+c.x/c.t;T.attx=(T.attx||0)+c.front/c.on;T.wide=(T.wide||0)+c.w/c.on;T.box=(T.box||0)+c.box/2;gf+=m.score[0];ga+=m.score[1]}
 console.log(JSON.stringify({k,nm,n:N,gf,ga,style:F.styleText(pos,Object.assign({},F.make("X00",pos,124,26,0).a,D)).map(x=>x.name),T:Object.fromEntries(Object.entries(T).map(([a,b])=>[a,+(b/N).toFixed(1)]))}))}
