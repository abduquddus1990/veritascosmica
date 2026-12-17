// Voyager 1 — One Light-Day From Home: epizodga xos sahnalar
// vgr_probe · vgr_depart · vgr_back (Pale Blue Dot) · io_volcano · helio_bubble · light_day
export default async function (ctx) {
  const { THREE, SCN, show, look, orbitCam, sm, lerp, V, rnd, tex, NOISE, PORT, jupG, jupU, jup, resetJ,
    sunG, sun, sunGlow, sprite, line, setLine, dotTex, earths, earthG, addGroup, cam } = ctx;
  const moonTex = await tex('assets/moon.jpg');

  // ---------------- Voyager zondi (prosedurali model, 1 birlik ≈ 10 m)
  const M = (c, r = .6, m = .2, e = 0) => new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: m, emissive: c, emissiveIntensity: e, side: THREE.DoubleSide });
  const probe = new THREE.Group();
  {
    const pts = []; for (let i = 0; i <= 24; i++) { const r = i / 24 * .185; pts.push(new THREE.Vector2(r, r * r * 1.6)); }
    const dish = new THREE.Mesh(new THREE.LatheGeometry(pts, 64), M(0xeae6dc, .55, .05, .02)); dish.rotation.x = -Math.PI / 2; dish.position.z = .03; probe.add(dish);
    const rim = new THREE.Mesh(new THREE.TorusGeometry(.185, .004, 8, 64), M(0xcfcac0)); rim.position.z = .03 + .185 * .185 * 1.6; probe.add(rim);
    const feed = new THREE.Mesh(new THREE.CylinderGeometry(.012, .016, .04, 12), M(0xbbbbbb, .5, .5)); feed.rotation.x = Math.PI / 2; feed.position.z = .13; probe.add(feed);
    for (let k = 0; k < 3; k++) { const a = k / 3 * Math.PI * 2; const s = new THREE.Mesh(new THREE.CylinderGeometry(.0018, .0018, .12, 4), M(0x999999)); s.position.set(Math.cos(a) * .06, Math.sin(a) * .06, .09); s.lookAt(0, 0, .13); s.rotateX(Math.PI / 2); probe.add(s); }
    const bus = new THREE.Mesh(new THREE.CylinderGeometry(.09, .09, .045, 10), M(0x6a5228, .45, .6, .03)); bus.rotation.x = Math.PI / 2; bus.position.z = -.01; probe.add(bus);
    const blanket = new THREE.Mesh(new THREE.CylinderGeometry(.06, .07, .05, 16), M(0x1a1a1a, .8, .1)); blanket.rotation.x = Math.PI / 2; blanket.position.z = -.055; probe.add(blanket);
    const rec = new THREE.Mesh(new THREE.CircleGeometry(.03, 40), M(0xd8a845, .35, .7, .25)); rec.position.set(.0905, 0, -.01); rec.rotation.y = Math.PI / 2; probe.add(rec);
    const boom = (len, dir, col, r = .003) => { const b = new THREE.Mesh(new THREE.CylinderGeometry(r, r, len, 6), M(col)); b.position.copy(dir.clone().multiplyScalar(len / 2)).add(V(0, 0, -.02)); b.quaternion.setFromUnitVectors(V(0, 1, 0), dir); probe.add(b); return b; };
    const dMag = V(-.75, .66, 0).normalize(), dRtg = V(-.6, -.8, 0).normalize(), dSci = V(1, -.25, 0).normalize();
    boom(1.3, dMag, 0x8f8f8f, .0025);                                                // magnitometr (13 m)
    boom(.28, dRtg, 0x777777, .004);
    for (let k = 0; k < 3; k++) { const r = new THREE.Mesh(new THREE.CylinderGeometry(.018, .018, .05, 12), M(0x2b2b2b, .5, .6)); r.position.copy(dRtg.clone().multiplyScalar(.16 + k * .055)).add(V(0, 0, -.02)); r.quaternion.setFromUnitVectors(V(0, 1, 0), dRtg); probe.add(r);
      for (let f = 0; f < 6; f++) { const fin = new THREE.Mesh(new THREE.BoxGeometry(.05, .003, .028), M(0x333333, .6, .5)); fin.position.copy(r.position); fin.quaternion.copy(r.quaternion); fin.rotateY(f / 6 * Math.PI); probe.add(fin); } }
    boom(.32, dSci, 0x8a8a8a, .004);
    const plat = new THREE.Mesh(new THREE.BoxGeometry(.05, .035, .04), M(0x444444, .5, .4)); plat.position.copy(dSci.clone().multiplyScalar(.34)).add(V(0, 0, -.02)); probe.add(plat);
    const camBox = new THREE.Mesh(new THREE.CylinderGeometry(.008, .008, .05, 10), M(0x222222, .4, .6)); camBox.position.copy(plat.position).add(V(0, .01, .03)); camBox.rotation.x = Math.PI / 2; probe.add(camBox);
      }
  const fill = new THREE.DirectionalLight(0x8aa4d0, .5); fill.position.set(-.5, .6, 1);
  const vgr = addGroup(new THREE.Group()); vgr.add(probe, fill);
  const setSun = (p, s = .9, g = 10) => { sunG.position.copy(p); sun.scale.setScalar(s); sunGlow.scale.setScalar(g); jupU.sun.value.copy(p.clone().normalize()); };
  const probePose = (t) => { probe.position.set(0, 0, 0); probe.rotation.set(.12 + .03 * Math.sin(t * .2), -.35 + t * .012, .05); };

  // 1) zond qorong'ulikda, orqada mitti Quyosh
  SCN.vgr_probe = (u, t) => { show(vgr, sunG); probePose(t); setSun(V(210, 55, 70), .8, 9); fill.position.set(-.6, .3, .8); fill.intensity = .55;
    orbitCam(lerp(PORT ? 1.55 : 1.35, PORT ? 1.1 : .9, sm(0, 1, u)), lerp(.1, .22, u), lerp(.95, 1.35, u), V(PORT ? .05 : .12, PORT ? -.04 : 0, 0)); };

  // 2) Yerdan uzoqlashish (1977)
  const moon = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 32), new THREE.MeshStandardMaterial({ map: moonTex, emissiveMap: moonTex, emissive: 0xffffff, emissiveIntensity: .55, roughness: 1 }));
  const departG = addGroup(new THREE.Group()); departG.add(moon);
  SCN.vgr_depart = (u, t) => { show(vgr, earthG, departG); probePose(t); fill.position.set(-.5, .6, 1); fill.intensity = .5;
    earths.forEach((e, i) => e.visible = i == 0); const e = earths[0]; earthG.position.set(0, 0, 0); e.scale.setScalar(1.1); e.rotation.y = 2.2 + t * .03;
    const d = lerp(4.5, 26, sm(0, 1, u)); e.position.set(-1.3 - d * .12, -.9 - d * .05, -d);
    moon.scale.setScalar(.3); moon.position.copy(e.position).add(V(2.6, 1.1, -1.5)); moon.rotation.y = t * .02;
    orbitCam(lerp(1.5, 1.9, u), lerp(.22, .14, u), lerp(1.18, 1.32, u), V(-.08, -.05, 0)); };

  // 3) Pale Blue Dot: zond yelkasi ortidan Quyosh tomonga, nur chizig'idagi ko'k nuqta
  const pbdG = addGroup(new THREE.Group());
  const beams = [0, 1, 2].map(i => { const b = sprite(i == 1 ? 0xffd9a0 : 0xffb070, 1); b.material.opacity = [.14, .28, .1][i]; pbdG.add(b); return b; });
  const dotE = sprite(0x9cc8ff, 1), dotC = sprite(0xe8f4ff, 1); pbdG.add(dotE, dotC);
  const SUNP = V(14, 5, 110), DOTP = V(9.2, 2.2, 110);
  SCN.vgr_back = (u, t) => { show(vgr, sunG, pbdG); probePose(t * .5); probe.rotation.y = .35 + t * .006; setSun(SUNP, .35, 15); fill.position.set(.4, .5, -1); fill.intensity = .35;
    beams.forEach((b, i) => { b.position.copy(DOTP).add(V(0, (i - 1) * 1.4, 0)); b.scale.set(110, [2.6, 1.1, 1.8][i], 1); b.material.rotation = -.08 + i * .015; b.material.color.setHex([0xb08860, 0xffe6c0, 0xa07850][i]); });
    dotE.position.copy(DOTP); dotC.position.copy(DOTP).add(V(0, 0, -.5)); dotC.scale.setScalar(PORT ? .9 : .75); const tw = (PORT ? 2.6 : 2.2) + .2 * Math.sin(t * 2.3); dotE.scale.setScalar(tw); dotE.material.opacity = .35 + .65 * sm(.08, .45, u);
    const k = sm(0, .75, u);
    const cx = PORT ? .18 : .75, cz = PORT ? -2.3 : -1.5;
    look(V(lerp(cx, cx * .75, k), lerp(.42, .36, k), lerp(cz, cz - .4, u)), V(.2, .12, 0).lerp(DOTP, k * .85 + .15).add(V(0, PORT ? -.05 : 0, 0))); };

  // 4) Io: vulqon shleyfi (1979 kashfiyoti)
  const ioU = { sun: { value: V(1, .25, .45).normalize() } };
  const io = new THREE.Mesh(new THREE.SphereGeometry(1, 128, 96), new THREE.ShaderMaterial({ uniforms: ioU,
    vertexShader: `varying vec3 vN,vP;void main(){vN=normalize(mat3(modelMatrix)*normal);vP=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
    fragmentShader: `uniform vec3 sun;varying vec3 vN,vP;${NOISE}
     void main(){vec2 p=vec2(atan(vP.z,vP.x)*2.,vP.y*3.);float a=fbm(p*2.2),b=fbm(p*5.+3.),c=fbm(p*11.+7.);
      vec3 col=mix(vec3(.74,.6,.2),vec3(.88,.8,.42),smoothstep(.4,.7,a));
      col=mix(col,vec3(.72,.32,.1),smoothstep(.5,.72,b)*.85);
      col=mix(col,vec3(.9,.88,.8),smoothstep(.66,.82,fbm(p*3.-5.))*.45);col=mix(col,vec3(.35,.38,.22),smoothstep(.6,.75,fbm(p*1.3+11.))*.35);
      float cal=smoothstep(.68,.76,c)*smoothstep(.4,.55,b);col=mix(col,vec3(.08,.06,.05),cal);
      col=mix(col,vec3(.75,.3,.12),smoothstep(.78,.83,fbm(p*4.+1.))*.6);
      float l=smoothstep(-.08,.45,dot(normalize(vN),sun));col=pow(col,vec3(1.25));gl_FragColor=vec4(col*(l*.85+.01),1.);}` }));
  const ioG = addGroup(new THREE.Group()); ioG.add(io);
  const PN = 2600, pPos = new Float32Array(PN * 3), pCol = new Float32Array(PN * 3), pSeed = [];
  for (let i = 0; i < PN; i++) pSeed.push([rnd(), rnd() * Math.PI * 2, .35 + rnd() * .65, rnd()]);
  const pGeo = new THREE.BufferGeometry(); pGeo.setAttribute('position', new THREE.BufferAttribute(pPos, 3)); pGeo.setAttribute('color', new THREE.BufferAttribute(pCol, 3));
  ioG.add(new THREE.Points(pGeo, new THREE.PointsMaterial({ size: .035, map: dotTex, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })));
  const vent = V(-.55, .83, .08).normalize(), tA = V(0, 0, 1).cross(vent).normalize(), tB = vent.clone().cross(tA);
  const plume = (t) => { for (let i = 0; i < PN; i++) { const [ph, ang, sp, sh] = pSeed[i]; const s = ((ph + t * .18) % 1); const T = s * 2.2;
      const vz = .55 * sp, vt = .2 * Math.sqrt(sp) * (.6 + .4 * sh); const h = vz * T - .5 * .38 * T * T;
      if (h < 0) { pPos.set([0, 0, 0], i * 3); pCol.set([0, 0, 0], i * 3); continue; }
      const r = vt * T; const q = vent.clone().multiplyScalar(1 + h).add(tA.clone().multiplyScalar(Math.cos(ang) * r)).add(tB.clone().multiplyScalar(Math.sin(ang) * r));
      pPos.set([q.x, q.y, q.z], i * 3); const f = (1 - s) * .8; pCol.set([f * .7, f * .85, f * 1.1], i * 3); }
    pGeo.attributes.position.needsUpdate = true; pGeo.attributes.color.needsUpdate = true; };
  SCN.io_volcano = (u, t) => { show(ioG, jupG); resetJ(); jupG.position.set(7, -2.5, -22); jupG.scale.setScalar(7); jup.rotation.y = t * .02;
    jupU.sun.value.copy(ioU.sun.value); io.rotation.y = t * .01; plume(t);
    const tg = vent.clone().multiplyScalar(lerp(.35, .75, sm(0, 1, u)));
    look(V(lerp(.35, -.05, u), lerp(.15, .45, u), lerp(3.4, 2.3, sm(0, 1, u))), tg); };

  // 5) Geliosfera: quyosh shamoli pufagi, Voyager chegarani kesib o'tadi
  const helG = addGroup(new THREE.Group());
  const shellMat = (col, k) => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { c: { value: new THREE.Color(col) }, k: { value: k } },
    vertexShader: `varying vec3 vN,vW;void main(){vN=normalize(mat3(modelMatrix)*normal);vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
    fragmentShader: `uniform vec3 c;uniform float k;varying vec3 vN,vW;void main(){float f=1.-abs(dot(normalize(vN),normalize(cameraPosition-vW)));gl_FragColor=vec4(c*k*(pow(f,3.5)*.9+.012),1.);}` });
  const HC = V(2.6, 0, 0), HA = V(7.6, 4.6, 4.6);                                   // geliopauza: burun x≈-5, dum +x tomonga
  const hp = new THREE.Mesh(new THREE.SphereGeometry(1, 96, 64), shellMat(0x6f8cff, .6)); hp.position.copy(HC); hp.scale.copy(HA); helG.add(hp);
  const ts = new THREE.Mesh(new THREE.SphereGeometry(1, 64, 48), shellMat(0xff9a50, .28)); ts.position.set(.7, 0, 0); ts.scale.set(4.2, 3.4, 3.4); helG.add(ts);
  const WN = 3200, wPos = new Float32Array(WN * 3), wCol = new Float32Array(WN * 3), wSeed = [];
  for (let i = 0; i < WN; i++) { const d = V(rnd() * 2 - 1, rnd() * 2 - 1, rnd() * 2 - 1).normalize(); wSeed.push([d, rnd()]); }
  const wGeo = new THREE.BufferGeometry(); wGeo.setAttribute('position', new THREE.BufferAttribute(wPos, 3)); wGeo.setAttribute('color', new THREE.BufferAttribute(wCol, 3));
  helG.add(new THREE.Points(wGeo, new THREE.PointsMaterial({ size: .1, map: dotTex, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })));
  const IN = 1800, iPos = new Float32Array(IN * 3), iSeed = [];
  for (let i = 0; i < IN; i++) iSeed.push([rnd(), (rnd() * 2 - 1) * 9, (rnd() * 2 - 1) * 9]);
  const iGeo = new THREE.BufferGeometry(); iGeo.setAttribute('position', new THREE.BufferAttribute(iPos, 3));
  helG.add(new THREE.Points(iGeo, new THREE.PointsMaterial({ size: .06, map: dotTex, color: 0x5d7dff, transparent: true, opacity: .55, depthWrite: false, blending: THREE.AdditiveBlending })));
  const ellR = (d) => { // nurning ellipsoid bilan kesishuvi (markazdan, d yo'nalishida)
    const a = V(d.x / HA.x, d.y / HA.y, d.z / HA.z), o = V(-HC.x / HA.x, -HC.y / HA.y, -HC.z / HA.z);
    const A = a.dot(a), B = 2 * a.dot(o), Cc = o.dot(o) - 1; return (-B + Math.sqrt(B * B - 4 * A * Cc)) / (2 * A); };
  const tsR = wSeed.map(([d]) => { const a = V(d.x / 4.2, d.y / 3.4, d.z / 3.4), o = V(-.7 / 4.2, 0, 0); const A = a.dot(a), B = 2 * a.dot(o), Cc = o.dot(o) - 1; return (-B + Math.sqrt(B * B - 4 * A * Cc)) / (2 * A); });
  const hpR = wSeed.map(([d]) => ellR(d));
  const vDir = V(-1, .32, .22).normalize(), vCross = ellR(vDir);
  const vDot = sprite(0xffffff, .32), vTrail = line(0xffffff, .55); helG.add(vDot, vTrail);
  const sunH = sprite(0xffd28a, 1.6); helG.add(sunH);
  SCN.helio_bubble = (u, t) => { show(helG);
    for (let i = 0; i < WN; i++) { const [d, ph] = wSeed[i]; const s = (ph + t * .09) % 1; const r1 = tsR[i], r2 = hpR[i];
      const r = s < .55 ? .2 + s / .55 * (r1 - .2) : r1 + (s - .55) / .45 * (r2 - r1) * .97; const q = d.clone().multiplyScalar(r);
      const post = s >= .55, f = post ? .55 * (1 - (s - .55) / .45) : .75; wPos.set([q.x, q.y, q.z], i * 3);
      wCol.set(post ? [f, f * .45, f * .2] : [f, f * .78, f * .4], i * 3); }
    wGeo.attributes.position.needsUpdate = true; wGeo.attributes.color.needsUpdate = true;
    for (let i = 0; i < IN; i++) { const [ph, y, z] = iSeed[i]; const x = -16 + ((ph + t * .05) % 1) * 34; let q = V(x, y, z);
      const rel = V((x - HC.x) / HA.x, y / HA.y, z / HA.z), L = rel.length(); if (L < 1.12) { rel.multiplyScalar(1.12 / L); q = V(rel.x * HA.x + HC.x, rel.y * HA.y, rel.z * HA.z); }
      iPos.set([q.x, q.y, q.z], i * 3); }
    iGeo.attributes.position.needsUpdate = true;
    const k = sm(.05, .95, u), r = lerp(vCross * .55, vCross * 1.25, k); vDot.position.copy(vDir.clone().multiplyScalar(r)); setLine(vTrail, V(0, 0, 0), vDot.position);
    const cross = Math.exp(-Math.pow((r - vCross) / .25, 2)); vDot.scale.setScalar(.32 + cross * .5); vDot.material.color.setRGB(1, 1 - cross * .3, 1 - cross * .6);
    sunH.scale.setScalar(1.6 + .1 * Math.sin(t * 3));
    orbitCam(lerp(PORT ? 30 : 22, PORT ? 24 : 17, u), lerp(.5, .38, u), lerp(2.05, 2.45, u), V(PORT ? 0 : .6, 0, 0)); };

  // 6) Bir yorug'lik kuni: Yer → Voyager signal impulsi + soat
  const ldG = addGroup(new THREE.Group());
  const ldDir = (PORT ? V(.42, 1, -.15) : V(1, .14, -.2)).normalize(), LL = 10, ldP0 = ldDir.clone().multiplyScalar(-LL / 2), ldP1 = ldDir.clone().multiplyScalar(LL / 2);
  const ldPath = line(0x9fd8ff, .18), ldLit = line(0xbfe6ff, .85); ldG.add(ldPath, ldLit);
  const pulse = sprite(0xd8f2ff, .55), halo = sprite(0x7fc8ff, 1.6), vMark = sprite(0xffe3b0, .3); ldG.add(pulse, halo, vMark);
  const probeLD = new THREE.Group(); ldG.add(probeLD);
  const cv = document.createElement('canvas'); cv.width = 640; cv.height = 200; const g2 = cv.getContext('2d'); const ctex = new THREE.CanvasTexture(cv); ctex.colorSpace = THREE.SRGBColorSpace;
  const clock = new THREE.Sprite(new THREE.SpriteMaterial({ map: ctex, transparent: true, depthTest: false, depthWrite: false })); clock.renderOrder = 10; ldG.add(clock);
  let lastClock = '';
  const drawClock = (txt) => { if (txt === lastClock) return; lastClock = txt; g2.clearRect(0, 0, 640, 200);
    g2.fillStyle = 'rgba(200,225,255,.75)'; g2.font = '600 30px sans-serif'; g2.textAlign = 'center'; g2.fillText('LIGHT TRAVEL TIME', 320, 48);
    g2.fillStyle = '#ffffff'; g2.font = '300 118px monospace'; g2.fillText(txt, 320, 172); ctex.needsUpdate = true; };
  SCN.light_day = (u, t) => { show(ldG, earthG); earths.forEach((e, i) => e.visible = i == 0); earthG.position.set(0, 0, 0);
    const e = earths[0]; e.position.copy(ldP0); e.scale.setScalar(.42); e.rotation.y = t * .1;
    if (!probeLD.children.length) probeLD.add(probe); probe.position.copy(ldP1); probe.rotation.set(.1, -1.9 + t * .01, 0); probe.scale.setScalar(1.6);
    setLine(ldPath, ldP0, ldP1); const k = sm(.04, .96, u); const pp = ldP0.clone().lerp(ldP1, k); setLine(ldLit, ldP0, pp);
    pulse.position.copy(pp); halo.position.copy(pp); halo.scale.setScalar(1.4 + .3 * Math.sin(t * 6)); vMark.position.copy(ldP1); vMark.material.opacity = .4 + .6 * sm(.92, 1, k);
    const mins = Math.round(k * 24 * 60); drawClock(String(Math.floor(mins / 60)).padStart(2, '0') + ':' + String(mins % 60).padStart(2, '0'));
    const mid = V(0, 0, 0), dist = PORT ? 13.5 : 13; const cp = V(lerp(-.8, .8, u), lerp(1.2, 2, u), dist);
    look(cp, mid);
    const fwd = mid.clone().sub(cp).normalize(), up = cam.up.clone(); const right = fwd.clone().cross(up).normalize(); const up2 = right.clone().cross(fwd).normalize();
    clock.position.copy(cp).add(fwd.multiplyScalar(6)).add(up2.multiplyScalar(PORT ? 3.2 : 1.55)); clock.scale.set(PORT ? 2.6 : 2.2, PORT ? .81 : .69, 1); };
  // vgr_probe boshqa sahnalarda zondni o'z guruhiga qaytaradi
  for (const n of ['vgr_probe', 'vgr_depart', 'vgr_back']) { const f = SCN[n]; SCN[n] = (u, t, lt) => { if (probe.parent !== vgr) vgr.add(probe); probe.scale.setScalar(1); f(u, t, lt); }; }
}
