/* The top of the page: three places, each one letter standing in a landscape typed in the font.
   Y is the ghost forest at Brownsville, T the canopy crane at San Lorenzo, i the lighthouse at Woods Hole.
   Everything sits on one character grid: a cell is one wide and two tall. Time is counted in ticks of 260 ms. Water and
   instruments move once a tick; animals and machinery glide between them. */
const INK='#15110d',CREAM='#fff1d6',ORANGE='#ff6a13',YELLOW='#ffc21a',BLUE='#2036e6',PINK='#ffa6cf',GREEN='#00583f',RED='#de2a14';
const h1=n=>{n=Math.sin(n*91.7+3.1)*43758.5453;return n-Math.floor(n)};
const FONT='"Field Mono"',ROWS=22.5;
const density=()=>Math.min(devicePixelRatio||1,4);
/* pinching only enlarges a picture that is already made. So while the page is zoomed in, the part of a canvas that is on the
   glass, and a little around it, is drawn again on a second canvas laid over it, at the screen's own pixels. of is what draws
   the picture: of.u is the width of its cell, and of.loupe is given the second canvas and how it is enlarged and moved */
const makeLoupe=(cv,of)=>{const el=document.createElement('canvas'),vv=window.visualViewport;let wait=0;el.style.cssText='position:absolute;inset:auto;pointer-events:none;display:none';el.setAttribute('aria-hidden','true');cv.after(el);
  const look=()=>{const z=vv?vv.scale:1,b=cv.getBoundingClientRect(),d=cv.width/b.width,part=(at,span,from,all)=>{const m=span*.2;return[Math.max(0,at-from-m),Math.min(all,at-from+span+m)]};
    const[x,x1]=z>1.05?part(vv.offsetLeft,vv.width,b.left,b.width):[0,0],[y,y1]=z>1.05?part(vv.offsetTop,vv.height,b.top,b.height):[0,0];
    if(!(x1>x&&y1>y)){if(el.width>1){el.style.display='none';el.width=el.height=1;of.loupe(null)}return}
    /* whole pixels to a cell, as in the picture under it, so the two line up and no seams show */
    const want=Math.min((devicePixelRatio||1)*z/d,Math.sqrt(12e6/((x1-x)*(y1-y)))/d),k=Math.max(of.u,Math.ceil(want*of.u))/of.u,X=Math.floor(x*d*k),Y=Math.floor(y*d*k);
    el.width=Math.ceil(x1*d*k)-X;el.height=Math.ceil(y1*d*k)-Y;Object.assign(el.style,{display:'block',left:X/k/d+'px',top:Y/k/d+'px',width:el.width/k/d+'px',height:el.height/k/d+'px'});of.loupe({c:el.getContext('2d'),k,X,Y,w:el.width,h:el.height})};
  const soon=()=>{clearTimeout(wait);wait=setTimeout(look,140)};if(vv){vv.addEventListener('resize',soon);vv.addEventListener('scroll',soon);addEventListener('scroll',soon,{passive:true})}
  return look};
