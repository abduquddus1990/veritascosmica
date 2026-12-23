// Saturn's Rings Are Raining Away: epizodga xos sahnalar
// sat_hero · ring_skim · ring_edge · ring_rain (+Cassini) · ring_fade / ring_form
export default async function (ctx) {
  const { THREE, SCN, show, look, orbitCam, sm, lerp, V, rnd, tex, PORT, jupG, jupU, jup, resetJ,
    sunG, sun, sunGlow, sprite, dotTex, addGroup, cam, setPlanetTexture } = ctx;
  await setPlanetTexture('assets/saturn.jpg');
  const ringTex = await tex('assets/saturn_ring.png');

  // kamera near: halqa bo'laklari uchun juda yaqin; boshqa sahnalarda asl qiymat
  const setNear = (n) => { if (cam.near !== n) { cam.near = n; cam.updateProjectionMatrix(); } };
  for (const k of Object.keys(SCN)) { const f = SCN[k]; SCN[k] = (...a) => { setNear(.01); return f(...a); }; }

  // ---------------- halqalar (tekstura: r 1.21–2.35 Saturn radiusi; C, B, Kassini bo'shlig'i, A)
  const R0 = 1.21, R1 = 2.35;
  const ringU = { map: { value: ringTex }, sun: { value: V(1, .3, .4).normalize() }, op: { value: 1 }, gain: { value: 2.1 } };
  const ringMat = new THREE.ShaderMaterial({ uniforms: ringU, transparent: true, depthWrite: false, side: THREE.DoubleSide,
    vertexShader: `varying vec3 vW;varying float vR;void main(){vR=length(position.xy);vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
    fragmentShader: `uniform sampler2D map;uniform vec3 sun;uniform float op,gain;varying vec3 vW;varying float vR;
     void main(){float f=(vR-${R0})/${(R1 - R0).toFixed(3)};if(f<0.||f>1.)discard;vec4 c=texture2D(map,vec2(f,.5));
      float b=dot(vW,sun);float d=length(vW-b*sun);float sh=b<0.?mix(.05,1.,smoothstep(.97,1.03,d)):1.;   // sayyora soyasi
      float side=(cameraPosition.y*sun.y>0.)?1.:.5;                                                          // yoritilmagan tomon xiraroq
      vec3 col=c.rgb*gain*sh*side*vec3(1.05,1.,.93);gl_FragColor=vec4(col,c.a*op);}` });
  const rg = new THREE.RingGeometry(R0, R1, 512, 6);
  const rings = new THREE.Mesh(rg, ringMat); rings.rotation.x = -Math.PI / 2; rings.renderOrder = 2;
  const satG = addGroup(new THREE.Group()); satG.add(rings);
  const SUN = V(.62, .28, -.73).normalize();   // kameraga nisbatan yon tomondan: terminator + halqadagi soya
  const setup = (sunDir = SUN, op = 1) => { setNear(.01); resetJ(); jupG.scale.set(1, .902, 1); jupU.sun.value.copy(sunDir); ringU.sun.value.copy(sunDir); ringU.op.value = op; };

  // 1) qahramon kadr: Saturn va halqalar, kamera sekin aylanadi
  SCN.sat_hero = (u, t) => { show(jupG, satG); setup(); jup.rotation.y = t * .03;
    orbitCam(lerp(PORT ? 5.6 : 6.4, PORT ? 4.6 : 5.4, sm(0, 1, u)), lerp(.42, .3, u), lerp(.15, .55, u)); };

  // 2) halqa ichida past parvoz: muz bo'laklari (Illustration)
  const CN = 4200, A0 = 2.2, SPAN = .16, RC = 1.86;
  const chunkGeo = new THREE.IcosahedronGeometry(1, 1);
  { const p = chunkGeo.attributes.position; for (let i = 0; i < p.count; i++) { const v = V(p.getX(i), p.getY(i), p.getZ(i)); const k = .75 + .5 * Math.abs(Math.sin(v.x * 7.1 + v.y * 3.3 + v.z * 5.7)); p.setXYZ(i, v.x * k, v.y * k * .85, v.z * k); } chunkGeo.computeVertexNormals(); }
  const chunks = new THREE.InstancedMesh(chunkGeo, new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .9, metalness: 0, emissive: 0x1a2430, emissiveIntensity: .2, flatShading: true }), CN);
  { const c = new THREE.Color(); for (let i = 0; i < CN; i++) { const g = .62 + rnd() * .3; c.setRGB(g * .97, g * .96, g * .93 + .03); chunks.setColorAt(i, c); } }
  const cs = []; for (let i = 0; i < CN; i++) { const s = .00012 + Math.pow(rnd(), 4) * .0015; cs.push([RC + (rnd() - .5) * .14, A0 + rnd() * SPAN, (rnd() - .5) * .0045, s, rnd() * 6.3, rnd() * 6.3, .2 + rnd()]); }
  const skimG = addGroup(new THREE.Group()); skimG.add(chunks);
  const fill = new THREE.DirectionalLight(0xa8c4ff, .35); fill.position.set(0, -1, 0); skimG.add(fill);
  const dm = new THREE.Object3D();
  const layChunks = (t) => { for (let i = 0; i < CN; i++) { const [r, a, y, s, rx, ry, sp] = cs[i]; dm.position.set(Math.cos(a) * r, y, Math.sin(a) * r); dm.rotation.set(rx + t * .15 * sp, ry + t * .1 * sp, 0); dm.scale.setScalar(s); dm.updateMatrix(); chunks.setMatrixAt(i, dm.matrix); } chunks.instanceMatrix.needsUpdate = true; };
  SCN.ring_skim = (u, t) => { show(jupG, satG, skimG); const a = A0 + lerp(.015, .07, u);
    const out = V(Math.cos(a), 0, Math.sin(a)), tan = V(-Math.sin(a), 0, Math.cos(a));
    setup(out.clone().multiplyScalar(.6).add(tan.clone().multiplyScalar(.55)).add(V(0, .45, 0)).normalize()); ringU.op.value = .55; setNear(.0003); jup.rotation.y = t * .03; layChunks(t);
    const h = lerp(.0055, .0085, u) + .0006 * Math.sin(t * .7);
    const p = out.clone().multiplyScalar(RC + .004 * Math.sin(t * .3)).add(V(0, h, 0));
    const tg = p.clone().add(tan.clone().multiplyScalar(.06)).add(out.clone().multiplyScalar(PORT ? lerp(-.075, -.09, u) : lerp(-.035, -.05, u))).add(V(0, PORT ? lerp(.001, .002, u) : lerp(-.0035, -.002, u), 0));
    look(p, tg); };

  // 3) qirradan: halqalar ingichka chiziqqa aylanadi
  SCN.ring_edge = (u, t) => { show(jupG, satG); setup(); jup.rotation.y = t * .03;
    orbitCam(lerp(PORT ? 5.4 : 6.2, PORT ? 4.8 : 5.6, u), lerp(.32, .0035, sm(0, .85, u)), lerp(-.1, .2, u)); };

  // 4) halqa yomg'iri: magnit chiziqlari bo'ylab muz zarralari o'rta kengliklarga; ekvatorga oqim; Kassini parvozi
  const rainG = addGroup(new THREE.Group());
  const FL = [];  // [L, phi, hem]
  for (let k = 0; k < 14; k++) for (const hem of [1, -1]) FL.push([1.45 + (k % 4) * .17, k / 14 * Math.PI * 2 + .2, hem]);
  const flPt = (L, ph, hem, s) => { const lm = Math.acos(Math.sqrt(1 / L)) * s; const r = L * Math.cos(lm) ** 2; return V(Math.cos(ph) * Math.cos(lm) * r, hem * Math.sin(lm) * r * .902, Math.sin(ph) * Math.cos(lm) * r); };
  FL.forEach(([L, ph, hem]) => { const pts = []; for (let i = 0; i <= 48; i++) pts.push(flPt(L, ph, hem, i / 48));
    rainG.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), new THREE.LineBasicMaterial({ color: 0x7fb4ff, transparent: true, opacity: .22, depthWrite: false }))); });
  const RN = 3400, rP = new Float32Array(RN * 3), rC = new Float32Array(RN * 3), rS = [];
  for (let i = 0; i < RN; i++) rS.push([Math.floor(rnd() * FL.length), rnd(), .5 + rnd() * .8, rnd()]);
  const rGeo = new THREE.BufferGeometry(); rGeo.setAttribute('position', new THREE.BufferAttribute(rP, 3)); rGeo.setAttribute('color', new THREE.BufferAttribute(rC, 3));
  rainG.add(new THREE.Points(rGeo, new THREE.PointsMaterial({ size: .028, map: dotTex, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })));
  const cassG = new THREE.Group(); rainG.add(cassG);
  const cPts = [], CD = V(Math.cos(1.1), 0, Math.sin(1.1)); const conic = (th) => { const r = 1.995 / (1 + .9 * Math.cos(th)); return CD.clone().multiplyScalar(Math.cos(th) * r).add(V(0, Math.sin(th) * r, 0)); };
  for (let i = 0; i <= 200; i++) cPts.push(conic(lerp(-2.25, 2.25, i / 200)));
  const cLine = new THREE.Line(new THREE.BufferGeometry().setFromPoints(cPts), new THREE.LineDashedMaterial({ color: 0xffe2a8, transparent: true, opacity: .55, dashSize: .08, gapSize: .05, depthWrite: false })); cLine.computeLineDistances(); cassG.add(cLine);
  const cDot = sprite(0xfff2d0, .14); cassG.add(cDot);
  const rain = (t, eq) => { for (let i = 0; i < RN; i++) { const [l, ph0, sp, sh] = rS[i]; const s = (ph0 + t * .09 * sp) % 1;
      let q, f;
      if (i < RN * (1 - eq)) { const [L, ph, hem] = FL[l]; q = flPt(L, ph + (sh - .5) * .05, hem, s); f = .25 + .75 * Math.sin(Math.PI * s); }
      else { const r = lerp(1.24, 1.0, s), a = sh * 6.283 + s * 2.5; q = V(Math.cos(a) * r, (sh - .5) * .006, Math.sin(a) * r); f = .9 * (1 - s * .4); }
      rP.set([q.x, q.y, q.z], i * 3); rC.set([f * .6, f * .8, f * 1.1], i * 3); }
    rGeo.attributes.position.needsUpdate = true; rGeo.attributes.color.needsUpdate = true; };
  SCN.ring_rain = (u, t) => { show(jupG, satG, rainG); setup(SUN, .55); jup.rotation.y = t * .03; cassG.visible = false; rain(t, .12);
    orbitCam(lerp(PORT ? 4.6 : 5.0, PORT ? 3.9 : 4.3, sm(0, 1, u)), lerp(.22, .3, u), lerp(.7, 1.0, u)); };
  SCN.cassini_dive = (u, t) => { show(jupG, satG, rainG); setup(SUN, .9); jup.rotation.y = t * .03; cassG.visible = true; rain(t, 1);
    const th = lerp(-1.3, 1.1, sm(0, 1, u)); cDot.position.copy(conic(th)); cDot.scale.setScalar((PORT ? .13 : .18) + .02 * Math.sin(t * 6));
    const k = sm(0, 1, u); orbitCam(lerp(PORT ? 3.9 : 3.9, PORT ? 3.0 : 3.0, k), lerp(.12, .05, k), lerp(.55, .85, k), V(0, 0, 0).lerp(conic(th), .45)); };

  // 5) halqalar xiralashadi (kelajak) / paydo bo'ladi (o'tmish)
  SCN.ring_fade = (u, t) => { show(jupG, satG); setup(SUN, 1 - sm(.12, .88, u)); jup.rotation.y = t * .03;
    orbitCam(lerp(PORT ? 5.4 : 6.0, PORT ? 4.7 : 5.2, u), lerp(.3, .24, u), lerp(-.2, .2, u)); };
  SCN.ring_form = (u, t) => { show(jupG, satG); setup(SUN, sm(.12, .88, u)); jup.rotation.y = t * .03;
    orbitCam(lerp(PORT ? 5.6 : 6.2, PORT ? 4.8 : 5.4, u), lerp(.36, .28, u), lerp(-.6, -.2, u)); };
}
