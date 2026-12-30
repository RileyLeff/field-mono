/* The trading cards on a page: moving fronts, a click to turn one over. root holds a .deck and a .picks, and gets the ground
   each card sits on as --ground. Styles are in deck.css; the fonts must have loaded. */
const makeDeck=(root,ground)=>{
  const deck=root.querySelector('.deck'),picks=root.querySelector('.picks'),calm=matchMedia('(prefers-reduced-motion: reduce)'),upright=matchMedia('(max-aspect-ratio: 1/1)'),keys=Object.keys(START);
  deck.innerHTML=keys.map(()=>'<button type="button"><i><span><canvas></canvas><canvas></canvas></span></i></button>').join('');
  picks.innerHTML=keys.map(k=>`<button type="button" aria-label="${k}, ${WORLDS[k].says.split('.')[0]}">${k}</button>`).join('');
  const cards=keys.map((k,i)=>{const el=deck.children[i],[face,back]=el.querySelectorAll('canvas');return{k,el,face,back,turn:el.querySelector('span'),t:START[k],turns:0}});let now=0;
  const label=c=>c.el.setAttribute('aria-label',c.turns%2?`Back. “${SAID[c.k]}” Darwin, On the Origin of Species. Turn the card over`:`${WORLDS[c.k].says} Turn the card over`);
  const flip=(i=now)=>{const c=cards[i];cards[0].turn.classList.remove('hint');c.turns++;c.turn.style.setProperty('--turn',c.turns*180+'deg');label(c)};
  const mark=i=>{now=i;root.style.setProperty('--ground',ground[cards[i].k]);[...picks.children].forEach((b,j)=>b.setAttribute('aria-pressed',i===j))};
  const go=(i,jump)=>{i=Math.max(0,Math.min(cards.length-1,i));const el=cards[i].el;if(!upright.matches)deck.scrollTo({left:el.offsetLeft-cards[0].el.offsetLeft,behavior:jump||calm.matches?'instant':'smooth'});mark(i);if(deck.contains(document.activeElement))el.focus({preventScroll:true})};
  /* a card at the edge comes to the middle first; e.detail is 0 when a key pressed the button */
  deck.onclick=e=>{const i=cards.findIndex(c=>c.el.contains(e.target));if(i<0)return;if(i!==now&&!upright.matches&&e.detail)go(i);else{mark(i);flip(i)}};
  deck.addEventListener('focusin',e=>{const i=cards.findIndex(c=>c.el===e.target);if(i>=0&&i!==now&&e.target.matches(':focus-visible'))go(i)});
  picks.onclick=e=>{const i=[...picks.children].indexOf(e.target.closest('button'));if(i>=0)go(i)};
  deck.addEventListener('scrollend',()=>{if(upright.matches)return;const far=c=>Math.abs(c.el.offsetLeft-cards[0].el.offsetLeft-deck.scrollLeft);mark(cards.reduce((a,c,i)=>far(c)<far(cards[a])?i:a,0))});
  /* a card leans to follow the mouse, the near side lifting, which says it can be turned. A finger is scrolling, so it's left alone */
  for(const c of cards){const lean=(x,y)=>{c.el.style.setProperty('--lean',x+'deg');c.el.style.setProperty('--nod',y+'deg')};
    c.el.onpointermove=e=>{if(e.pointerType==='touch'||calm.matches)return;const b=c.el.getBoundingClientRect();lean(((.5-(e.clientX-b.left)/b.width)*24).toFixed(2),(((e.clientY-b.top)/b.height-.5)*10).toFixed(2))};c.el.onpointerleave=c.el.onpointercancel=()=>lean(0,0)}
  /* a cell is a whole number of pixels, so the picture is made as wide as the printed card's 77.78 cells and scaled to fit: the same crop at every size */
  for(const c of cards){c.d=density();const wide=()=>Math.ceil(c.el.offsetWidth*c.d/77.78)*77.78/c.d;
    c.world=makeWorld({querySelector:()=>c.face,get clientWidth(){return wide()},get clientHeight(){return wide()/1.75},get density(){return c.d},card:true});c.world.show(WORLDS[c.k]);label(c)}
  const make=c=>{c.world.fit();c.world.draw(c.t);c.back.width=c.face.width;c.back.height=c.face.height;drawBack(c.k,c.back)};
  const fit=()=>{if(!deck.offsetWidth)return;cards.forEach(make);go(now,true)};
  const seen=c=>{const b=c.el.getBoundingClientRect();return b.right>0&&b.left<innerWidth&&b.bottom>0&&b.top<innerHeight};
  let last=0;const frame=at=>{requestAnimationFrame(frame);const dt=at-last;if(dt<30)return;last=at;if(calm.matches||document.hidden)return;for(const c of cards)if(c.turns%2===0&&seen(c)){c.t+=Math.min(dt,120)/260;c.world.draw(c.t)}};
  fit();requestAnimationFrame(frame);addEventListener('resize',fit);
  /* a pinch only enlarges what is already drawn, so once it stops, the cards on the glass are made again at the size they now are */
  const vv=window.visualViewport;let wait=0;const onGlass=c=>{const b=c.el.getBoundingClientRect(),x=vv.offsetLeft,y=vv.offsetTop;return b.right>x&&b.left<x+vv.width&&b.bottom>y&&b.top<y+vv.height},soon=()=>{clearTimeout(wait);wait=setTimeout(()=>{if(!deck.offsetWidth)return;for(const c of cards){const d=vv.scale>1.05&&onGlass(c)?Math.max(density(),Math.min(density()*vv.scale,Math.sqrt(6e6*1.75)/c.el.offsetWidth)):density();if(Math.abs(d-c.d)>.01){c.d=d;make(c)}}},140)};
  if(vv){vv.addEventListener('resize',soon);vv.addEventListener('scroll',soon)}
  /* the first card tips once as it comes into view, to show that it turns */
  const eye=new IntersectionObserver(e=>{if(!e[0].isIntersecting)return;eye.disconnect();if(!cards[0].turns)cards[0].turn.classList.add('hint')},{threshold:.8});eye.observe(cards[0].el);
  return{flip,go,fit,step:d=>go(now+d),find:k=>keys.indexOf(k)}};
