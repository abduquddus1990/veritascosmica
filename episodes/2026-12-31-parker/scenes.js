// Parker Solar Probe — Touching the Sun: epizodga xos sahnalar
// psp_hero · psp_shield · psp_orbits · psp_venus · psp_corona · psp_switch · psp_earth
// Hammasi illyustratsiya, masshtabda emas (zond kattalashtirilgan).
export default async function (ctx) {
  const { THREE, SCN, show, look, orbitCam, sm, lerp, V, rnd, tex, NOISE, PORT, jupU,
    sunG, sun, sunGlow, sprite, ring, dotTex, earths, earthG, addGroup, bloom } = ctx;
  const venusTex = await tex('assets/venus.jpg');
  const SUNC = (p, s, g) => { sunG.position.copy(p); sun.scale.setScalar(s); sunGlow.scale.setScalar(g); };

  // ---------------- Parker zondi (1 birlik ≈ 1 m; +z = issiqlik qalqoni Quyoshga qaraydi)
  const M = (c, r = .55, m = .12) => new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: m, side: THREE.DoubleSide });
  const shieldFront = new THREE.MeshStandardMaterial({ color: 0x3a3330, roughness: .7, metalness: 0, emissive: new THREE.Color(1, .36, .08), emissiveIntensity: 0 });
  const probe = new THREE.Group();
  {
    const sh = new THREE.Mesh(new THREE.CylinderGeometry(1.2, 1.2, .115, 6), [M(0x8a8a8a, .8, .05), shieldFront, M(0x9a9a9a, .8, .05)]);
    sh.rotation.x = Math.PI / 2; sh.position.z = .9; probe.add(sh);                                  // olti burchakli qalqon, 2,4 m
    for (let k = 0; k < 6; k++) { const a = k / 6 * Math.PI * 2; const s = new THREE.Mesh(new THREE.CylinderGeometry(.02, .02, .75, 6), M(0x999999, .4, .7));
      s.position.set(Math.cos(a) * .55, Math.sin(a) * .55, .5); s.rotation.x = Math.PI / 2; s.rotation.z = a; probe.add(s); }   // tirgaklar
    const bus = new THREE.Mesh(new THREE.CylinderGeometry(.55, .55, .9, 8), M(0xc9a24e, .4, .25)); bus.rotation.x = Math.PI / 2; bus.position.z = -.1; probe.add(bus);   // oltin izolyatsiya
    const top = new THREE.Mesh(new THREE.CylinderGeometry(.5, .5, .02, 8), M(0x222222, .6, .4)); top.rotation.x = Math.PI / 2; top.position.z = -.56; probe.add(top);
    for (const sx of [-1, 1]) {                                                                           // quyosh panellari (soya ichida, burchakli)
      const arm = new THREE.Mesh(new THREE.BoxGeometry(.5, .05, .05), M(0x888888, .4, .7)); arm.position.set(sx * .78, 0, .05); probe.add(arm);
      const pn = new THREE.Mesh(new THREE.BoxGeometry(.55, .02, .7), M(0x26386e, .3, .2)); pn.position.set(sx * 1.28, 0, -.05); pn.rotation.z = sx * .5; probe.add(pn);
    }
    const boom = new THREE.Mesh(new THREE.CylinderGeometry(.015, .015, 3.2, 6), M(0x9a9a9a, .4, .6)); boom.rotation.x = Math.PI / 2; boom.position.z = -2.2; probe.add(boom);  // magnitometr
    const dish = new THREE.Mesh(new THREE.SphereGeometry(.22, 24, 12, 0, Math.PI * 2, 0, 1.1), M(0xdddddd, .5, .2)); dish.position.set(.35, .4, -.62); dish.rotation.x = -Math.PI / 2; probe.add(dish);
  }
  const fill = new THREE.DirectionalLight(0x8fb0e8, .7);
  const psp = addGroup(new THREE.Group()); psp.add(probe, fill);
  const aim = (p, target) => { probe.position.copy(p); probe.lookAt(target); };   // +z → Quyosh

  // ---------------- korona: kameraga qaragan nurli "streamer"lar (billboard shader, radiusga nisbiy)
  const corU = { t: { value: 0 }, k: { value: 1 }, sz: { value: 1 } };
  const corona = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ uniforms: corU, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: `uniform float sz;varying vec2 v;void main(){v=uv*2.-1.;gl_Position=projectionMatrix*(modelViewMatrix*vec4(0,0,0,1)+vec4(position.xy*sz,0,0));}`,
    fragmentShader: `uniform float t,k;varying vec2 v;${NOISE}
     void main(){float r=length(v)*6.;if(r<.98)discard;float a=atan(v.y,v.x);
      float ray=fbm(vec2(a*4.,r*.15-t*.05))*.7+.3*fbm(vec2(a*13.,1.));ray=pow(ray,2.2)*2.2;
      float f=k*(ray*exp(-(r-1.)*.55)*.55+exp(-(r-1.)*3.5)*.6);gl_FragColor=vec4(vec3(1.,.72,.42)*f,f);}`, }));
  corona.frustumCulled = false; const corG = addGroup(new THREE.Group()); corG.add(corona);
  const setCorona = (p, R, k = 1) => { corG.position.copy(p); corU.sz.value = R * 6; corU.k.value = k; };

  // ---------------- quyosh shamoli: radial uchqunlar (Quyosh markazidan tashqariga)
  const WN = 1800, wPos = new Float32Array(WN * 3), wSeed = [];
  for (let i = 0; i < WN; i++) wSeed.push([rnd(), V(rnd() * 2 - 1, rnd() * 2 - 1, rnd() * 2 - 1).normalize(), .6 + rnd() * .8]);
  const wGeo = new THREE.BufferGeometry(); wGeo.setAttribute('position', new THREE.BufferAttribute(wPos, 3));
  const wMat = new THREE.PointsMaterial({ size: .06, map: dotTex, color: 0xffc48a, transparent: true, opacity: .8, depthWrite: false, blending: THREE.AdditiveBlending });
  const wPts = new THREE.Points(wGeo, wMat); wPts.frustumCulled = false; const windG = addGroup(new THREE.Group()); windG.add(wPts);
  // c — markaz, R0..R1 radial oraliq, cone: yo'nalish va burchak (ixtiyoriy)
  const wind = (t, c, R0, R1, sz, dir = null, cone = 1) => { wMat.size = sz;
    for (let i = 0; i < WN; i++) { const [ph, d0, sp] = wSeed[i]; let d = d0;
      if (dir) { d = dir.clone().add(d0.clone().multiplyScalar(cone)).normalize(); }
      const s = (ph + t * .07 * sp) % 1; const r = lerp(R0, R1, s); const q = c.clone().add(d.clone().multiplyScalar(r)); wPos.set([q.x, q.y, q.z], i * 3); }
    wGeo.attributes.position.needsUpdate = true; };

  // ---------------- koronal halqalar (Quyosh sirtidagi yoylar)
  const loopMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(1, .45, .12), transparent: true, opacity: .55, depthWrite: false, blending: THREE.AdditiveBlending });
  const loopsG = addGroup(new THREE.Group());
  for (let i = 0; i < 14; i++) {
    const lon = (i / 14 - .5) * .5 + (rnd() - .5) * .04, lat = (rnd() - .5) * .25, span = .02 + rnd() * .035, h = .02 + rnd() * .05, tilt = rnd() * Math.PI;
    const base = V(Math.sin(lon) * Math.cos(lat), Math.sin(lat), Math.cos(lon) * Math.cos(lat));
    const tA = V(0, 1, 0).cross(base).normalize().applyAxisAngle(base, tilt);
    const pts = []; for (let k = 0; k <= 24; k++) { const a = k / 24 * Math.PI; pts.push(base.clone().add(tA.clone().multiplyScalar(-Math.cos(a) * span)).normalize().multiplyScalar(1 + Math.sin(a) * h)); }
    loopsG.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 40, .0016 + rnd() * .0018, 6), loopMat));
  }

  // 1) HOOK / FINAL: zond butun ekranni egallagan Quyosh oldida, shamol uchqunlari yonidan o'tadi
  const BIG = V(0, -40, -420);
  SCN.psp_hero = (u, t) => { show(sunG, psp, windG, corG, loopsG);
    SUNC(BIG, 300, 360); setCorona(BIG, 300, .9); loopsG.position.copy(BIG); loopsG.scale.setScalar(300); loopsG.rotation.set(-.15, 0, 0);
    jupU.sun.value.copy(V(0, 0, -1)); aim(V(0, 0, 0), BIG); probe.rotation.z = .3 + t * .01;
    shieldFront.emissiveIntensity = .9; fill.position.set(1, .6, .8); fill.intensity = .8;
    wind(t, BIG, 300, 470, PORT ? .07 : .05);
    const az = lerp(.55, 1.05, sm(0, 1, u)); const r = lerp(PORT ? 7.5 : 6.2, PORT ? 6.3 : 5.0, u);
    look(V(Math.sin(az) * r, lerp(.9, 1.4, u), Math.cos(az) * r * .9 + 1.5), V(PORT ? 0 : -1.2, lerp(-.4, -.8, u), -2.5)); };

  // 2) QALQON: oldidan (qizigan oq-to'q sariq) orqasiga (soya, sovuq) aylanib o'tish
  SCN.psp_shield = (u, t) => { show(sunG, psp, corG);
    const SP = V(0, 0, 500); SUNC(SP, 60, 70); setCorona(SP, 60, .7); jupU.sun.value.copy(V(0, 0, 1));
    aim(V(0, 0, 0), SP); probe.rotation.z = t * .03;
    const k = sm(0, 1, u); shieldFront.emissiveIntensity = 1 + .08 * Math.sin(t * 3);
    fill.position.set(-1, .8, -.6); fill.intensity = 3.2;
    const az = lerp(.7, 2.55, k); const r = PORT ? 6.2 : 5.8;
    look(V(Math.sin(az) * r, lerp(1.6, 2.2, Math.sin(k * Math.PI)), Math.cos(az) * r), V(0, 0, lerp(.4, -.6, k))); };

  // 3) ORBITALAR: 7 marta Venera yonidan o'tib, orbita Quyoshga yaqinlashadi (masshtabda emas)
  const AU = 6; const orbG = addGroup(new THREE.Group());
  const ell = (q, Q, col, op) => { const a = (q + Q) / 2, e = (Q - q) / (Q + q), b = a * Math.sqrt(1 - e * e); const p = [];
    for (let i = 0; i <= 256; i++) { const E = i / 256 * Math.PI * 2; p.push(V((Math.cos(E) - e) * a * AU, 0, Math.sin(E) * b * AU)); }
    const l = new THREE.Line(new THREE.BufferGeometry().setFromPoints(p), new THREE.LineBasicMaterial({ color: col, transparent: true, opacity: op, blending: THREE.AdditiveBlending, depthWrite: false })); l.userData = { a, e, b }; orbG.add(l); return l; };
  const plOrb = [ell(.387, .387, 0x9a8f80, .35), ell(.723, .723, 0xe8c27a, .45), ell(1, 1, 0x6fa8ff, .45)];
  const PO = []; for (let i = 0; i < 8; i++) PO.push(ell(lerp(.166, .046, Math.pow(i / 7, .8)), lerp(.94, .73, i / 7), 0xffa060, 0));
  const pDot = sprite(0xffffff, .35), vDot = sprite(0xffd28a, .45), eDot = sprite(0x7fb6ff, .45), mDot = sprite(0xb0a090, .25); orbG.add(pDot, vDot, eDot, mDot);
  SCN.psp_orbits = (u, t) => { show(sunG, orbG, corG); SUNC(V(0, 0, 0), .32, 2.2); setCorona(V(0, 0, 0), .32, .5); jupU.sun.value.copy(V(0, 1, 0));
    const f = u * 7.999, n = Math.floor(f), fr = f - n;
    PO.forEach((l, i) => { l.material.opacity = i < n ? .16 : i == n ? .9 : 0; });
    const { a, e, b } = PO[n].userData; const E = Math.PI + fr * Math.PI * 2;             // afeliydan boshlanadi (Venera yonida)
    pDot.position.set((Math.cos(E) - e) * a * AU, 0, Math.sin(E) * b * AU); pDot.scale.setScalar(.35 + .25 * sm(.4, .5, fr) * sm(.6, .5, fr));
    const va = Math.PI + fr * .4; vDot.position.set(Math.cos(va) * .723 * AU, 0, Math.sin(va) * .723 * AU);
    eDot.position.set(Math.cos(t * .12 + 1) * AU, 0, Math.sin(t * .12 + 1) * AU); mDot.position.set(Math.cos(t * .6) * .387 * AU, 0, Math.sin(t * .6) * .387 * AU);
    orbitCam(lerp(PORT ? 15 : 11.5, PORT ? 12 : 9.5, u), lerp(1.05, .85, u), lerp(-.6, -.3, u), V(-.6, 0, 0)); };

  // 4) VENERA: zond sayyora yonidan o'tadi, traektoriya egiladi ("tormoz")
  const venus = new THREE.Mesh(new THREE.SphereGeometry(1, 96, 64), new THREE.MeshStandardMaterial({ map: venusTex, roughness: .95, metalness: 0 }));
  const venG = addGroup(new THREE.Group()); venG.add(venus);
  const vPath = []; for (let i = 0; i <= 200; i++) { const s = i / 200 * 2 - 1; vPath.push(V(s * 4, .25 - .15 * s, 1.9 + 1.2 * s * s)); }
  const vLine = new THREE.Line(new THREE.BufferGeometry().setFromPoints(vPath), new THREE.LineDashedMaterial({ color: 0xffd9a0, transparent: true, opacity: .55, dashSize: .08, gapSize: .06 })); vLine.computeLineDistances(); venG.add(vLine);
  SCN.psp_venus = (u, t) => { show(venG, psp, sunG); const SD = V(1, .2, .5).normalize(); SUNC(SD.clone().multiplyScalar(500), 4, 30);
    jupU.sun.value.copy(SD); venus.rotation.y = t * .01; shieldFront.emissiveIntensity = .15; fill.intensity = .5; fill.position.set(-1, .5, 1);
    const k = lerp(.04, .96, u); const i = Math.round(k * 200); vLine.geometry.setDrawRange(0, i);
    const p = vPath[i].clone(); probe.scale.setScalar(.045); aim(p, sunG.position);
    const c = p.clone().add(V(PORT ? -.05 : -.25, .18, 1.25)); look(c, p.clone().lerp(V(0, 0, 0), PORT ? .4 : .15)); };

  // 5) KORONA ICHIDA: Quyosh ufqi bo'ylab uchish, halqalar va nurlar orasidan
  const CS = V(0, -305, -60);
  SCN.psp_corona = (u, t) => { show(sunG, psp, windG, corG, loopsG);
    SUNC(CS, 300, 380); setCorona(CS, 300, .3); bloom.strength = .2; loopsG.position.copy(CS); loopsG.scale.setScalar(300); loopsG.rotation.set(-1.35, .05 * t * .02, 0);
    jupU.sun.value.copy(V(0, -1, 0)); shieldFront.emissiveIntensity = 1;
    const z = lerp(10, -10, u); aim(V(.4, 3.2, z), CS); probe.rotation.z += .6; fill.position.set(-1, .4, .3); fill.intensity = 1.2;
    wind(t, CS, 302, 360, PORT ? .09 : .07);
    look(V(lerp(-7.5, -6, u), lerp(4.6, 4.0, u), z + 3), V(.4, 3.6, z - 1.5)); };

  // 6) SWITCHBACK: magnit chiziqlari Z shaklida burilib, shamol bilan oqadi
  const FLN = 34, FP = 220, flines = [];
  const flG = addGroup(new THREE.Group());
  for (let i = 0; i < FLN; i++) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(FP * 3), 3));
    const m = new THREE.Line(g, new THREE.LineBasicMaterial({ color: new THREE.Color().setHSL(.08 + .05 * rnd(), .9, .6), transparent: true, opacity: .75, blending: THREE.AdditiveBlending, depthWrite: false }));
    const th = (rnd() - .5) * 1.1, ph = (rnd() - .5) * .9; m.frustumCulled = false; m.userData = { d: V(Math.cos(th) * Math.cos(ph), Math.sin(ph), Math.sin(th) * Math.cos(ph)), ph0: rnd(), kink: rnd() < .8 };
    flG.add(m); flines.push(m); }
  const SWS = V(-7, 0, 0);
  SCN.psp_switch = (u, t) => { show(sunG, flG, psp, corG); SUNC(SWS, 1.3, 9); setCorona(SWS, 1.3, .8); jupU.sun.value.copy(V(-1, 0, 0));
    flines.forEach(l => { const { d, ph0, kink } = l.userData; const pos = l.geometry.attributes.position; const up = V(0, 1, 0).cross(d).normalize().cross(d).normalize();
      const s0 = 1.5 + ((ph0 + t * .05) % 1) * 13, w = 1.25;
      for (let k = 0; k < FP; k++) { let s = 1.4 + k / FP * 14, h = 0; const x = (s - s0) / w;
        if (kink && Math.abs(x) < 1) { s = s0 + w * (x - 1.9 * Math.sin(Math.PI * x) / Math.PI); h = w * .55 * Math.sin(Math.PI * x); }
        const q = SWS.clone().add(d.clone().multiplyScalar(s)).add(up.clone().multiplyScalar(h)); pos.setXYZ(k, q.x, q.y, q.z); }
      pos.needsUpdate = true; });
    probe.scale.setScalar(.4); aim(V(2.2, .5, .6), SWS); shieldFront.emissiveIntensity = .5; fill.intensity = .6; fill.position.set(1, 1, 1);
    orbitCam(lerp(PORT ? 13 : 11, PORT ? 11 : 9, u), lerp(.35, .22, u), lerp(1.25, 1.55, u), V(lerp(-1, .5, u), 0, 0)); };

  // 7) YER: quyosh shamoli Yer magnit qalqoniga urilib, qutblarda shafaq
  const aurG = addGroup(new THREE.Group());
  const aurM = new THREE.MeshBasicMaterial({ color: 0x46ff9a, transparent: true, opacity: .5, blending: THREE.AdditiveBlending, depthWrite: false });
  for (const sy of [1, -1]) { const a = new THREE.Mesh(new THREE.TorusGeometry(.42, .03, 8, 96), aurM); a.rotation.x = Math.PI / 2; a.position.y = sy * .9; aurG.add(a); }
  SCN.psp_earth = (u, t) => { show(earthG, windG, aurG, sunG, corG); SUNC(V(-400, 30, -150), 8, 40); setCorona(V(-400, 30, -150), 8, .6); earths.forEach((e, i) => e.visible = i == 0); const e = earths[0];
    earthG.position.set(0, 0, 0); e.position.set(0, 0, 0); e.scale.setScalar(1); e.rotation.y = 1.4 + t * .03;
    aurM.opacity = .35 + .15 * Math.sin(t * 2.2); aurG.rotation.z = .4;
    for (let i = 0; i < WN; i++) { const [ph, d0, sp] = wSeed[i]; const s = (ph + t * .08 * sp) % 1; const y = d0.y * 2.2, z = d0.z * 2.2;
      let x = lerp(-9, 6, s); const rr = Math.hypot(y, z) + .001; const push = Math.max(0, 2.1 - Math.hypot(x, rr)) ;
      const k = 1 + push * 1.2 / rr; wPos.set([x, y * k, z * k], i * 3); }
    wGeo.attributes.position.needsUpdate = true; wMat.size = .07;
    orbitCam(lerp(PORT ? 6 : 5, PORT ? 5 : 4.2, u), lerp(.25, .15, u), lerp(1.9, 2.2, u), V(-.4, 0, 0)); };

  // korona vaqti (deterministik)
  Object.keys(SCN).filter(n => n.startsWith('psp_')).forEach(n => { const f = SCN[n]; SCN[n] = (u, t, lt) => { corU.t.value = t; bloom.strength = .45; probe.scale.setScalar(1); f(u, t, lt); }; });
}
