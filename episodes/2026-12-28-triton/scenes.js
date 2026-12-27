// Triton — The Moon Falling Into Neptune: epizodga xos sahnalar
// nep_hero · nep_orbits (teskari orbita) · triton_close · triton_geyser · triton_capture · triton_spiral · nep_ring
// Hammasi illyustratsiya, masshtabda emas (Triton orbitasi aslida ~14 Neptun radiusi).
export default async function (ctx) {
  const { THREE, SCN, cam, show, look, orbitCam, sm, lerp, V, rnd, PORT, jupG, jupU, jup, resetJ,
    sunG, sun, sunGlow, sprite, ring, dotTex, addGroup, setPlanetTexture, sunL } = ctx;
  await setPlanetTexture('assets/neptune.jpg');
  const NEP_SUN = V(-.15, .28, 1).normalize();   // kameraga nisbatan yon tomondan: terminator hajm beradi
  const nep = (sunDir = NEP_SUN) => { resetJ(); jupU.sun.value.copy(sunDir); };

  // ---------------- Triton: protsedurali sirt (pushti-oq azot muzi, "qovun po'sti", janubiy qalpoq + qora izlar)
  const N3 = `float h3(vec3 p){return fract(sin(dot(p,vec3(127.1,311.7,74.7)))*43758.5453);}
  float n3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
   return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),
              mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
  float f3(vec3 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*n3(p);p=p*2.03+vec3(1.7,9.2,3.1);a*=.5;}return s;}
  float cell(vec3 p){vec3 i=floor(p),f=fract(p);float d=9.;for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)for(int z=-1;z<=1;z++){vec3 g=vec3(x,y,z);vec3 o=vec3(h3(i+g),h3(i+g+11.3),h3(i+g+27.1));d=min(d,length(g+o-f));}return d;}`;
  const triU = { sun: { value: NEP_SUN.clone() } };
  const triMat = new THREE.ShaderMaterial({ uniforms: triU,
    vertexShader: `varying vec3 vN,vP,vW;void main(){vN=normalize(mat3(modelMatrix)*normal);vP=position;vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
    fragmentShader: `uniform vec3 sun;varying vec3 vN,vP,vW;${N3}
     void main(){vec3 p=normalize(vP);float lat=p.y;
      vec3 base=mix(vec3(.30,.24,.21),vec3(.42,.33,.29),f3(p*3.));
      float cl=cell(p*24.+f3(p*4.)*1.2);float cant=smoothstep(.15,.6,cl)*.6+.4*f3(p*40.);                          // qovun po'sti: chuqurchalar
      vec3 north=mix(vec3(.17,.18,.17),vec3(.30,.29,.26),cant)*(.75+.45*f3(p*14.));
      float capM=smoothstep(-.05,-.35,lat+.12*(f3(p*5.)-.5));                                       // janubiy qutb qalpog'i
      vec3 cap=mix(vec3(.46,.31,.28),vec3(.56,.40,.36),f3(p*8.));
      vec2 st=vec2(atan(p.z,p.x)*7.+lat*10.,lat*40.);float streak=smoothstep(.62,.78,f3(vec3(st*.8,1.)))*capM; // qora izlar
      vec3 c=mix(north,base,smoothstep(.35,.05,lat));c=mix(c,cap,capM);c=mix(c,vec3(.06,.05,.05),streak*.8);
      float l=dot(normalize(vN),sun);float lit=smoothstep(-.08,.4,l);
      vec3 vd=normalize(cameraPosition-vW);float rim=pow(1.-max(dot(normalize(vN),vd),0.),4.);
      gl_FragColor=vec4(c*(lit*.8+.01)+vec3(.35,.45,.6)*rim*.12*lit,1.);}` });
  const triton = new THREE.Mesh(new THREE.SphereGeometry(1, 128, 96), triMat);
  const tritG = addGroup(new THREE.Group()); tritG.add(triton);
  const setTri = (pos, s, sunDir = NEP_SUN, spin = 0) => { tritG.position.copy(pos); tritG.scale.setScalar(s); triton.rotation.set(0, spin, 0); triU.sun.value.copy(sunDir); };

  // ---------------- yordamchi: orbita aylanasi (og'ma), iz chizig'i (yo'nalishni ko'rsatadi)
  const orbitPt = (r, a, inc) => V(Math.cos(a) * r, Math.sin(a) * r * Math.sin(inc), Math.sin(a) * r * Math.cos(inc));
  const tiltRing = (r, inc, col, op) => { const g = ring(r, col, op); g.rotation.x = inc; return g; };
  const TN = 60;
  const mkTrail = (col) => { const p = new Float32Array(TN * 3), c = new Float32Array(TN * 3); const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('color', new THREE.BufferAttribute(c, 3));
    const l = new THREE.Line(g, new THREE.LineBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
    l.userData.col = new THREE.Color(col); l.frustumCulled = false; return l; };
  const setTrail = (l, r, a, inc, dir, len = 1.1) => { const p = l.geometry.attributes.position, c = l.geometry.attributes.color, k = l.userData.col;
    for (let i = 0; i < TN; i++) { const s = i / (TN - 1); const q = orbitPt(r, a - dir * s * len, inc); p.setXYZ(i, q.x, q.y, q.z); const f = (1 - s) ** 1.5; c.setXYZ(i, k.r * f, k.g * f, k.b * f); }
    p.needsUpdate = true; c.needsUpdate = true; };

  // 1) qahramon kadr: Neptun yon tomondan yoritilgan, uzoqda kichik Triton
  SCN.nep_hero = (u, t) => { show(jupG, tritG); nep(); jup.rotation.y = t * .04;
    const tg = V(PORT ? 0 : .35, 0, 0);
    orbitCam(lerp(PORT ? 4.4 : 3.6, PORT ? 3.8 : 3.0, sm(0, 1, u)), lerp(.18, .08, u), lerp(.15, .5, u), tg); cam.updateMatrixWorld();
    const rt = V(0, 0, 0).setFromMatrixColumn(cam.matrixWorld, 0), up = V(0, 0, 0).setFromMatrixColumn(cam.matrixWorld, 1);
    setTri(cam.position.clone().lerp(tg, 1.9).add(rt.multiplyScalar(PORT ? -1.1 : -2.6)).add(up.multiplyScalar(PORT ? 1.9 : .9)), .07, NEP_SUN, t * .02); };

  // 2) orbitalar: ichki yo'ldoshlar va Neptunning aylanishi bir tomonga (ko'k), Triton teskari (to'q sariq)
  const orbG = addGroup(new THREE.Group());
  const IN = [[1.45, .0], [1.7, 1.9], [1.95, 3.7], [2.25, 5.0], [2.55, 2.6]];
  const spinL = mkTrail(0x6fb8ff); orbG.add(spinL);
  const inner = IN.map(([r, a0]) => { const d = sprite(0x9fd2ff, .07), tr = mkTrail(0x5aa8ff); orbG.add(d, tr, tiltRing(r, 0, 0x4a7fbf, .16)); return { r, a0, d, tr }; });
  const TINC = .4, TR = 3.6;  // Triton orbitasi ~23° og'ma (157° = teskari)
  const tTrail = mkTrail(0xffa040); orbG.add(tTrail, tiltRing(TR, TINC, 0xffa040, .22));
  const tDot = sprite(0xffc890, .16); orbG.add(tDot);
  const orbitsAt = (t, sp = 1) => { setTrail(spinL, 1.12, t * .9 * sp, 0, 1, 1.6);
    inner.forEach(({ r, a0, d, tr }) => { const a = a0 + t * .9 * sp * Math.pow(1.45 / r, 1.5); d.position.copy(orbitPt(r, a, 0)); setTrail(tr, r, a, 0, 1); });
    const ta = 1.2 - t * .45 * sp; const tp = orbitPt(TR, ta, TINC); tDot.position.copy(tp); setTrail(tTrail, TR, ta, TINC, -1, 1.3); return tp; };
  SCN.nep_orbits = (u, t) => { show(jupG, orbG, tritG); nep(V(.3, .6, .75).normalize()); jup.rotation.y = t * .9 * .5;
    const tp = orbitsAt(t); setTri(tp, .1, V(.3, .6, .75).normalize(), t * .1); tDot.scale.setScalar(.22);
    orbitCam(lerp(PORT ? 11.5 : 10, PORT ? 10 : 8.6, u), lerp(.95, .7, u), lerp(.3, .75, u)); };

  // 3) Triton yaqindan: orqada ulkan Neptun
  const TSUN = V(-.35, .3, .9).normalize();
  SCN.triton_close = (u, t) => { show(tritG, jupG); nep(TSUN); jupG.position.set(-9, -1.5, -20); jupG.scale.setScalar(6.5); jup.rotation.y = t * .03;
    setTri(V(0, 0, 0), 1, TSUN, -.6 + t * .03);
    orbitCam(lerp(PORT ? 3.6 : 3.0, PORT ? 3.0 : 2.4, sm(0, 1, u)), lerp(-.25, -.05, u), lerp(.55, .95, u), V(PORT ? 0 : -.25, 0, 0)); };

  // 4) geyzerlar: qutb qalpog'i ustidan ustunlar ko'tarilib, shamolda bir tomonga cho'ziladi (masshtab bo'rttirilgan)
  const gG = addGroup(new THREE.Group());
  const GP = [], GN = 6; for (let i = 0; i < GN; i++) { const lon = -.13 + i * .05 + (rnd() - .5) * .04, lat = -.66 - rnd() * .12; GP.push(V(Math.cos(lat) * Math.cos(lon), Math.sin(lat), Math.cos(lat) * Math.sin(lon)).normalize()); }
  const PN = 5200, pP = new Float32Array(PN * 3), pC = new Float32Array(PN * 3), pS = [];
  for (let i = 0; i < PN; i++) pS.push([i % GN, rnd(), rnd() * 6.283, rnd(), .6 + rnd() * .8]);
  const pGeo = new THREE.BufferGeometry(); pGeo.setAttribute('position', new THREE.BufferAttribute(pP, 3)); pGeo.setAttribute('color', new THREE.BufferAttribute(pC, 3));
  const pMat = new THREE.PointsMaterial({ size: .014, map: dotTex, vertexColors: true, transparent: true, opacity: .9, depthWrite: false, blending: THREE.AdditiveBlending });
  gG.add(new THREE.Points(pGeo, pMat));
  const WIND = V(0, 0, 1);
  const plumes = (t, h = .055, len = .32) => { for (let i = 0; i < PN; i++) { const [g, s0, ph, w, sp] = pS[i]; const n = GP[g];
      const s = (s0 + t * .05 * sp) % 1;                                       // 0..1: ko'tarilish → shamolda oqish
      const wind = WIND.clone().sub(n.clone().multiplyScalar(WIND.dot(n))).normalize();
      const side = n.clone().cross(wind);
      const drift = Math.pow(s, 1.6);
      const q = n.clone().multiplyScalar(1.002 + h * (1 - Math.exp(-s * 9)) * (1 - .2 * s))
        .add(wind.clone().multiplyScalar(len * drift + .003 * Math.sin(ph)))
        .add(side.clone().multiplyScalar((w - .5) * (.003 + .045 * s)));
      pP.set([q.x, q.y, q.z], i * 3); const f = (1 - s * .75) * Math.min(1, s / .02); pC.set([.07 * f, .062 * f, .058 * f], i * 3); }
    pGeo.attributes.position.needsUpdate = true; pGeo.attributes.color.needsUpdate = true; };
  SCN.triton_geyser = (u, t) => { show(tritG, gG, jupG); nep(TSUN); jupG.position.set(-14, 4, -26); jupG.scale.setScalar(6); jup.rotation.y = t * .03;
    setTri(V(0, 0, 0), 1, V(.3, -.55, .78).normalize(), 0); gG.scale.setScalar(1); gG.position.set(0, 0, 0); plumes(t);
    cam.up.copy(GP[3]); const c = GP[3].clone(); const w = WIND.clone().sub(c.clone().multiplyScalar(WIND.dot(c))).normalize(); const sd = c.clone().cross(w);
    const p = c.clone().multiplyScalar(lerp(1.07, 1.05, u)).add(sd.clone().multiplyScalar(lerp(PORT ? -.62 : -.5, PORT ? -.5 : -.4, sm(0, 1, u)))).add(w.clone().multiplyScalar(lerp(.02, .08, u)));
    look(p, c.clone().multiplyScalar(PORT ? 1.05 : 1.04).add(w.clone().multiplyScalar(PORT ? .07 : .12))); };

  // 5) qo'lga tushirish: Koyper kamaridan kelgan qo'shaloq jism; biri teskari orbitaga ushlanadi, ikkinchisi otib yuboriladi
  const capG = addGroup(new THREE.Group());
  const bA = sprite(0xffc890, .42), bB = sprite(0xc8d8ff, .3); capG.add(bA, bB);
  const arc = (k) => { const a = lerp(-2.4, .25, k); const r = lerp(16, 3.6, sm(0, 1, k)); return V(Math.cos(a) * r, lerp(2.2, .35, k), Math.sin(a) * r); };
  const pIn = []; for (let i = 0; i <= 120; i++) pIn.push(arc(i / 120));
  const inLine = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pIn), new THREE.LineDashedMaterial({ color: 0x9fb8d8, transparent: true, opacity: .45, dashSize: .25, gapSize: .15 })); inLine.computeLineDistances(); capG.add(inLine);
  const P0 = arc(1), escDir = V(-.25, .05, 1).normalize();
  const capTr = mkTrail(0xffa040), spinC = mkTrail(0x6fb8ff); capG.add(capTr, spinC, tiltRing(TR, TINC, 0xffa040, .0));
  const capRing = capG.children[capG.children.length - 1];
  const kbG = new THREE.Group(); capG.add(kbG);   // Koyper kamari: uzoqdagi muz jismlar
  { const n = 1800, p = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const a = rnd() * 6.283, r = 13 + rnd() * 9; p.set([Math.cos(a) * r, (rnd() - .5) * 1.6, Math.sin(a) * r], i * 3); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3));
    kbG.add(new THREE.Points(g, new THREE.PointsMaterial({ size: .12, color: 0x9aaabb, map: dotTex, transparent: true, opacity: .8, depthWrite: false }))); }
  SCN.triton_capture = (u, t) => { show(jupG, capG); nep(V(.3, .6, .75).normalize()); jup.rotation.y = t * .45; setTrail(spinC, 1.12, t * .8, 0, 1, 1.6);
    const K = .55, k = Math.min(u / K, 1);
    const ang = t * 2.2, sep = .42;
    if (u < K) { const c = arc(k); const o = V(Math.cos(ang) * sep, 0, Math.sin(ang) * sep); bA.position.copy(c.clone().add(o.clone().multiplyScalar(-.4))); bB.position.copy(c.clone().add(o.clone().multiplyScalar(.6)));
      inLine.geometry.setDrawRange(0, Math.floor(k * 120)); capTr.visible = false; capRing.material.opacity = 0; }
    else { const s = (u - K) / (1 - K); inLine.geometry.setDrawRange(0, 121);
      const a0 = Math.atan2(P0.z, P0.x); const ta = a0 - s * 4.2; bA.position.copy(orbitPt(TR, ta, TINC * sm(0, .4, s)));
      bB.position.copy(P0.clone().add(escDir.clone().multiplyScalar(s * 14)));
      capTr.visible = true; setTrail(capTr, TR, ta, TINC * sm(0, .4, s), -1, Math.min(1.3, s * 4.2)); capRing.material.opacity = .22 * sm(.3, .8, s); }
    orbitCam(lerp(PORT ? 17 : 17, PORT ? 11.5 : 11, sm(0, 1, u)), lerp(.62, .55, u), lerp(-.2, .35, u), V(0, 0, 0).lerp(bA.position, lerp(.35, .1, u))); };

  // 6) spiral: Triton ichkariga tushadi, Rosh chegarasida cho'ziladi va parchalanib halqaga aylanadi
  const spG = addGroup(new THREE.Group());
  const roche = new THREE.Line(new THREE.BufferGeometry().setFromPoints(Array.from({ length: 257 }, (_, i) => { const a = i / 256 * 6.283; return V(Math.cos(a) * 2.26, 0, Math.sin(a) * 2.26); })),
    new THREE.LineDashedMaterial({ color: 0xff6a5a, transparent: true, opacity: .5, dashSize: .12, gapSize: .1 })); roche.computeLineDistances(); spG.add(roche);
  const spR = (s) => lerp(3.6, 2.15, sm(0, 1, s)), spA = (s) => 1.0 - s * 26;
  const spPts = []; for (let i = 0; i <= 600; i++) { const s = i / 600; spPts.push(V(Math.cos(spA(s)) * spR(s), 0, Math.sin(spA(s)) * spR(s))); }
  const spLine = new THREE.Line(new THREE.BufferGeometry().setFromPoints(spPts), new THREE.LineBasicMaterial({ color: 0xffa040, transparent: true, opacity: .35 })); spG.add(spLine);
  const DN = 9000, dP = new Float32Array(DN * 3), dC = new Float32Array(DN * 3), dS = [];
  for (let i = 0; i < DN; i++) { const g = rnd(); dS.push([(rnd() - .5), (rnd() - .5) * Math.pow(rnd(), 2), (rnd() - .5), .7 + rnd() * .6, g]); }
  const dGeo = new THREE.BufferGeometry(); dGeo.setAttribute('position', new THREE.BufferAttribute(dP, 3)); dGeo.setAttribute('color', new THREE.BufferAttribute(dC, 3));
  const debris = new THREE.Points(dGeo, new THREE.PointsMaterial({ size: .03, map: dotTex, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); spG.add(debris);
  const layDebris = (a0, spread, br = 1, rC = 2.0) => { for (let i = 0; i < DN; i++) { const [da, dy, dr, sp, g] = dS[i];
      const a = a0 + da * spread * 6.283 * sp; const r = rC + dr * lerp(.03, .85, Math.min(spread, 1)) * (1 + .3 * Math.sin(i));
      dP.set([Math.cos(a) * r, dy * lerp(.04, .03, spread), Math.sin(a) * r], i * 3); const f = (.55 + .45 * g) * br * lerp(.18, 1, Math.min(spread, 1)); dC.set([f * .95, f * .88, f * .86], i * 3); }
    dGeo.attributes.position.needsUpdate = true; dGeo.attributes.color.needsUpdate = true; };
  SCN.triton_spiral = (u, t) => { show(jupG, spG, tritG); nep(V(.3, .6, .75).normalize()); jup.rotation.y = t * .5;
    const s = sm(0, .62, u); const a = spA(s), r = spR(s); const pos = V(Math.cos(a) * r, 0, Math.sin(a) * r);
    spLine.geometry.setDrawRange(0, Math.floor(s * 600) + 1);
    const brk = sm(.6, .74, u);                                   // parchalanish
    tritG.visible = brk < .98; setTri(pos, .16 * (1 - .4 * brk), V(.3, .6, .75).normalize(), t * .2);
    tritG.scale.set(.16 * (1 + 1.2 * brk), .16 * (1 - .3 * brk), .16 * (1 - .3 * brk)); tritG.lookAt(0, 0, 0); tritG.rotateY(Math.PI / 2);   // radial cho'zilish
    debris.visible = brk > 0; if (brk > 0) layDebris(a - (u - .6) * 9, sm(.62, 1, u) * 1.05, sm(.6, .7, u));
    roche.material.opacity = .5 * sm(.05, .25, u) * (1 - .6 * sm(.8, 1, u));
    orbitCam(lerp(PORT ? 10.5 : 11, PORT ? 8.4 : 8.6, sm(0, 1, u)), lerp(.85, .55, u), lerp(.4, 1.0, u)); };

  // 7) final: Neptun yangi halqa bilan ("toj")
  const crU = { sun: { value: NEP_SUN.clone() }, op: { value: 1 } };
  const crown = new THREE.Mesh(new THREE.RingGeometry(1.55, 2.85, 384, 4), new THREE.ShaderMaterial({ uniforms: crU, transparent: true, depthWrite: false, side: THREE.DoubleSide,
    vertexShader: `varying vec3 vW;varying float vR;void main(){vR=length(position.xy);vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
    fragmentShader: `uniform vec3 sun;uniform float op;varying vec3 vW;varying float vR;${N3}
     void main(){float f=(vR-1.55)/1.3;float b=.55+.45*sin(f*61.)*sin(f*17.+1.)+.35*(n3(vec3(f*90.,0.,0.))-.5);
      float a=smoothstep(0.,.08,f)*smoothstep(1.,.85,f)*clamp(b,0.,1.)*(.55+.45*smoothstep(.35,.6,f));
      float d=dot(vW,sun);float sh=d<0.?smoothstep(.97,1.03,length(vW-d*sun)):1.;
      gl_FragColor=vec4(vec3(.85,.78,.74)*.85*mix(.06,1.,sh),a*op*.6);}` }));
  crown.rotation.x = -Math.PI / 2; crown.renderOrder = 2;
  const crG = addGroup(new THREE.Group()); crG.add(crown); crG.rotation.z = .2;
  SCN.nep_ring = (u, t) => { show(jupG, crG); nep(); jup.rotation.y = t * .04; crU.sun.value.copy(NEP_SUN); crU.op.value = sm(0, .3, u) * .7 + .3;
    orbitCam(lerp(PORT ? 7.2 : 7.6, PORT ? 6.0 : 6.4, sm(0, 1, u)), lerp(.42, .28, u), lerp(-.35, .2, u)); };


  // geyzer sahnasi kamera "up" ni o'zgartiradi — qolgan sahnalarda asl holat
  for (const k of Object.keys(SCN)) { if (k === 'triton_geyser') continue; const f = SCN[k]; SCN[k] = (...a) => { cam.up.set(0, 1, 0); return f(...a); }; }
}