function makeWorld(root){const cv=root.querySelector('canvas'),own=cv.getContext('2d');let c=own,near=null,t0=0,u,cols,rows,W,H,dpr,cut={},make,hits=[];
  const fit=()=>{cut={};dpr=root.density||density();W=root.clientWidth;H=root.clientHeight;cv.width=W*dpr;cv.height=H*dpr;const n=Math.max(72,Math.ceil(ROWS*2*W/H));u=Math.ceil(W*dpr/n);cols=n;rows=Math.ceil(H*dpr/(2*u))};
  /* the title spans the picture, unless that is so shallow that it would crowd out what is under it */
  const size=()=>Math.min(Math.floor(cols/10),Math.max(6,Math.floor(rows*.43))),big=w=>Math.min(size(),w/10);
  const put=(ch,x,y,ink,w=500,s=1,dy=0)=>{c.fillStyle=ink;c.font=`${w} ${s*u/.61}px ${FONT}`;c.fillText(ch,x*u,(y*2+s*1.92/1.22*1)*u+dy)};           // top left cell x,y; s cells wide
  const api={get cols(){return cols},get rows(){return rows},get size(){return size()},get card(){return root.card},
    sky:f=>{for(let y=0;y<rows;y++){const[a,b,k]=f(y);c.fillStyle=a;c.fillRect(0,y*2*u,W*dpr+u,2*u);const s=' ░▒▓'[k]||' ';if(k)for(let x=0;x<=cols;x++)put(s,x,y,b)}},
    put,
    /* a letter standing on a given row, centred on a column */
    letter:(ch,x,foot,s,ink,w=700)=>{if((ch===make.letter||ch==='ı')&&s>5)hits.push([x-s*.46,foot-s*.64,x+s*.46,foot]);c.fillStyle=ink;c.font=`${w} ${s*u/.61}px ${FONT}`;c.fillText(ch,(x-s/2)*u,foot*2*u)},
    text:(t,x,y,s,ink,w=500,it)=>{c.fillStyle=ink;c.font=`${it?'italic ':''}${w} ${s*u/.61}px ${FONT}`;c.fillText(t,x*u,y*2*u)},
    rect:(x,y,w,h,ink)=>{c.fillStyle=ink;c.fillRect(Math.round(x*u),Math.round(y*2*u),Math.round(w*u),Math.round(h*2*u))},
    get ctx(){return c},get u(){return u},get w(){return W*dpr/u},
    /* open water: one ~ here and there, bigger as it comes nearer */
    sea:(y0,t,y1=rows+1)=>{for(let d=0,y=y0+.95;y<y1;d++,y+=1.15+.05*d){const z=1.35+.13*Math.min(d,7),gap=11+3*h1(d*2.3),n=Math.ceil(cols/gap)+2,W=n*gap;for(let i=0;i<n;i++){const x=(((i+h1(d*5.7+i*.9)*.55)*gap+(d%2?1:-1)*Math.floor(t/2)*.25)%W+W)%W-gap/2;api.letter('~',x,y,z,h1(i*3.1+d*7.7)>.72?CREAM:'#72a2ff')}}},
    /* ground is typed: every shape is worked out once per window size as rows of █ ▀ ▄, then set as text.
       a layer is [ink, shape, character?]; a shape is either a test of (column, half row) or something that draws */
    blocks:(key,layers)=>{if(!cut[key]){const k=6,o=document.createElement('canvas');o.width=(cols+1)*k;o.height=(rows+1)*2*k;const q=o.getContext('2d',{willReadFrequently:true});cut[key]=layers.map(([,f,ch])=>{let on=f;if(f.length===1){q.setTransform(1,0,0,1,0,0);q.clearRect(0,0,o.width,o.height);q.scale(k,k);q.save();f(q);q.restore();const d=q.getImageData(0,0,o.width,o.height).data;on=(x,y)=>d[((y*2*k+3)*o.width+x*k+3)*4+3]>127}
      const out=[];for(let y=0;y<=rows;y++){let str='',from=-1;for(let x=0;x<=cols;x++){const v=(on(x,y)?1:0)+(on(x,y+.5)?2:0),c=ch?(v===3?ch:' '):' ▀▄█'[v];if(c!==' '&&from<0)from=x;if(from>=0)str+=c}str=str.trimEnd();if(str)out.push([from,y,str])}return out})}
      layers.forEach(([ink,,ch],i)=>cut[key][i].forEach(([x,y,str])=>{put(str,x,y,ink);if(!ch)put(str,x,y,ink)}))},
    /* a small readout; returns a function that types into it */
    panel:(x,y,W,H,b,ink)=>{const say=(q,r,s,k,w=500,it)=>[...s].forEach((ch,i)=>{if(ch!==' ')it?api.text(ch,x+q+i,y+r+.76,1,k,w,true):put(ch,x+q+i,y+r,k,w)});api.rect(x,y+.25,W+2,H-.5,INK);for(let r=0;r<H;r++)say(0,r,r===0?b[0]+b[1].repeat(W)+b[2]:r===H-1?b[4]+b[1].repeat(W)+b[5]:b[3]+' '.repeat(W)+b[3],ink);return say},
    get titleAt(){const w=W*dpr/u,s=big(w);return[(w-s*10)/2,s]},
    title:(ink,str='Field Mono')=>{const w=W*dpr/u,s=big(w),x=(w-s*10)/2;api.letterRow(str,x,s,ink)},letterRow:(t,x,s,ink)=>{[...t].forEach((ch,i)=>{c.fillStyle=ink;c.font=`500 ${s*u/.61}px ${FONT}`;c.fillText(ch,(x+i*s)*u,(s*.72*2)*u)})}};
  const draw=t=>{t0=t;hits=[];make(api,t);if(near){c=near.c;c.setTransform(near.k,0,0,near.k,-near.X,-near.Y);make(api,t);c=own}};
  fit();return{fit,show:m=>{make=m},draw,get u(){return u},get near(){return !!near},loupe:n=>{near=n;if(n)draw(t0)},
    /* is this point, in page pixels from the canvas's corner, on the big letter? */
    over:(px,py)=>{const x=px*dpr/u,y=py*dpr/u/2;return hits.some(([a,b,d,e])=>x>a&&x<d&&y>b&&y<e)}}}
