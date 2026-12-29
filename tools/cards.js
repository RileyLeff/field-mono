/* The trading cards. A front is one of the page's three places, drawn by pitch_scene.js; the backs are drawn here, in a
   space 2100 wide and 1200 tall. START holds the moment each front begins at, and where it stays if motion is off. */
const START={Y:20,T:3,i:8376.09};
/* https://github.com/, a placeholder until the font has a home. Redraw this when it does, and before printing */
const QR=`1111111001111011101111111
1000001000001100101000001
1011101011111010001011101
1011101001010100101011101
1011101010001011101011101
1000001011100000101000001
1111111010101010101111111
0000000000010010100000000
0100101011011110010110100
1000110100111011100011010
1011111011010111111111100
1100000011011100000100110
1010101011001101011101111
1010000000000011010010010
0000101111001001100111100
0001110011001010110110110
1110101100001100111111100
0000000011011100100010000
1111111001111010101010000
1000001000100100100011101
1011101011110010111111101
1011101001100101011100111
1011101001101000111001010
1000001011110000011111110
1111111001011001001000111`.split('\n');
const SAID={Y:'…the great Tree of Life, which fills with its dead and broken branches the crust of the earth, and covers the surface with its ever branching and beautiful ramifications.',
  T:'It is interesting to contemplate an entangled bank, clothed with many plants of many kinds, with birds singing on the bushes…',
  i:'…whilst this planet has gone cycling on according to the fixed law of gravity, from so simple a beginning endless forms most beautiful and most wonderful have been, and are being, evolved.'};
