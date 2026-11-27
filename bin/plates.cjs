'use strict';
// Copperplate-style plates. Each terminal cell carries eight ink dots; no images,
// fonts, terminal graphics protocol, animation loop or network requests required.
const key={Rose:['course-and-assessment-design','course-design','gradebook','student-drills','train'],Peony:['gallerize','interactive-web-visuals','showstopper-design'],Cosmos:['brainstorm','prior-artsy','prompt-optimizer'],Iris:['batch-harness-design','cost-gated-fanout']};
const species=s=>Object.keys(key).find(k=>key[k].includes(s));
function plate({cols=62,rows=17,flower=null,color=true,growth=null}={}){
 cols=Math.max(12,Math.min(110,cols));const w=cols*2,h=rows*4,px=Array(w*h).fill(null),T=Math.PI*2;
 const pal={shadow:[49,91,82],green:[98,153,119],lime:[170,195,135],mist:[102,130,143],moon:[233,213,163],dew:[233,246,221],Rose:[232,108,132],Peony:[248,163,183],Iris:[175,151,224],Cosmos:[250,172,99]};
 const ink=(x,y,c)=>{x=Math.round(x);y=Math.round(y);if(x>=0&&x<w&&y>=0&&y<h)px[x+y*w]=c};
 function stroke(fn,c,steps=95){for(let j=0;j<=steps;j++){let [x,y]=fn(j/steps);ink(x,y,c)}}
 let seed=29871;function rnd(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
 function leaf(x,y,dx,dy,bend,width,c='green'){const len=Math.hypot(dx,dy),nx=-dy/len,ny=dx/len;const at=(t,off=0)=>[x+dx*t+nx*(bend*Math.sin(Math.PI*t)+off),y+dy*t+ny*(bend*Math.sin(Math.PI*t)+off)];const wid=t=>width*Math.pow(Math.sin(Math.PI*t),.82)*(1+.085*Math.sin(31*t));for(const side of [-1,1]){stroke(t=>at(t,side*wid(t)),c);for(let j=1;j<5;j++){let q=j/6;stroke(t=>at(q+.13*t,side*t*wid(q+.13*t)),side===1?'shadow':c,18)}}stroke(t=>at(t),c==='shadow'?c:'lime');}
 function fern(x,y,dx,dy,L,c){const at=t=>[x+dx*t+3*Math.sin(Math.PI*t),y+dy*t-5*Math.sin(Math.PI*t)];stroke(at,c);for(let i=1;i<13;i++){let t=i/14,[a,b]=at(t),sz=L*Math.sin(Math.PI*t)**.68;for(let s of [-1,1])leaf(a,b,s*sz+dx*.05,dy*.11-s*dx*.13,.6,Math.max(.52,sz*.095),c)}}
 for(let i=0;i<cols*.30;i++)ink(rnd()*w,rnd()*h*.52,'mist');let mx=w*.84,my=h*.16,rad=h*.095;stroke(t=>[mx+rad*Math.cos(T*t),my+rad*Math.sin(T*t)],'moon');for(let j=1;j<4;j++)stroke(t=>[mx+rad*(.84-j*.13)*Math.cos((t-.5)*Math.PI),my+rad*Math.sin((t-.5)*Math.PI)],'moon');
 for(let i=0;i<5;i++){let x=w*(i*.27-.03);fern(x,h+2,(i%2?1:-1)*w*.115,-h*(.2+.1*rnd()),6,'shadow')}
 function plant(k,x,y,r,lean){const matureRadius=r;let leaves=1,unfold=1;const phase=(a,b)=>{let v=Math.max(0,Math.min(1,(growth-a)/(b-a)));return v*v*(3-2*v)};
 if(growth!==null&&growth<1){let soil=h-2;if(growth<.22){let fall=phase(0,.19),yy=2+(soil-4)*fall;stroke(t=>[x,yy+t*2],'dew');if(fall===1)for(const side of [-1,1])ink(x+side*2,soil-1,'moon');return}let height=phase(.18,.74);y=soil+(y-soil)*height;lean*=height;leaves=phase(.32,.78);unfold=phase(.57,.94);r*=.10+.90*unfold;x+=1.6*Math.sin(phase(.57,1)*Math.PI*2)*(1-phase(.57,1))}
 const by=h*1.03,bx=x+lean,stem=t=>[bx+(x-bx)*t+2.5*Math.sin(t*Math.PI),by+(y-by)*t];stroke(stem,'green');for(const [t,s,l] of [[.22,-1,.98],[.47,1,.9],[.65,-1,.62]]){let [a,b]=stem(t);if(leaves>.02)leaf(a,b,s*matureRadius*1.48*l*leaves,-matureRadius*.98*l*Math.sqrt(leaves),s*r*.22,r*.36*l*leaves)}
 // Lobed profiles in local polar coordinates. Whorls overlap in a spiral for rose/peony;
 // cosmos has an open disk; iris has broad drooping falls and erect narrower standards.
 function petal(a,len,wide,start,tilt,c){const along=[Math.cos(a),Math.sin(a)],side=[-along[1],along[0]],f=(u,sg,b=1)=>{const shape=Math.pow(Math.sin(Math.PI*u),.64)*wide*sg*b;return [x+along[0]*(start+len*u)+side[0]*(shape+tilt*u*u),y+along[1]*(start+len*u)+side[1]*(shape+tilt*u*u)]};for(let sg of [-1,1])stroke(u=>f(u,sg),c,38);stroke(u=>f(.18+.72*u,1,.42),c,26)}
 if(k==='Cosmos'){for(let i=0;i<8;i++)petal(i*T/8-.25,r*.86,r*.23,r*.18,.7,k);for(let i=0;i<17;i++)ink(x+Math.sqrt(i/17)*r*.22*Math.cos(i*2.4),y+Math.sqrt(i/17)*r*.22*Math.sin(i*2.4),'moon')}
 else if(k==='Iris'){for(let a of [-2.08,-1.56,-1.03])petal(a,r*1.15,r*.20,0,-1,k);for(let a of [.42,1.53,2.72]){petal(a,r*.92,r*.31,0,1,k);stroke(t=>[x+Math.cos(a)*r*t*.42,y+Math.sin(a)*r*t*.42],'moon')}}
 else {const n=k==='Peony'?13:9;for(let i=0;i<n;i++){let a=i*2.4,rr=r*(.99-.50*i/n);const curve=t=>{let ang=a+(t-.5)*2.05,dist=rr*(.72+.29*Math.sin(t*Math.PI)**.7);return [x+dist*Math.cos(ang),y+.84*dist*Math.sin(ang)-.12*r*i/n]};stroke(curve,k);if(i%2===0)stroke(t=>{let [a,b]=curve(.15+.68*t);return [x+(a-x)*.90,y+(b-y)*.90]},k)}stroke(t=>[x+r*(.27-.24*t)*Math.cos(t*8),y+r*(.23-.2*t)*Math.sin(t*8)],'moon')}
 ink(x+r*.49,y-r*.56,'dew');if(growth!==null&&growth>.86&&growth<.99){let z=Math.sin((growth-.86)/.13*Math.PI)*2.9;stroke(t=>[x+r*.49+(2*t-1)*z,y-r*.56],'dew');stroke(t=>[x+r*.49,y-r*.56+(2*t-1)*z],'dew')}}
 if(flower)plant(flower,w*.48,h*.33,Math.min(h*.255,w*.21),w*.055);else {plant('Iris',w*.845,h*.51,Math.min(h*.165,w*.106),-3);plant('Peony',w*.625,h*.34,Math.min(h*.185,w*.12),3);plant('Cosmos',w*.385,h*.52,Math.min(h*.145,w*.107),2);plant('Rose',w*.165,h*.31,Math.min(h*.20,w*.124),-2);}
 fern(w*.03,h+1,w*.115,-h*.46,Math.min(w*.08,10),'green');fern(w*.98,h+1,-w*.13,-h*.43,Math.min(w*.085,11),'green');
 const mask=[[1,8],[2,16],[4,32],[64,128]],lines=[];for(let y=0;y<h;y+=4){let line='',last=null;for(let x=0;x<w;x+=2){let bits=0,pick=null,priority=-1;for(let j=0;j<4;j++)for(let i=0;i<2;i++){let c=px[(y+j)*w+x+i];if(!c)continue;bits|=mask[j][i];let rank=Object.keys(pal).indexOf(c);if(rank>priority){priority=rank;pick=c}}if(bits&&color&&last!==pick){line+=`\x1b[38;2;${pal[pick].join(';')}m`;last=pick}line+=bits?String.fromCodePoint(0x2800+bits):' '}lines.push(line+(color?'\x1b[0m':''))}return lines}
module.exports={species,plate};