const WORLDS={};
const MOSS='#1f8a5b',SILVER='#dcdfe3',STRAW='#ffdf8a';
/* Y: the ghost forest at Brownsville, from the pines looking out over the marsh to the water. Every letter stands flat and
   faces us; the bands of the marsh run off at a slant, half a cell down for every four across */
const LIME='#b9cf3a',TAN='#c9772b';
WORLDS.Y=(g,t)=>{const{cols:C,rows:R}=g,top=.72*g.size,Hy=Math.max(9.5,top+4),far=x=>Math.max(Hy,9.5+.125*x),k=.125,E=[11.5,13,16.5,18.5],line=(e,x)=>e+k*x;
  const hz=Math.floor(Hy);g.sky(y=>[PINK,'#ff8a5c',y>hz?0:Math.max(0,y-hz+3)]);const sx=C*.56;
  g.letter('.',sx,Hy+1.5,24,RED);
  g.rect(0,Hy,C+1,R,BLUE);
  g.sea(Hy,t);
  /* the sun on the water */
  for(let d=0;d<6;d++){const n=Math.max(1,4-(d>>1)),z=1.7,y=Hy+.95+d*.95;for(let i=0;i<n;i++)if((d*3+i*5+Math.floor(t/3))%5)g.letter('~',sx+(i-(n-1)/2)*2.3+(d%2?.6:-.3),y,z,RED)}
  const inks=[LIME,'#8a4513',TAN,MOSS];
  g.blocks('marsh',E.map((e,i)=>[inks[i],(q,y)=>y>=Math.round((i?line(e,q+.5):far(q+.5))*2)/2]));
  const all=[],row=(e,x0,step,f)=>{for(let i=0;i<30;i++){const x=x0+i*step,y=line(e,x);if(x<C+5&&y<R+6)all.push([y,()=>f(x,y,i)])}};
  /* cordgrass, running out to the horizon */
  for(let i=0;i<40;i++){const x=.8+i*2.9,y=far(x)+1;if(x<C+2&&y<R&&y<line(E[1],x)-.7)g.letter('w',x,y,1.9,GREEN)}
  row(12.9,1.4,3.6,(x,y)=>g.letter('w',x,y,3.2,GREEN));
  /* the dead trees are all the same letter, but no two the same size or weight, and the italics are the ones leaning */
  [[4,15.9,11,700],[13.5,14.4,6,500],[20.5,15.9,8.6,600,1],[33,15.5,12,700],[42.3,14.3,5.6,400],[49,15.6,8.2,600],[60.5,14.9,10.4,700,1],[69,14.3,6.4,500]].forEach(([X,e,s,w,it])=>{const x=X*C/72,y=line(e,x);all.push([y,()=>g.text('Y',x-s/2,y,s,SILVER,w,it)])});
  row(18.1,1,3.4,(x,y,i)=>g.letter('lflfl'[i%5],x+((Math.floor(t/3)+i)%5?0:.25),y,4.4,STRAW,600));
  row(21.9,4,8.5,(x,y)=>g.letter('A',x,y,7.4,GREEN));
  all.sort((p,q)=>p[0]-q[0]).forEach(p=>p[1]());
  /* geese a long way off: one skein, small against the sky, a quarter of a cell at a time */
  const mid=(top+Hy)/2+.1,z=2,lead=(t/8+C*.36)%(C+24);
  for(let i=0;i<7;i++){const a=Math.ceil(i/2),d=i%2?1:-1;g.letter('v',lead-a*2.3-(d>0?.5:0),mid+.434*z/2+d*(.22+a*.34),z,INK)}
  /* the readout: how salty the ground is, what that does to a root, and the tide in line characters */
  const W=22,n=4,H=5+n,px=Math.floor(g.w)-W-3,py=Math.floor(top)+1.2,K='#8fd3a8',say=g.panel(px,py,W,H,'╭─╮│╰╯',K),T=Math.floor(t),tide=v=>.62*Math.sin(v*.05)+.07*Math.sin(v*.1+1),h=tide(T),S=23.4+2.1*h;
  say(2,1,'●',RED,700);say(4,1,'Pinus taeda',CREAM,500,1);say(2,2,S.toFixed(1)+' ppt',PINK,700);say(W-10,2,'Ψ −'+(S*.0688).toFixed(1)+' MPa',YELLOW,700);
  say(0,3,'├'+'─'.repeat(W)+'┤',K);g.rect(px+2,py+3.1,6,.8,INK);say(2,3,' tide',K);const lab=(h<0?'−':'+')+Math.abs(h).toFixed(2)+'m '+(tide(T+1)>h?'↑':'↓');g.rect(px+W-lab.length-1,py+3.1,lab.length+1,.8,INK);say(W-lab.length,3,lab,CREAM,700);
  const lev=i=>Math.round((1-(tide(T-(W-3-i)*5)+.72)/1.44)*(n-1)),ink='#72a2ff';
  for(let i=0;i<W-2;i++){const a=lev(i-1),b=lev(i),q=2+i;if(i===W-3)say(q,4+a,'●',CREAM,700);else if(a===b)say(q,4+b,'─',ink,700);else{say(q,4+a,b>a?'╮':'╯',ink,700);say(q,4+b,b>a?'╰':'╭',ink,700);for(let r=Math.min(a,b)+1;r<Math.max(a,b);r++)say(q,4+r,'│',ink,700)}}
  g.title(INK)};