const drawBack=(()=>{
 const fam='"Field Mono"',C={ink:'#15110d',cream:'#fff1d6',orange:'#ff6a13',yellow:'#ffc21a',blue:'#2036e6',pink:'#ffa6cf',green:'#00583f',red:'#de2a14',moss:'#1f8a5b',lime:'#b9cf3a',navy:'#1c1a52',tan:'#c9772b',brown:'#8a4513',silver:'#dcdfe3',straw:'#ffdf8a'};
 let g,K;
 /* edges land on whole pixels at any size, so no seam shows between two boxes */
 const snap=v=>Math.round(v*K)/K,box=(x,y,w,h,k)=>{g.fillStyle=C[k];g.fillRect(snap(x),snap(y),snap(x+w)-snap(x),snap(y+h)-snap(y))},font=(s,w=500,it)=>g.font=`${it?'italic ':''}${w} ${s}px ${fam}`;
 /* a character as large as fits in a share of its box, centred by its ink */
 const big=(ch,x,y,w,h,k,fw,fh,wt=500)=>{font(1000,wt);const m=g.measureText(ch),iw=m.actualBoundingBoxLeft+m.actualBoundingBoxRight,ih=m.actualBoundingBoxAscent+m.actualBoundingBoxDescent,s=Math.min(w*fw/iw,h*fh/ih);font(1000*s,wt);g.fillStyle=C[k];g.fillText(ch,x+(w-iw*s)/2+m.actualBoundingBoxLeft*s,y+(h-ih*s)/2+m.actualBoundingBoxAscent*s)};
 /* lines of [text, colour, weight, italic] runs, centred top to bottom in a box and set in from its left by pad */
 const text=(lines,x,y,h,size,lead,pad)=>{const top=y+(h-(lines.length-1)*lead-.7*size)/2+.7*size;lines.forEach((l,i)=>{let q=x+pad;for(const[t,k,w,it]of l){font(size,w,it);g.fillStyle=C[k];g.fillText(t,q,top+i*lead);q+=t.length*size*.61}})};
 /* the code, typed: half a cell of the font is exactly square, so each character carries two modules */
 const code=(x,y,w,h,k,share)=>{const n=QR.length,m=Math.floor(Math.min(w,h)*K/(n+share))/K,L=snap(x+(w-n*m)/2),T=snap(y+(h-n*m)/2),asc=.96*m/.61;g.fillStyle=C[k];font(m/.61);
   for(let r=0;r<n;r+=2)for(let i=0;i<n;i++){const ch=' ▀▄█'[+QR[r][i]+2*(QR[r+1]?.[i]??0)];g.fillText(ch,L+i*m,T+r*m+asc);g.fillText(ch,L+i*m,T+r*m+asc)}};
 const WT=[300,400,500,600,700],by=k=>[['Darwin, ',k,500],['On the Origin of Species',k,500,1]],one=k=>t=>[[t,k,500]];
 const y=t=>[t,'yellow',700],k=t=>[t,'cream',500],s=t=>[t,'pink',500],o=t=>[t,'orange',500],z=t=>[t,'lime',700];
 const BACK={
  /* Y: the Tree of Life, and the marsh in five bands */
  Y(){box(0,0,1500,480,'pink');text([...['…the great Tree of Life, which fills','with its dead and broken branches the','crust of the earth, and covers the','surface with its ever branching and','beautiful ramifications.'].map(one('ink')),by('red')],0,0,480,60,73,66);
    box(1500,0,600,480,'red');big('&',1500,0,600,480,'pink',.8,.8,600);
    [['moss','green'],['tan','straw'],['brown','silver'],['lime','green'],['blue','pink']].forEach(([b,f],i)=>{box(i*420,480,420,260,b);font(270,WT[i]);g.fillStyle=C[f];g.fillText('Y',i*420+210-.305*270,480+130+.35*270)});
    box(0,740,1640,460,'ink');
    text([[y('import'),k(' '),z('{'),k(' count '),z('}'),k(' '),y('from'),s(' "./birds"'),k(';')],[y('const'),k(' log = '),s('"'),z('~'),s('/field/birds.json"'),k(';')],[y('const'),k(' '),z('{'),k(' rails '),z('}'),k(' = '),y('await'),k(' count(log);')],[k('console.log('),s('`'),z('${'),k('rails'),z('}'),s(' rails today`'),k(');')]],0,740,460,68,94,66);
    box(1640,740,460,460,'yellow');code(1640,740,460,460,'green',8);
  },
  /* T: the entangled bank, the gondola, and the weights by name */
  T(){box(0,0,720,720,'green');big('@',0,0,720,720,'cream',.8,.8,600);
    [['Light','cream','ink'],['Regular','pink','ink'],['Medium','yellow','ink'],['Semibold','orange','ink'],['Bold','red','cream']].forEach(([t,b,f],i)=>{const h=66;box(720,i*h,1380,h,b);font(50,WT[i]);g.fillStyle=C[f];g.fillText(t,780,i*h+h/2+.35*50);const l=String(WT[i]);g.fillText(l,2040-3*50*.61,i*h+h/2+.35*50)});
    box(720,330,1380,390,'moss');text([...['It is interesting to contemplate','an entangled bank, clothed with','many plants of many kinds, with','birds singing on the bushes…'].map(one('cream')),by('yellow')],720,330,390,60,71,60);
    box(0,720,480,480,'orange');code(0,720,480,480,'navy',8);
    box(480,720,1620,480,'ink');
    text([[k('LOG = Path('),s('"'),z('~'),s('/field/canopy.csv"'),k(')')],[y('for'),k(' row '),y('in'),k(' LOG.expanduser().open():')],[k('    tree, h = row.split('),s('","'),k(')')],[k('    q = '),o('1750'),k(' * exp(-'),o('0.07'),k(' * ('),o('45'),k(' - float(h)))')],[k('    print('),s('f"'),z('{'),k('tree:<22'),z('}{'),k('q:6.0f'),z('}'),s('"'),k(')')]],480,720,480,56,80,66);
  },
  /* i: cycling on, and five lamps coming up to full */
  i(){box(0,0,1500,370,'navy');['#5a5890','#de2a14','#ff6a13','#ffc21a','#fffbe6'].forEach((d,i)=>{const e=390,x=i*300+150-.305*e,y0=185+.375*e,put=(col,a,b)=>{g.save();g.beginPath();g.rect(x,a,.61*e,b-a);g.clip();g.fillStyle=col;font(e,WT[i]);g.fillText('i',x,y0);g.restore()};put(C.cream,y0-.585*e,y0+20);put(d,0,y0-.585*e)});
    box(0,370,1500,430,'yellow');text([...['…whilst this planet has gone cycling on','according to the fixed law of gravity,','from so simple a beginning endless forms','most beautiful and most wonderful have','been, and are being, evolved.'].map(one('ink')),by('red')],0,370,430,56,65,66);
    box(0,800,1500,400,'blue');const v=t=>[t,'pink',700],r=t=>[t,'yellow',500],a=t=>[t,'lime',700];
    text([[v('let'),k(' path = LOG.replace('),r("'"),a('~'),r("'"),k(', &home);')],[v('let'),k(' text = fs::read_to_string(path)?;')],[v('let'),k(' m = text.trim().parse::<f64>();')],[k('println!('),r('"'),a('{'),r(':+.2'),a('}'),r(' m"'),k(', m.unwrap());')]],0,800,400,59,83,66);
    box(1500,0,600,660,'red');big('{',1500,0,600,660,'pink',.8,.82,600);
    box(1500,660,600,540,'pink');code(1500,660,600,540,'navy',8);
  }};
 return(k,cv)=>{g=cv.getContext('2d');K=cv.width/2100;g.setTransform(K,0,0,K,0,0);BACK[k]()}})();
