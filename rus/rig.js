// Universal kod-qo'g'irchoq va maskot. Har funksiya SVG satr qaytaradi.
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const seg=(t,a,b)=>clamp((t-a)/(b-a));
const eio=x=>x<.5?2*x*x:1-Math.pow(-2*x+2,2)/2;
const eout=x=>1-Math.pow(1-x,3);
const back=x=>{const c=1.9;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
const lerp=(a,b,k)=>a+(b-a)*k;

// blink: 0..1 qovoq yopiqligi; t asosida avtomatik
function blinkAt(t,times){let v=0;for(const b of times){const d=Math.abs(t-b);if(d<.09)v=Math.max(v,1-d/.09)}return v}

/* PERSON
 o: {skin,hair,hairStyle:'slick'|'short'|'bald'|'grey',suit,shirt,tie,pants,shoes,
     glasses,mustache,age(0..1)}
 s: {walk(phase 0..1 cycle or null), armR(deg), armL(deg), blink, smile(0..1), look(-1..1), tilt}
 Kelib chiqish nuqtasi: oyoq osti markazi (0,0); bo'yi ~420 */
function person(o,s={}){
  const sk=o.skin||'#f1c9a0',hr=o.hair||'#1b1410',su=o.suit||'#2b2f3a',sh=o.shirt||'#f4f1ea',
        ti=o.tie||'#8c2a2a',pa=o.pants||su,shoe=o.shoes||'#1a1a1a';
  const w=s.walk, ph=w==null?0:Math.sin(w*Math.PI*2);
  const legA=w==null?0:ph*22, bob=w==null?0:Math.abs(Math.cos(w*Math.PI*2))*-6;
  const armSwing=w==null?0:-ph*18;
  const aR=(s.armR??0)+armSwing, aL=(s.armL??0)-armSwing;
  const bl=s.blink||0, sm=s.smile??.5, lk=(s.look||0)*5;
  const leg=(x,a)=>`<g transform="translate(${x} -190) rotate(${a})">
      <rect x="-17" y="0" width="34" height="175" rx="12" fill="${pa}"/>
      <path d="M-20 168 h44 q12 0 12 14 v6 h-60z" fill="${shoe}"/></g>`;
  const arm=(x,a,side)=>`<g transform="translate(${x} -335) rotate(${a})">
      <rect x="-15" y="-6" width="30" height="140" rx="14" fill="${su}"/>
      <rect x="-12" y="124" width="24" height="10" fill="${sh}"/>
      <circle cx="0" cy="146" r="16" fill="${sk}"/></g>`;
  let hair='';
  if(o.hairStyle==='slick'||!o.hairStyle) hair=`<path d="M-58 -440 q0 -62 58 -64 q62 2 60 64 q-14 -26 -60 -30 q-30 2 -58 30z" fill="${hr}"/>
      <path d="M-10 -500 q40 0 62 34" stroke="${o.hairHi||'#3a2e26'}" stroke-width="5" fill="none" opacity=".7"/>`;
  if(o.hairStyle==='short') hair=`<path d="M-60 -432 q-4 -70 60 -72 q66 2 60 72 q-8 -30 -60 -34 q-50 4 -60 34z" fill="${hr}"/>`;
  if(o.hairStyle==='grey') hair=`<path d="M-62 -430 q-2 -36 14 -50 q-6 30 4 34z M62 -430 q2 -36 -14 -50 q6 30 -4 34z" fill="${hr}"/>`;
  const wr=o.age?`<path d="M-26 -455 h16 M10 -455 h16" stroke="#b98a63" stroke-width="3" opacity="${o.age}"/>`:'';
  const gl=o.glasses?`<g fill="none" stroke="#2a2a2a" stroke-width="4"><circle cx="-22" cy="-430" r="15"/><circle cx="22" cy="-430" r="15"/><path d="M-7 -432 h14"/></g>`:'';
  const mu=o.mustache?`<path d="M-20 -404 q20 -12 40 0 q-20 6 -40 0z" fill="${hr}"/>`:'';
  return `<g transform="translate(0 ${bob})">
   ${leg(-20,legA)}${leg(20,-legA)}
   ${arm(-62,aL,'L')}
   <path d="M-62 -350 q0 -30 30 -32 h64 q30 2 30 32 l-4 170 h-116z" fill="${su}"/>
   <path d="M-22 -382 l22 60 l22 -60z" fill="${sh}"/>
   <path d="M-7 -372 h14 l6 70 l-13 16 l-13 -16z" fill="${ti}"/>
   <path d="M-22 -382 l22 60 l-34 -22z M22 -382 l-22 60 l34 -22z" fill="${o.lapel||'#1f222b'}"/>
   ${arm(62,aR,'R')}
   <g transform="translate(${lk*.6} 0) rotate(${s.tilt||0} 0 -380)">
    <rect x="-16" y="-392" width="32" height="22" fill="${sk}"/>
    <ellipse cx="0" cy="-440" rx="58" ry="66" fill="${sk}"/>
    <ellipse cx="-58" cy="-436" rx="9" ry="15" fill="${sk}"/><ellipse cx="58" cy="-436" rx="9" ry="15" fill="${sk}"/>
    ${hair}${wr}
    <g transform="translate(${lk} 0)">
     <ellipse cx="-22" cy="-430" rx="7" ry="${8*(1-bl)+.6}" fill="#1b1410"/>
     <ellipse cx="22" cy="-430" rx="7" ry="${8*(1-bl)+.6}" fill="#1b1410"/>
     <path d="M-32 -448 q10 -6 20 0 M12 -448 q10 -6 20 0" stroke="${hr}" stroke-width="5" fill="none" stroke-linecap="round"/>
     <path d="M-4 -428 q-6 14 4 16" stroke="#c79a72" stroke-width="4" fill="none" stroke-linecap="round"/>
     ${mu}
     <path d="M-16 ${-398} q16 ${sm*14} 32 0" stroke="#7a3b2a" stroke-width="5" fill="none" stroke-linecap="round"/>
     ${gl}
    </g>
   </g></g>`;
}

/* OWL maskot. s:{blink,brow(-1..1),wing(0..1 qanot ko'tarish),tilt,look} ; kelib chiqish: owl.svg (400x500) */
function owl(s={}){
  const bl=s.blink||0, br=(s.brow||0)*-14, wg=(s.wing||0)*-55, lk=(s.look||0)*6, tl=s.tilt||0;
  return `<g>
 <ellipse cx="200" cy="478" rx="120" ry="14" fill="#000" opacity=".18"/>
 <g fill="#e8913a" stroke="#b86a22" stroke-width="3">
  <path d="M160 455 q-14 18 -20 22 h12 q4-8 8-10 q2 10 0 12 h12 q0-8 -2-12 q8 4 12 10 h10 q-8-14-22-24z"/>
  <path d="M240 455 q14 18 20 22 h-12 q-4-8 -8-10 q-2 10 0 12 h-12 q0-8 2-12 q-8 4 -12 10 h-10 q8-14 22-24z"/></g>
 <path d="M200 120 C300 120 330 230 325 330 C320 430 270 465 200 465 C130 465 80 430 75 330 C70 230 100 120 200 120z" fill="url(#owlB)"/>
 <path d="M200 230 C265 230 285 300 280 360 C275 425 245 450 200 450 C155 450 125 425 120 360 C115 300 135 230 200 230z" fill="#ecd2a8"/>
 <g fill="none" stroke="#c9a476" stroke-width="3" stroke-linecap="round">
  <path d="M165 300 q10 10 20 0 q10 10 20 0 q10 10 20 0"/><path d="M150 335 q10 10 20 0 q10 10 20 0 q10 10 20 0 q10 10 20 0 q10 10 20 0"/>
  <path d="M150 370 q10 10 20 0 q10 10 20 0 q10 10 20 0 q10 10 20 0 q10 10 20 0"/><path d="M160 405 q10 10 20 0 q10 10 20 0 q10 10 20 0 q10 10 20 0"/></g>
 <g fill="#2f4a3a"><path d="M95 280 C110 250 140 240 165 245 L190 450 C150 450 110 430 95 380z"/><path d="M305 280 C290 250 260 240 235 245 L210 450 C250 450 290 430 305 380z"/>
  <circle cx="183" cy="330" r="5" fill="#d4a94a"/><circle cx="186" cy="370" r="5" fill="#d4a94a"/><circle cx="189" cy="410" r="5" fill="#d4a94a"/></g>
 <g transform="rotate(${-wg*.5} 300 260)"><path d="M300 250 C345 280 350 360 320 410 C305 380 295 320 300 250z" fill="#6b4326"/></g>
 ${s.folder===false?'':`<g transform="rotate(${-8+wg*.15} 110 360)"><rect x="55" y="300" width="110" height="140" rx="6" fill="#c9a56a" stroke="#9c7b45" stroke-width="3"/>
  <rect x="55" y="292" width="45" height="14" rx="4" fill="#c9a56a" stroke="#9c7b45" stroke-width="3"/>
  <line x1="70" y1="340" x2="150" y2="340" stroke="#9c7b45" stroke-width="3"/><line x1="70" y1="360" x2="135" y2="360" stroke="#9c7b45" stroke-width="3"/>
  <rect x="95" y="390" width="30" height="16" fill="#a33b2f"/></g>`}
 <g transform="rotate(${wg} 100 255)"><path d="M100 250 C55 280 45 360 80 415 C110 400 125 340 100 250z" fill="#6b4326"/></g>
 <g transform="rotate(${tl} 200 290)">
  <path d="M115 150 L95 85 L160 125z" fill="#7a4f2e"/><path d="M285 150 L305 85 L240 125z" fill="#7a4f2e"/>
  <path d="M200 105 C290 105 320 160 315 215 C310 270 260 290 200 290 C140 290 90 270 85 215 C80 160 110 105 200 105z" fill="url(#owlB)"/>
  <circle cx="150" cy="195" r="58" fill="url(#owlF)"/><circle cx="250" cy="195" r="58" fill="url(#owlF)"/>
  <circle cx="150" cy="195" r="30" fill="#fff"/><circle cx="250" cy="195" r="30" fill="#fff"/>
  <g transform="translate(${lk} 0)"><circle cx="154" cy="198" r="17" fill="#2a1a10"/><circle cx="254" cy="198" r="17" fill="#2a1a10"/>
   <circle cx="160" cy="191" r="6" fill="#fff"/><circle cx="260" cy="191" r="6" fill="#fff"/></g>
  <rect x="118" y="164" width="64" height="${64*bl}" fill="#a8754a"/><rect x="218" y="164" width="64" height="${64*bl}" fill="#a8754a"/>
  <g fill="none" stroke="#c99a2e" stroke-width="6"><circle cx="150" cy="195" r="38"/><circle cx="250" cy="195" r="38"/><path d="M188 190 q12 -10 24 0"/></g>
  <g transform="translate(0 ${br})"><path d="M150 140 q20 -12 40 0" stroke="#5c3a20" stroke-width="7" fill="none" stroke-linecap="round"/>
   <path d="M210 140 q20 -12 40 0" stroke="#5c3a20" stroke-width="7" fill="none" stroke-linecap="round"/></g>
  <path d="M188 228 L212 228 L200 ${258+(s.beak||0)*8}z" fill="#e8913a" stroke="#b86a22" stroke-width="3" stroke-linejoin="round"/>
 </g></g>`;
}
const OWL_DEFS=`<radialGradient id="owlB" cx="45%" cy="35%" r="70%"><stop offset="0" stop-color="#a8754a"/><stop offset="1" stop-color="#7a4f2e"/></radialGradient>
<radialGradient id="owlF" cx="50%" cy="40%" r="65%"><stop offset="0" stop-color="#fbe9cc"/><stop offset="1" stop-color="#e9c99c"/></radialGradient>`;

// Quritilgan baliq (ip bilan bog'langan)
function dryFish(c='#a88a62'){
  return `<g><path d="M-120 0 q60 -48 150 -20 l40 -28 v96 l-40 -28 q-90 28 -150 -20z" fill="${c}" stroke="#6e5434" stroke-width="4"/>
   <circle cx="-88" cy="-6" r="7" fill="#3a2a18"/><path d="M-60 -18 q8 18 0 36 M-30 -22 q8 22 0 44 M0 -20 q8 20 0 40" stroke="#6e5434" stroke-width="3" fill="none"/>
   <path d="M-112 -2 q-30 -40 -10 -80" stroke="#c9b48a" stroke-width="4" fill="none"/></g>`;
}