Object.assign(WORLDS.Y,{letter:'Y',sky:PINK,says:'A ghost forest. Dead trees made of the letter Y stand in a salt marsh between pines and blue water, with a readout of the salt and the tide.'});
/* a leaf from each tree, in half blocks. g: blade, v: veins */
const LEAF=[[{g:MOSS,v:LIME},['..ggggg..','.gggvggg.','gvggvggvg','ggvgvgvgg','gggvvvggg','.gvgvgvg.','..gvvvg..','...gvg...','....v....','....v....']],
  [{g:MOSS,v:LIME},['....g....','....g....','...gvg...','..ggvgg..','..ggvgg..','..ggvgg..','..ggvgg..','...gvg...','....v....','....v....']],
  [{g:MOSS,v:LIME},['....g....','...ggg...','.gg.v.gg.','..ggvgg..','....v....','ggg.v.ggg','.gggvggg.','....v....','.ggvvvgg.','....v....']],
  [{g:TAN,v:STRAW},['....g....','...gvg...','..ggvgg..','..vgvgv..','..gvvvg..','..vgvgv..','..gvvvg..','..ggvgg..','...gvg...','....v....']]];
/* how much leaf there is at each height in the canopy (per metre), and how much hangs overhead at height h */
const lad=h=>.42*Math.exp(-(((h-24)/5.5)**2))+.12*Math.exp(-(((h-7)/4)**2)),above=h=>{let L=0;for(let z=Math.max(0,h)+.5;z<45;z++)L+=lad(z);return L};
/* what a leaf is doing with that much forest above it. Light falls off as Beer's law, photosynthesis follows a light curve
   whose ceiling drops in the shade, and the stomata open in step with it (Medlyn's model). top: the species' ceiling in sun */
const leaf=(L,sun,top)=>{const Q=1750*sun*Math.exp(-.62*L);top*=Math.exp(-.24*L);const q=.8,f=.055*Q,s=f+top,G=(s-Math.sqrt(s*s-4*q*f*top))/(2*q),A=Math.max(.05,G-.06*top),D=1.9-.18*L;return{A,gsw:.015+1.6*(1+3.4/Math.sqrt(D))*A/400,Q}};
/* the round: four trees measured from this crane. out: how far along the arm; h: metres above the ground; top: ceiling in sun */
const ROUND=[['Terminalia amazonia',.86,28,16],['Guatteria dumetorum',.45,13,12],['Tapirira guianensis',.89,20,14],['Vochysia ferruginea',.62,24,18]],STAY=40,LEG=12,LAP=STAY+3*LEG,TOP=38;
const ride=T=>{const i=Math.floor(T/LAP),u=T-i*LAP,a=ROUND[i],b=ROUND[(i+1)%ROUND.length],m=v=>Math.max(0,Math.min(1,v)),up=m((u-STAY)/LEG),go=m((u-STAY-LEG)/LEG),dn=m((u-STAY-2*LEG)/LEG),h=dn?TOP+(b[2]-TOP)*dn:a[2]+(TOP-a[2])*up;
  const at=go>.5?b:a,L=above(h),now=leaf(L,.97+.06*h1(Math.floor(T/3)*1.37),at[3]),end=leaf(above(a[2]),1,a[3]);
  /* the chamber shuts on a leaf, the readings climb and settle, and it opens again to leave */
  const p=u-3,A=u<STAY?(p<0?0:now.A*(1-Math.exp(-p/5))):end.A*Math.exp(-(u-STAY)/1.6),gsw=u<STAY?(p<0?0:now.gsw*(.55+.45*(1-Math.exp(-p/9)))*(1-Math.exp(-p/1.5))):end.gsw*Math.exp(-(u-STAY)/2);
  return{name:at[0],out:a[1]+(b[1]-a[1])*go,h,A,gsw,Q:now.Q,Ci:gsw>.02?400-1.6*A/gsw:400,shut:u<STAY&&p>=0}};
