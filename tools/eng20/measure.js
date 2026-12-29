// the same yardstick for real tracking (10 fps) and our engine: feed frames {t,half,play,b:[x,y,z],own:team|-1,h:id|null,T:[[ [id,x,y,gk] ],[...]]}, team 0 always attacking +x
const q=(a,p)=>{if(!a.length)return NaN;a=a.slice().sort((x,y)=>x-y);return a[Math.min(a.length-1,Math.floor(p*a.length))]},mean=a=>a.length?a.reduce((x,y)=>x+y,0)/a.length:NaN;
module.exports=function(){const M={},add=(k,v)=>{(M[k]=M[k]||[]).push(v)},hist=new Map();let n=0,play=0,last=null,lastOwn=-1,possStart=null,passes=0,C={},dist={},T0=0,sprint=0,hsr=0,spr={},holdT=0;const inc=(k,v=1)=>C[k]=(C[k]||0)+v;
const zonesec={};
return{feed(f){n++;const isP=f.play;if(isP)play++;
 // speeds over 0.5 s
 for(const t of[0,1])for(const p of f.T[t]){let h=hist.get(p[0]);if(!h||h.half!==f.half||f.t-h.t[h.t.length-1]>.25){h={half:f.half,t:[],x:[],y:[],v:[]};hist.set(p[0],h)}h.t.push(f.t);h.x.push(p[1]);h.y.push(p[2]);if(h.t.length>13){h.t.shift();h.x.shift();h.y.shift()}
  const L=h.t.length;if(L>=6){const dt=h.t[L-1]-h.t[L-6],vx=(h.x[L-1]-h.x[L-6])/dt,vy=(h.y[L-1]-h.y[L-6])/dt,v=Math.hypot(vx,vy);p.vx=vx;p.vy=vy;p.v=v;if(v<11){if(!p[3]){const d=v*.1;dist.a=(dist.a||0)+d;if(isP){inc("sp_n");inc(v<.7?"stand":v<2?"walk":v<4?"jog":v<5.5?"run":v<7?"hsr":"sprint")}if(v>5.5)dist.h=(dist.h||0)+d;if(v>7)dist.s=(dist.s||0)+d;if(v>7&&!h.sp){h.sp=1;inc("sprints")}if(v<6)h.sp=0;}}
   if(L>=12&&isP&&!p[3]&&n%5===0){const d1=h.t[6]-h.t[1],ux=(h.x[6]-h.x[1])/d1,uy=(h.y[6]-h.y[1])/d1,u=Math.hypot(ux,uy);if(v>2&&u>2&&v<10&&u<10){add("turn",Math.abs(Math.atan2(ux*vy-uy*vx,ux*vx+uy*vy))*57.3)}const a=(v-u)/.5;if(v<10&&u<10)add("acc",Math.abs(a))}}}
 if(f.own<0||!isP){if(!isP&&possStart){end(f,"dead");}last=null===last?null:last;if(!isP)last=null;return}
 const o=f.own,D=1-o,s=o===0?1:-1,X=p=>p[1]*s,bx=f.b[0]*s; // attacking +
 if(!possStart||possStart.o!==o){if(possStart)end(f,"turn");possStart={o,t:f.t,x:bx,n:0,half:f.half}}
 function end(f,why){const P=possStart;add("poss_s",f.t-P.t);add("poss_pass",P.n);if(P.x<0&&P.fin)inc("ownhalf_to_final");if(P.x<0)inc("ownhalf_poss");possStart=null}
 if(bx>17.5)possStart.fin=1;
 if(f.h!=null){const me=f.T[o].find(p=>p[0]===f.h);if(me){if(last&&last.o===o&&last.id!==f.h){const d=Math.hypot(me[1]-last.px,me[2]-last.py);add("pass_len",d);add("pass_fwd",(me[1]-last.px)*s);possStart.n++;inc("passes");if(d>30)inc("longp");add("flight",f.t-last.t);add("hold",last.t-last.t0);add("ballv",d/Math.max(.1,f.t-last.t))}
   if(!last||last.id!==f.h||last.o!==o){last={o,id:f.h,t0:f.t}; }last.t=f.t;last.px=me[1];last.py=me[2];
   let m=1e9;for(const e of f.T[D])m=Math.min(m,Math.hypot(e[1]-me[1],e[2]-me[2]));if(n%5===0){add("press",m);if(bx>17.5)add("press_final",m);if(me.v!=null&&me.v<10)add("carr_v",me.v)}}}
 if(n%5)return;
 const A=f.T[o].filter(p=>!p[3]),E=f.T[D].filter(p=>!p[3]),gkD=f.T[D].find(p=>p[3]);if(A.length<9||E.length<9)return;
 const ax=A.map(X).sort((a,b)=>a-b),ex=E.map(X).sort((a,b)=>a-b),ay=A.map(p=>p[2]).sort((a,b)=>a-b),ey=E.map(p=>p[2]).sort((a,b)=>a-b);
 const zone=bx<-17.5?"own":bx<17.5?"mid":"fin";
 add("A_len_"+zone,ax[ax.length-1]-ax[0]);add("A_wid_"+zone,ay[ay.length-1]-ay[0]);add("D_len_"+zone,ex[ex.length-1]-ex[0]);add("D_wid_"+zone,ey[ey.length-1]-ey[0]);
 add("D_line_"+zone,52.5-ex[ex.length-1]);// deepest outfielder to own goal
 add("D_4line_"+zone,(()=>{const k=ex.slice(-4);return k[3]-k[0]})());add("D_ballgap_"+zone,ex[ex.length-1]-bx);
 add("A_last_"+zone,ex[ex.length-1]-ax[ax.length-1]);// furthest forward attacker vs line
 add("behind_"+zone,E.filter(p=>X(p)>bx).length);add("A_ahead_"+zone,A.filter(p=>X(p)>bx+1).length);
 add("rest_"+zone,A.filter(p=>X(p)<0).length);
 if(gkD)add("gk_"+zone,52.5-X(gkD));
 inc('zt');if(bx>30)inc('z30');else if(bx>17.5)inc('z17');else if(bx<-17.5)inc('zown');if(bx>30){add("box_A",A.filter(p=>X(p)>36&&Math.abs(p[2])<20.2).length);add("box_D",E.filter(p=>X(p)>36&&Math.abs(p[2])<20.2).length)}
 {const cy=mean(ey),by=f.b[1];C.sxy=(C.sxy||0)+cy*by;C.sxx=(C.sxx||0)+by*by}{const cy=mean(ay),by=f.b[1];C.axy=(C.axy||0)+cy*by}
 // marking distance: each attacker's nearest defender
 for(const a of A){let m=1e9;for(const e of E)m=Math.min(m,Math.hypot(a[1]-e[1],a[2]-e[2]));add("sep_"+zone,m);if(a.v>5&&a.v<11&&a.vx*s>4)inc("fwdrun")}inc("runf");
 add("moving_A",A.filter(a=>a.v>2&&a.v<11).length);add("moving_D",E.filter(a=>a.v>2&&a.v<11).length);
 add("bt5",[...A,...E].filter(p=>Math.hypot(p[1]-f.b[0],p[2]-f.b[1])<8).length);
},done(){const o={};const mins=n/600;o.mins=mins;o.play=play/n;o.km_out=dist.a/1000/20/mins*90;o.hsr_m=dist.h/20/mins*90;o.spr_m=dist.s/20/mins*90;o.sprints_team=C.sprints/2/mins*90;for(const k of["stand","walk","jog","run","hsr","sprint"])o["%"+k]=C[k]/C.sp_n*100;o.passes=C.passes/mins*90;o.longshare=C.longp/C.passes*100;o.own2final=C.ownhalf_to_final/C.ownhalf_poss*100;o.poss_n=M.poss_s.length/mins*90;o.shiftD=C.sxy/C.sxx;o.shiftA=C.axy/C.sxx;o.fwdruns=C.fwdrun/C.runf;
 o['z%box']=C.z30/C.zt*100;o['z%edge']=C.z17/C.zt*100;o['z%own']=C.zown/C.zt*100;for(const k in M){o[k]=mean(M[k]);if(["press","press_final","pass_len","hold","poss_s","poss_pass","turn","acc","flight","ballv","carr_v"].includes(k)){o[k+"_p10"]=q(M[k],.1);o[k+"_p50"]=q(M[k],.5);o[k+"_p90"]=q(M[k],.9)}}return o}}}
