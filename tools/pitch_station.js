/* A field station that never stops, set in line, box, block, shade and braille characters. Every cell of it is one
   character of the font on one flat colour. Lines are laid down as arms (up, right, down, left: 1 light, 2 heavy,
   3 double) and the character that joins them all is looked up afterwards, so any two lines may cross.
   The figures of the tide are ordinary characters too, set large over the grid.
   The readings are invented. */
const makeStation=(()=>{
const JOINS=Object.fromEntries('0101─0202━1010│2020┃0110┌0210┍0120┎0220┏0011┐0012┑0021┒0022┓1100└1200┕2100┖2200┗1001┘1002┙2001┚2002┛1110├1210┝2110┞1120┟2120┠2210┡1220┢2220┣1011┤1012┥2011┦1021┧2021┨2012┩1022┪2022┫0111┬0112┭0211┮0212┯0121┰0122┱0221┲0222┳1101┴1102┵1201┶1202┷2101┸2102┹2201┺2202┻1111┼1112┽1211┾1212┿2111╀1121╁2121╂2112╃2211╄1122╅1221╆2212╇1222╈2122╉2221╊2222╋0303═3030║0310╒0130╓0330╔0013╕0031╖0033╗1300╘3100╙3300╚1003╛3001╜3003╝1310╞3130╟3330╠1013╡3031╢3033╣0313╤0131╥0333╦1303╧3101╨3303╩1313╪3131╫3333╬0001╴1000╵0100╶0010╷0002╸2000╹0200╺0020╻0201╼1020╽0102╾2010╿'.match(/\d{4}./g).map(s=>[s.slice(0,4),s[4]]));
const ROUND={'┌':'╭','┐':'╮','┘':'╯','└':'╰'},NAVY='#1c1a52',HEAT=[INK,NAVY,BLUE,RED,ORANGE,YELLOW,CREAM];
return cv=>{const c=cv.getContext('2d'),TAU=Math.PI*2;let u,C,R,dpr,left,wide,now,arms,box={},t=0,large=[],own,near=null;
  /* ---- the grid */
  const fit=()=>{const W=cv.parentNode.clientWidth;dpr=density();let w=Math.max(9.5,Math.min(W/104,innerHeight*.98/64));wide=W/w>=84;if(!wide)w=W/56;
      const size=Math.floor(w*dpr);if(size===u&&cv.width===W*dpr)return;u=size;C=Math.floor(W*dpr/u);left=(W*dpr-C*u)>>1;
      const side=!wide?C>>1:C<96?28:C<120?30:34,l=C-side,rad=Math.min(34,Math.floor(l*.44));
      box=wide?{song:[0,0,l,16],radar:[0,16,rad,16],tide:[rad,16,l-rad,16],rings:[l,0,side,21],birds:[l,21,side,11]}:{song:[0,0,C,14],tide:[0,14,l,16],radar:[0,30,l,16],rings:[l,14,side,21],birds:[l,35,side,11]};R=wide?32:46;
      cv.width=W*dpr;cv.height=R*2*u;cv.style.height=R*2*u/dpr+'px';own=surface({c,k:1,X:0,Y:0,w:cv.width,h:cv.height});now=Array.from({length:C*R},()=>[' ',INK,INK,500])},
    put=(x,y,ch,fg,bg,w=500)=>{if(x<0||y<0||x>=C||y>=R)return;const k=now[y*C+x];k[0]=ch;k[1]=fg;if(bg)k[2]=bg;k[3]=w},
    say=(x,y,s,fg,bg,w)=>[...s].forEach((ch,i)=>put(x+i,y,ch,fg,bg,w)),
    arm=(x,y,a,fg,round)=>{const i=y*C+x,k=arms.get(i)||[0,0,0,0,fg,round];a.forEach((v,j)=>k[j]=Math.max(k[j],v));k[4]=fg;k[5]=round;arms.set(i,k)},
    across=(x,y,x2,w,fg)=>{for(let q=x;q<=x2;q++)arm(q,y,[0,q<x2?w:0,0,q>x?w:0],fg)},down=(x,y,y2,w,fg)=>{for(let q=y;q<=y2;q++)arm(x,q,[q>y?w:0,0,q<y2?w:0,0],fg)},
    join=()=>{for(const[i,k]of arms){let ch=JOINS[k.slice(0,4).join('')]||'┼';if(k[5])ch=ROUND[ch]||ch;now[i][0]=ch;now[i][1]=k[4];now[i][3]=500}arms.clear()},
    frame=([x,y,w,h],k,fg,bg,name,round)=>{for(let r=0;r<h;r++)for(let q=0;q<w;q++)put(x+q,y+r,' ',fg,bg);const X=x+w-1,Y=y+h-1;across(x,y,X,k,fg);across(x,Y,X,k,fg);down(x,y,Y,k,fg);down(X,y,Y,k,fg);if(round)for(const q of[[x,y],[X,y],[x,Y],[X,Y]])arms.get(q[1]*C+q[0])[5]=1;join();say(x+2,y,' '+name+' ',fg,bg,700)};
  arms=new Map();

  /* ---- what the microphone hears. Column n is one step of time; every bird has its own shape of sound */
  const CY=128,bell=(x,m,s)=>Math.exp(-(((x-m)/s)**2)),CALLS=[['clapper rail',8,36,1.1,5.6],['horned owl',46,64,0,1],['oystercatcher',74,97,2,7.4],['dunlin',106,119,2.6,5.4]];
  const heard=(n,f)=>{const k=Math.floor(n/CY),m=((n%CY)+CY)%CY,a=(i)=>.72+.35*h1(k*7+i);let v=.09+.13*h1(n*1.7+f*31)+(.34+.22*Math.sin(n*.09)*Math.sin(n*.031))*Math.exp(-f*1.5);
      if(m>=8&&m<=36&&(m-8)%3<1.5){const e=Math.min(1,(m-6)/7,(39-m)/9)*a(1)*((m-8)%3?.6:1);v+=e*(.95*bell(f,2.1,.75)+.75*bell(f,4.2,.8)+.3*bell(f,6.4,.8))}
      if(m>=46&&m<=64&&![49,50,55,56,60,61].includes(m))v+=a(2)*1.05*bell(f,.45,.3);
      if(m>=74&&m<=97&&(m-74)%6<5){const q=(m-74)%6,g=2.7+1.1*Math.sin((q+.5)/5*Math.PI);v+=a(3)*(1.05*bell(f,g,.42)+.55*bell(f,g*1.85,.5))}
      if(m>=106&&m<=119){const g=4.9-(m-106)*.14;v+=a(4)*(m%2?.95:.5)*bell(f,g,.65)}
      return Math.min(1,v)};
  const song=()=>{const b=box.song,[x,y,w,h]=b,iw=w-2,ih=h-2,hz=r=>8*((ih-r-.5)/ih)**1.45,at=f=>y+1+Math.max(0,Math.min(ih-1,Math.round(ih-.5-ih*(f/8)**(1/1.45))));frame(b,2,ORANGE,INK,'sound');
      for(let q=0;q<iw;q++)for(let r=0;r<ih;r++){const p=heard(t-(iw-1-q),hz(r))*(HEAT.length-1.01),i=Math.floor(p),s=Math.floor((p-i)*4);put(x+1+q,y+1+r,' ░▒▓'[s],HEAT[i+1],HEAT[i])}
      for(const f of[1,2,4,6]){arm(x,at(f),[2,1,2,0],ORANGE);put(x+1,at(f),String(f),CREAM,INK,700)}put(x+2,at(6),'k',CREAM,INK,700);join();
      const first=Math.floor((t-iw)/CY);for(let k=first;k<=first+2;k++)for(const[name,m0,m1,lo,hi]of CALLS){const a=x+iw-(t-k*CY-m0)-1,z=x+iw-(t-k*CY-m1)+1,Y0=at(hi)-(hi<2?1:0),Y1=at(lo);if(z>x+iw||z<x+4)continue;const X0=Math.max(a,x+3);
        for(let q=X0;q<=z;q++)for(const r of[Y0,Y1]){const cell=[0,q<z?1:0,0,q>X0||a<X0?1:0];arm(q,r,cell,CREAM,1)}for(const q of a>=X0?[a,z]:[z])for(let r=Y0;r<=Y1;r++)arm(q,r,[r>Y0?1:0,0,r<Y1?1:0,0],CREAM,1);for(const i of arms.keys())if(now[i][2]===INK)now[i][2]=NAVY;join();
        const label=' '+name+' ';if(z-X0>label.length)say(Math.max(X0+1,a+2),Y0,label,INK,CREAM,700)}
      const d=new Date(),two=v=>String(v).padStart(2,'0'),s=` ${two(d.getHours())}:${two(d.getMinutes())}:${two(d.getSeconds())} `;say(x+w-s.length-2,y,s,ORANGE,INK,700);put(x+w-s.length-4,y,'●',t%10<6?RED:INK,INK,700);put(x+w-s.length-5,y,' ',INK);put(x+w-s.length-3,y,' ',INK)};
  /* how many of each has gone by, and which was the last */
  const tally=i=>Math.floor((t-CALLS[i][2]+CY)/CY),since=i=>((t-CALLS[i][2])%CY+CY)%CY;

  /* ---- a shorebird radar in braille, eight dots to the cell */
  const radar=()=>{const b=box.radar,[x,y,w,h]=b,ih=h-2,iw=w-2,LEAF='#7fc79b',DARK='#003d2c';frame(b,1,LEAF,GREEN,'radar',1);
      const dots=new Map(),W=iw*2,H=ih*4,cx=W/2-.5,cy=H/2-.5,rr=Math.min(W,H)/2-1,dot=(X,Y,k)=>{X=Math.round(X);Y=Math.round(Y);if(X<0||Y<0||X>=W||Y>=H)return;const i=(Y>>2)*iw+(X>>1),o=dots.get(i)||[0,0];o[0]|=[1,2,4,64,8,16,32,128][(Y&3)+(X&1)*4];o[1]=Math.max(o[1],k);dots.set(i,o)};
      const hand=(t*.075)%TAU,lag=(X,Y)=>((hand-Math.atan2(X-cx,cy-Y))%TAU+TAU)%TAU;
      for(let q=0;q<iw;q++)for(let r=0;r<ih;r++){const X=q*2+.5,Y=r*4+1.5,l=lag(X,Y);if(Math.hypot(X-cx,Y-cy)>rr+.4)continue;put(x+1+q,y+1+r,l<.28?'▓':l<.75?'▒':l<1.5?'░':' ',MOSS,l<1.5?GREEN:GREEN)}
      for(const k of[1/3,2/3,1])for(let a=0;a<TAU;a+=.5/(rr*k))dot(cx+rr*k*Math.sin(a),cy-rr*k*Math.cos(a),1);
      for(let d=0;d<rr;d+=.5)dot(cx+d*Math.sin(hand),cy-d*Math.cos(hand),2);
      for(const[i,[bits,k]]of dots){const q=i%iw,r=Math.floor(i/iw),l=lag(q*2+.5,r*4+1.5);put(x+1+q,y+1+r,String.fromCharCode(0x2800+bits),k>1?CREAM:LEAF,l<.75&&k<2?MOSS:GREEN,700)}
      const s=t*.0042,bird=(px,py)=>{const X=cx+px*rr,Y=cy-py*rr;if(Math.hypot(px,py)>.97)return;const l=lag(X,Y),q=Math.round((X-.5)/2),r=Math.round((Y-1.5)/4);put(x+1+q,y+1+r,'v',l<2.2?YELLOW:l<4.4?LIME:LEAF,GREEN,700)};
      const go=(s%2.8)-1.4;for(let i=0;i<7;i++){const a=Math.ceil(i/2),d=i%2?1:-1;bird(go-a*.17,.42-go*.3+d*a*.15)}const g2=1.4-((s*.7+1.1)%2.8);for(let i=0;i<3;i++)bird(g2+i*.2,-.52+g2*.25-i*.13);
      const mid=x+1+Math.floor(iw/2);say(mid-1,y,' N ',LEAF,GREEN,700);say(mid-1,y+h-1,' S ',LEAF,GREEN,700);if(w>32)say(x+w-7,y+h-1,' 6km ',LEAF,GREEN,500)};

  /* ---- the tide: figures for the reading, eighths of a block for the water */
  const level=v=>.5+.36*Math.sin(v*.082)+.09*Math.sin(v*.164+1),tide=()=>{const b=box.tide,[x,y,w,h]=b,iw=w-2,ih=h-2,T=Math.floor(t/4),nowAt=Math.floor(iw*.68),chart=ih-6;frame(b,1,INK,PINK,'tide');
      const val=(level(T)-.5)*1.7,str=(val<0?'−':'+')+Math.abs(val).toFixed(2),n=Math.min(6.6,(w-8)/5),size=n/.61;
      large.push({id:'tide',at:[x+1,y+1,iw,5],sig:str,set:[...str].map((ch,i)=>({ch,x:x+1.6+i*n,y:(y+6)*2-.4,size,fg:INK,w:500}))});say(Math.ceil(x+2+5*n),y+5,level(T+1)>level(T)?'m ↑':'m ↓',INK,PINK,700);
      const base=y+h-2,deep=[' ',' ','░','▒','▓','█','█','█','█','█','█'];
      for(let j=0;j<iw;j++){const v=level(T+j-nowAt)*(chart-.6)*8+2,full=Math.floor(v/8),part=Math.floor(v%8),X=x+1+j,late=j>nowAt;for(let r=0;r<full;r++)late?put(X,base-r,'▒',BLUE,PINK):put(X,base-r,deep[full-r],NAVY,BLUE);if(part)put(X,base-full,' ▁▂▃▄▅▆▇'[part],late?'#8f6edb':BLUE,PINK);
        const my=base-Math.round((chart-.6)*.5);if((T+j)%2&&now[my*C+X][0]===' ')put(X,my,'╌',now[my*C+X][2]===BLUE?PINK:INK)}
      for(let j=0;j<iw;j++)if((((T+j-nowAt)%12)+12)%12===0)arm(x+1+j,y+h-1,[2,1,0,1],INK);const X=x+1+nowAt;down(X,y+7,y+h-1,2,INK);arm(X,y+h-1,[2,1,0,1],INK);join();const top=base-Math.floor((level(T)*(chart-.6)*8+2)/8);for(let r=top;r<=base;r++)now[r*C+X][1]=CREAM;put(X,top,'◆',RED,undefined,700)};

  /* ---- a pine at the edge of the marsh, 2003 to 2026: its rings out to the bark, and under each ring how wide it is and
     its carbon-13. Salt narrows the rings, and as the needles close against it the carbon turns heavier.
     HEAVY is in parts per thousand below the standard, shown as a percentage */
  const WIDE=[4.4,2.2,1.9,2.6,2.3,2.7,2.9,2.1,1.8,2.2,1.7,1.9,2,1.5,1.7,1.6,1.3,1.4,1.2,1.1,1.1,1,.9,.8],
    HEAVY=[27.1,25.6,25.4,26,25.8,26.2,26.4,25.7,25.2,25.5,24.9,25.1,25.3,24.6,24.9,24.7,24.2,24.4,24,23.8,23.9,23.5,23.2,22.9];
  function rings(){const b=box.rings,[x,y,w,h]=b,iw=w-2,ih=h-2,N=WIDE.length,LATE='#b23a00',wood=ih>16?8:6,bars=ih>16?4:3,line=ih-wood-bars-1,k=(iw-2)/WIDE.reduce((a,v)=>a+v);
      const ends=[];WIDE.reduce((a,v,i)=>ends[i]=a+v*k,0);const ring=q=>{const i=ends.findIndex(e=>q<e);return i<0?N:i},mids=ends.map((e,i)=>e-WIDE[i]*k/2);frame(b,1,CREAM,BLUE,'tree rings');
      for(let r=0;r<wood;r++)for(let q=0;q<iw;q++){const bow=(2*r+1-wood)**2/70,a=q+bow,i=ring(a),j=ring(a+1),X=x+1+q,Y=y+1+r,wd=WIDE[i]*k;
        if(i===N){if(a<ends[N-1]+1.6)put(X,Y,'▓',INK,LATE)}
        else if(j-i>1)put(X,Y,'║',LATE,YELLOW);
        else if(j>i){const e=ends[i]-a;e<.42?put(X,Y,'▎',LATE,YELLOW):e<.75?put(X,Y,'┃',LATE,YELLOW):put(X,Y,'▊',YELLOW,LATE)}      /* the dark edge of a ring: always as thick, in one of three places */
        else{const f=1-(ends[i]-a-.5)/wd;put(X,Y,wd<1.3||f<.3?' ':f<.6?'░':'▒',ORANGE,YELLOW)}}
      const top=y+1+wood,foot=top+bars,Y0=foot+1;                          /* the row for the reading, the last row of the bars, the first of the line */
      for(let q=0;q<Math.ceil(ends[N-1]);q++){const e=Math.max(1,Math.round(WIDE[Math.min(N-1,ring(q+.5))]/4.7*bars*8));for(let r=0;r<bars;r++){const f=Math.max(0,Math.min(8,e-r*8));if(f)put(x+1+q,foot-r,' ▁▂▃▄▅▆▇ '[f],YELLOW,f===8?YELLOW:BLUE)}}
      const dots=new Map(),H=line*4,at=i=>[mids[i]*2-.5,(H-3)*(HEAVY[i]-22.9)/4.4],dot=(X,Y)=>{X=Math.round(X);Y=Math.round(Y);const n=(Y>>2)*iw+(X>>1);dots.set(n,(dots.get(n)||0)|[1,2,4,64,8,16,32,128][(Y&3)+(X&1)*4])};
      for(let i=1;i<N;i++){const[a,c]=at(i-1),[d,e]=at(i),n=Math.ceil(Math.max(Math.abs(d-a),Math.abs(e-c))*2);for(let s=0;s<=n;s++)for(const o of[0,1])dot(a+(d-a)*s/n,c+(e-c)*s/n+o)}
      for(const[n,bits]of dots)put(x+1+n%iw,Y0+Math.floor(n/iw),String.fromCharCode(0x2800+bits),PINK,BLUE,700);
      const i=Math.floor(t/8+4)%N,X=x+1+Math.floor(mids[i]);const cap=[...Array(bars)].map((_,r)=>(foot-r)*C+X).find(n=>'▁▂▃▄▅▆▇'.includes(now[n][0])),edge=cap&&now[cap][0];down(X,y+1,y+h-1,2,CREAM);arm(X,y+h-1,[2,1,0,1],CREAM);join();now[(y+1)*C+X][0]='┃';for(let r=y+1;r<=foot;r++){const n=now[r*C+X];if(n[2]!==BLUE)n[1]=INK}if(cap){now[cap][0]=edge;now[cap][1]=YELLOW}
      put(X,Y0+Math.floor((at(i)[1]+1)/4),'◆',PINK,BLUE,700);
      say(x+2,top,String(2003+i),CREAM,BLUE,700);const mm=WIDE[i].toFixed(1)+' mm',pm='−'+(HEAVY[i]/10).toFixed(2)+'%';say(x+Math.floor((w-mm.length)/2)-1,top,mm,YELLOW,BLUE,700);say(x+w-2-pm.length,top,pm,PINK,BLUE,700);
      say(x+2,y+h-1,' δ13C ',PINK,BLUE,700)}

  /* ---- the count: double lines, and bars to the eighth of a cell. A bird is added when its call has gone by */
  const birds=()=>{const b=box.birds,[x,y,w]=b,mid=x+15,START=[23,4,41,31,17],names=[...CALLS.map(k=>k[0]),'black duck'],n=i=>START[i]+(i<4?tally(i)%9:0);frame(b,3,INK,CREAM,'birds');down(mid,y,y+10,1,INK);arm(mid,y,[0,3,1,3],INK);arm(mid,y+10,[1,3,0,3],INK);
      for(let r=2;r<10;r+=2){across(x,y+r,x+w-1,1,INK);arm(x,y+r,[3,1,3,0],INK);arm(x+w-1,y+r,[3,0,3,1],INK)}join();
      const room=w-20;names.forEach((name,i)=>{const r=y+1+i*2,hot=i<4&&since(i)<14&&t>CALLS[i][2],bg=hot?YELLOW:CREAM,v=Math.round(n(i)/50*room*8);for(let q=x+1;q<x+w-1;q++)if(q!==mid)put(q,r,' ',INK,bg);else now[r*C+q][2]=bg;
        say(x+1,r,name,INK,bg,hot?700:500);say(mid+1,r,'█'.repeat(v>>3)+(v&7?'▏▎▍▌▋▊▉'[(v&7)-1]:''),[RED,NAVY,ORANGE,BLUE,GREEN][i],bg);say(x+w-4,r,String(n(i)).padStart(2),INK,bg,700)})};

  /* each cell is a tile of exactly one cell, typed once and kept, so nothing spills into its neighbours. Lines and
     blocks are stretched by less than a pixel to reach both edges of it */
  const tile=(s,k,key)=>{let o=s.tiles.get(key);if(!o){const[ch,fg,bg,w]=k,{u}=s;o=document.createElement('canvas');o.width=u;o.height=2*u;const q=o.getContext('2d');q.fillStyle=bg;q.fillRect(0,0,u,2*u);q.fillStyle=fg;q.font=`${w} ${u/.61}px ${FONT}`;
      const up=u*.96/.61,b=Math.round(up);if(ch>='─'&&ch<='▟')q.setTransform(1,0,0,Math.max(b/up,(2*u-b)/(2*u-up))+.015,0,b);else q.translate(0,b);q.fillText(ch,0,0);if(s.tiles.size>s.most)s.tiles.clear();s.tiles.set(key,o)}return o};
  /* somewhere to draw it: all of it, or, enlarged k times and moved by X and Y, the part that fits. It remembers what is on it, so only what changes is drawn */
  function surface(s){const U=Math.round(u*s.k),L=Math.round(left*s.k)-s.X,col=x=>Math.max(0,Math.min(C,x));return{...s,u:U,L,most:Math.min(4000,8e6/(2*U*U)),tiles:new Map(),was:[],wore:{},x0:col(Math.floor(-L/U)),x1:col(Math.ceil((s.w-L)/U)),y0:Math.max(0,Math.floor(s.Y/(2*U))),y1:Math.min(R,Math.ceil((s.Y+s.h)/(2*U)))}}
  const paint=s=>{const{c,u,L,Y,was,wore,x0,x1,y0,y1}=s,keys=now.map(k=>k.join()),fresh=large.filter(o=>{const[x,y,w,h]=o.at;let odd=wore[o.id]!==o.sig;for(let r=y;r<y+h&&!odd;r++)for(let q=x;q<x+w;q++)if(was[r*C+q]!==keys[r*C+q]){odd=true;break}
        if(odd){wore[o.id]=o.sig;for(let r=y;r<y+h;r++)for(let q=x;q<x+w;q++)was[r*C+q]=''}return odd});
      now.forEach((k,i)=>{if(was[i]===keys[i])return;was[i]=keys[i];const x=i%C,y=(i-x)/C;if(x<x0||x>=x1||y<y0||y>=y1)return;c.drawImage(tile(s,k,keys[i]),L+x*u,y*2*u-Y);c.fillStyle=k[2];if(!x&&L>0)c.fillRect(0,y*2*u-Y,L,2*u);if(x===C-1)c.fillRect(L+C*u,y*2*u-Y,s.w,2*u)});
      for(const{at:[x,y,w,h],set}of fresh){c.save();c.beginPath();c.rect(L+x*u,y*2*u-Y,w*u,h*2*u);c.clip();
        for(const g of set){c.fillStyle=g.fg;c.font=`${g.w} ${g.size*u}px ${FONT}`;c.fillText(g.ch,L+g.x*u,g.y*u-Y)}c.restore()}};
  const draw=()=>{large=[];song();radar();tide();rings();birds();paint(own);if(near)paint(near)};
  fit();t=230;return{fit,draw,step:()=>{t++;return draw()},get size(){return[C,R,u]},get u(){return u},loupe:n=>{near=n&&surface(n);if(near)paint(near)},set t(v){t=v}}}
})();