/* the instrument, all of it typed: double and single frames, joints where they meet, block-character bars, braille traces */
const PANEL='#15110d';
const meter=(g,t,T,x,y,n)=>{const s=ride(T),W=26,S=9,H=12+n,leafy=LEAF[ROUND.findIndex(o=>o[0]===s.name)],say=(q,r,str,ink,w=500)=>[...str].forEach((c,i)=>c!==' '&&g.put(c,x+q+i,y+r,ink,w)),LINE=ORANGE,bar=(l,m,r)=>l+m+r;
  g.rect(x,y+.25,W+S+3,H-.5,PANEL);
  const end='│'+' '.repeat(S)+'║',cut='┤'+' '.repeat(S)+'║',cells=c=>[8,8,8].map(k=>'─'.repeat(k)).join(c);
  for(let r=0;r<H;r++)say(0,r,r===0?'╔'+'═'.repeat(W)+'╤'+'═'.repeat(S)+'╗':r===H-1?'╚'+'═'.repeat(W)+'╧'+'═'.repeat(S)+'╝':r===2?'╟'+'─'.repeat(W)+cut:r===6?'╟'+cells('┬')+'┼'+'─'.repeat(S)+'╢':r===10?'╟'+cells('┴')+cut:r>6&&r<10?'║'+' '.repeat(8)+'│'+' '.repeat(8)+'│'+' '.repeat(8)+end:'║'+' '.repeat(W)+end,LINE);
  say(2,1,s.shut?'●':'▸',s.shut?RED:CREAM);g.text(s.name,x+4,y+1.76,1,CREAM,500,true);
  g.text(s.A.toFixed(1).padStart(4),x+1,y+5.32,3,YELLOW,600);say(14,4,'A',YELLOW,700);say(14,5,'µmol m⁻² s⁻¹',YELLOW);
  [['gsw',s.gsw.toFixed(2),PINK,s.gsw/.25],['Ci',s.Ci.toFixed(0),CREAM,s.Ci/450],['Q',s.Q.toFixed(0),YELLOW,s.Q/1800]].forEach(([a,b,k,f],i)=>{const v=Math.round(Math.min(1,f)*48);say(2+i*9,7,a,k);say(2+i*9,8,b.padStart(6),k,700);say(2+i*9,9,'░'.repeat(6),k);say(2+i*9,9,'█'.repeat(v>>3)+(' ▏▎▍▌▋▊▉'[v&7]),k)});
  /* assimilation over the last twenty seconds or so, a braille dot for every other tick */
  const w=W-4,past=Math.floor(t/2)*2-t,all=ROUND.length*LAP,trace=(f,ink,fill)=>{const cell=new Map();let last=null;for(let i=0;i<w*2;i++){const v=f(ride((((T+past-(w*2-1-i)*2)%all)+all)%all)),d=Math.round((1-Math.min(1,v))*(n*4-1)),a=last===null?d:last<d?last+1:last>d?last-1:d;for(let j=Math.min(a,d);j<=(fill?n*4-1:Math.max(a,d));j++){const key=(i>>1)+','+(j>>2);cell.set(key,(cell.get(key)||0)|[[1,8],[2,16],[4,32],[64,128]][j&3][i&1])}last=d}cell.forEach((b,key)=>{const[q,r]=key.split(',').map(Number);say(4+q,11+r,String.fromCharCode(0x2800+b),ink,700)})};
  for(let r=0;r<n;r++)say(3,11+r,r===0||r===n-1?'┤':'│',LINE);say(1,11,'16',YELLOW);say(2,11+n-1,'0',YELLOW);
  trace(r=>r.A/16,YELLOW,1);
  for(let r=0;r<5;r++)for(let i=0;i<9;i++)[0,1].forEach(k=>{const v=leafy[1][r*2+k][i];if(v!=='.')say(W+2+i,1+r,'▀▄'[k],leafy[0][v])});const q=W+2,rows=H-8,me=Math.round((1-s.h/45)*rows-.5);for(let r=0;r<rows;r++){const v=Math.round(lad((1-(r+.5)/rows)*45)/.42*4*8),here=r===me;say(q,7+r,'█'.repeat(v>>3)+(v&7?' ▏▎▍▌▋▊▉'[v&7]:''),here?LIME:MOSS);if(here){say(q+4,7+r,'@',CREAM,700);say(q+5,7+r,String(Math.round(s.h)).padStart(2)+'m',LIME,700)}}};
/* T: the canopy crane at San Lorenzo. The arm holds still; the gondola, an @, runs along it and comes down behind some crowns and in front of others */
WORLDS.T=(g,t)=>{const{cols:C,rows:R}=g,n0=Math.floor(.72*g.size),px=1,py=n0+1,n=Math.max(2,Math.min(6,Math.floor(R-py-13.4)));
  const s=33,x=C-18.5,top=py+.6,foot=top+.574*s,jib=top+.075*s,arm=.39*s,T=(t+30)%(ROUND.length*LAP),r=ride(T),e=v=>v;
  g.sky(()=>[ORANGE,ORANGE,0]);
  /* a crown: a dome of half blocks, lit from the right in shade characters, on a trunk */
  const edges=(X,y,w,h,q)=>{const d=(q+.5-X)/(w/2);return Math.abs(d)>=1?null:[Math.round((y-h*Math.sqrt(1-d*d))*2)/2,Math.round((y+.5*h*(1-d*d)*.5)*2)/2,d]};
  const shade=(X,y,w,h,lit)=>{for(let q=Math.floor(X-w/2);q<X+w/2;q++){const e=edges(X,y,w,h,q);if(e)for(let v=Math.ceil(e[0]);v+1<=e[1];v++){const m=e[2]*.9-(v+.5-y)/h*.8;if(m>.5)g.put(m>.95?'▒':'░',q,v,lit)}}};
  const F=18.2,X=q=>x+q,box=()=>{const gx=e(x-r.out*arm),z=5.8,gh=.574*z,y1=R+1.5,gy=e(Math.max(jib+.75+gh,jib+(47-r.h)/47*(y1-jib)));g.rect(gx-.8,jib-.12,1.6,.4,CREAM);g.rect(gx-.1,jib,.2,gy-jib-gh+.1,CREAM);g.letter('@',gx,gy,z,CREAM,700)};
  const back=[[-15,-1.4,9,2.6],[-5.5,-2.3,8,2.6],[5,-1.6,9,2.4],[14,-2.4,8.5,2.8],[-25,-1.8,9,2.6],[-34,-1,9,2.4],[-44,-1.8,9,2.4],[-54,-1,9,2.4]];
  const near=[[-12,2,8,2.9]];
  const mid=[[-5,1.6,7.5,2.5],[7.5,1.2,8.5,2.5],[15.5,.8,8,2.4],[-21,1.2,9,2.6],[-32,1.2,9,2.6]];
  const front=[[-6.6,3.9,9.4,2.4],[0,4.1,11,2.4],[10,3.7,9,2.2],[19,3.6,9.5,2.6],[-15.5,3.7,9,2.2],[-24.5,3.9,9,2.2],[-33.6,3.6,9.5,2.4],[-43,4,9.4,2.4],[-52.2,3.7,9,2.2],[-61.5,3.9,9.6,2.4]];
  /* on a phone the picture is a little deeper, and one more row of crowns runs off its lower edge */
  const under=[[-58,6.3,9.4,2.3],[-48,6.1,9,2.3],[-38.5,6.4,9.5,2.4],[-29,6.1,9,2.2],[-20,6.3,9.4,2.4],[-10.8,6.1,9,2.2],[-1.5,6.4,9.5,2.4],[7.8,6.1,9,2.2],[16.6,6.3,9.2,2.4]];
  const lay=(l,ink,lit,floor)=>{const under=Math.round((F+floor)*2)/2;g.blocks(ink+floor,[[ink,(x,v)=>v>=under||l.some(([q,y,w,h])=>{const e=edges(X(q),F+y,w,h,x);return e&&v>=e[0]&&v<e[1]||v>=F+y&&Math.abs(x+.5-X(q))<.75})]]);l.forEach(([q,y,w,h])=>shade(X(q),F+y,w,h,lit))};
  g.letter('.',C-4,F-2.6,17,YELLOW);
  /* parrots go over in pairs, side by side, faster than anything else in the sky */
  const pz=2,py0=jib+2.6,W=C+34;[[0,0],[2.1,.35],[17,-.7],[19,-.35]].forEach(([q,y])=>g.letter('v',((C-4+q-t*.26*C/16)%W+W)%W-6,py0+y,pz,INK));
  lay(back,MOSS,LIME,-.5);
  lay(mid,GREEN,MOSS,2.5);g.letter('T',x,foot,s,RED,600);box();lay(near,GREEN,MOSS,4);lay(front,'#003d2c',MOSS,5);if(R>23)lay(under,GREEN,MOSS,9);
  meter(g,Math.floor(t),Math.floor(T),px,py,n);g.title(INK)};
Object.assign(WORLDS.T,{letter:'T',sky:ORANGE,says:'A canopy crane made of the letter T over a rainforest. Its gondola is an at sign, and a screen shows what a leaf is doing.'});
/* i: Nobska Light, Woods Hole. A white tower flashing every six seconds; the dot of the i is the lamp */
const NIGHT='#1c1a52';
const HUT=[[0,2.1],[3,2.2],[4.5,1.7],[9.5,1.8],[13.4,.9],[15,.9],[19.7,.65],[23.5,0]],SKERRY=[[0,1.1],[3.3,1],[5.5,.6],[11,.3],[12,0]];
const along=(l,x)=>{for(let i=1;i<l.length;i++)if(x<l[i][0]){const[a,b]=l[i-1],[p,q]=l[i];return b+(q-b)*(x-a)/(p-a)}return 0};
const CLIFF='M-800 520L-720 370L-628 328L-439 286L-414 229L-350 222L-310 176L-244 173L-226 122L-173 114L-151 60L-125 48L-117 13L-95 0H120L150 27L202 38L221 66L288 45L305 41L357 7L420 -2L448 -35L480 -32L498 -75L3500 -200V1600H-3500Z',
  LIT='M-439 286L-414 229L-350 222L-310 176L-244 173L-226 122L-173 114L-151 60L-125 48L-117 13L-95 0H-22L-76 32L-103 95L-136 108L-184 171L-210 194L-258 194L-283 222L-317 231L-345 262Z M-127 170L-91 118L-59 100L-24 60L-40 120L-80 165Z M151 28L206 36L223 66L288 45L304 41L357 7L420 -2L448 -35L480 -32L498 -75L1500 -200L1500 -130L525 -50L483 -7L438 15L367 25L323 63L246 82Z';
WORLDS.i=(g,t)=>{const{cols:C,rows:R,ctx:c,u}=g,[sky,rock]=[NIGHT,'#0b0a1a'],n0=.72*g.size,sec=t*.26,edge=Math.round((R-7.2)*2)/2,foot=edge-.48,s=(foot-n0-1.7)/.622,X=Math.min(g.w-31,Math.floor(g.w)-26.6-.36*s),em=s/.61,Lx=X+.002*em,Ly=foot-.692*em/2,w=Math.PI/3;
  g.sky(()=>[sky,sky,0]);
  /* stars, a few of them blinking */
  for(let i=0;i<58;i++){const x=Math.floor(h1(i*3.1)*C),y=Math.floor(n0+1.2+h1(i*7.7)*(edge-n0-3));if((i*5+Math.floor(t/5))%11&&!(Math.abs(x+.5-X)<s*.62&&y>Ly-3))g.put(i%5?'·':'+',x,y,i%5?'#a9b2ff':CREAM)}
  /* the beam */
  const P=(x,y)=>[x*u,y*2*u],poly=(ink,...p)=>{c.fillStyle=ink;c.beginPath();p.forEach(q=>c.lineTo(...P(...q)));c.fill()},sw=Math.sin(sec*w),up=1.1+1.5*(sw+1)/2,dn=3.6+2.1*(sw+1)/2;
  poly('#fff4c7',[Lx,Ly-.021*em],[-1,Math.max(n0+.7,Ly-up)],[-1,Math.min(edge+.4,Ly+dn)],[Lx,Ly+.021*em]);
  const f=Math.max(0,Math.cos(sec*w))**9,glow=.25+.75*(.5+.5*Math.cos(sec*w));
  for(let i=-2;i<=2;i++){const a=i*.465;c.save();c.globalAlpha=glow;c.translate((Lx+Math.cos(a)*.155*em)*u,(Ly*2+Math.sin(a)*.155*em)*u);c.rotate(a);c.fillStyle='#fff4c7';c.font=`700 ${.1*em*u}px ${FONT}`;c.fillText('-',-.0305*em*u,.031*em*u);c.restore()}
  /* gulls: loose, level, no two the same distance off */
  [[5,1.9,1.7],[9.5,1.5,2.1],[15,.7,2.6],[20.5,1.05,1.7],[24.5,1.3,1.3]].forEach(([x,y,z])=>{const W=C+40;g.letter('v',((x+sec*C/19+6)%W+W)%W-6,Ly+y+.3,z,rock)});
  const kx=C/72,hill=l=>(q,y)=>y<edge&&y>=edge-Math.round(along(l,(q+.5)/kx)*2)/2;g.blocks('shore',[[RED,hill(HUT)],[rock,hill(SKERRY)]]);
  g.rect(0,edge,C+1,R,BLUE);g.sea(edge,t);
  /* a sail */
  const bx=C*.145+Math.sin(sec*.34)*.6,by=edge+1.5+Math.sin(sec*1.1)*.08,z=4.6;g.letter('4',bx,by,z,CREAM);g.text('▜████▛',bx-3,by+.9,1,RED,700);
  /* the turbofish: clears the water, then goes back under where it lands. On a card it leaps in front of open sky */
  const fz=g.card?6.2:5,fx=g.card?25.6:C*.235,fw=10,fy=edge+2.7,fh=3.7,q=((sec+1.15)%11)/2.1,k=q*1.24-.12,put=(ch,x,y,ink)=>{c.fillStyle=ink;c.fillText(ch,(x-.305*fz)*u,y*u)};
  if(q<1.25){c.save();c.beginPath();c.rect(0,0,(C+1)*u,fy*2*u);c.clip();c.translate((fx+fw*k)*u,(fy-4*fh*k*(1-k))*2*u);c.rotate(Math.atan2(-8*fh*(1-2*k),fw)*.62);c.font=`700 ${fz*u}px ${FONT}`;[...'::<>'].forEach((ch,i)=>put(ch,[-.86,-.52,-.02,.5][i]*fz,.31*fz,i<2?'#72daef':YELLOW));c.restore()}
  [0,1].forEach(i=>{const a=(k-i)*1.54;if(a>0&&a<1)for(const d of[-1,1]){c.globalAlpha=1-a;g.letter('~',fx+fw*i+d*(1+2.5*a),fy+.5,1.5,CREAM);c.globalAlpha=1}});
  /* the rock, cut into half blocks like all our ground */
  const m=em/430,at=o=>{o.translate(X,(foot-.12)*2);o.scale(m,m)};g.blocks('light',[[rock,o=>{at(o);o.fill(new Path2D(CLIFF))}],[RED,o=>{at(o);o.translate(38,14);o.fill(new Path2D(LIT.split('Z M')[0]+'Z M'+LIT.split('Z M')[2]))},'░'],[RED,o=>{at(o);o.fill(new Path2D(LIT))}]]);
  /* each i is drawn without its dot, then the dot alone in the colour of the light */
  g.letter('ı',X,foot,s,CREAM);const dot=(x,y,e,wt,ink)=>{c.save();c.beginPath();c.rect((x-e)*u,(y*2-e)*u,2*e*u,(e-.585*e)*u);c.clip();c.fillStyle=ink;c.font=`${wt} ${e*u}px ${FONT}`;c.fillText('i',(x-.305*e)*u,y*2*u);c.restore()};
  dot(X,foot,em,700,f>.67&&!g.card?'#fffbe6':YELLOW);
  g.title(CREAM,'Fıeld Mono');const[tx,ts]=g.titleAt;dot(tx+ts*1.5,ts*.72,ts/.61,500,f>.67?YELLOW:RED);
  /* the readout: chart notation, and the light itself in eighth blocks */
  const W=23,px=Math.floor(g.w)-W-3,py=Math.min(8,Math.floor(n0)+3),say=g.panel(px,py,W,7,'┏━┓┃┗┛','#8f9dff');
  say(2,1,'●',f>.3?YELLOW:'#5a5890');say(4,1,'Nobska Point',CREAM);say(2,2,'41°30′57″N 70°39′18″W','#8f9dff');
  const T=Math.floor(t);for(let i=0;i<W-2;i++){const v=Math.round((.06+.94*Math.max(0,Math.cos((T-(W-3-i))*.26*w))**5)*16);if(v>8)say(2+i,3,' ▁▂▃▄▅▆▇█'[v-8],YELLOW);say(2+i,4,' ▁▂▃▄▅▆▇█'[Math.min(8,v)],YELLOW)}
  say(2,5,'Fl 6s  87ft  13M',CREAM,700)};
Object.assign(WORLDS.i,{letter:'i',sky:NIGHT,says:'A lighthouse made of the letter i at night. Its dot is the lamp, gulls cross the beam, and a turbofish jumps from the water.'});
