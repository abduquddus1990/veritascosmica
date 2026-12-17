# 3D sahnalar katalogi (solar/space.html)

Har sahna: `SCN.nom(u, t, lt)` — `u` 0→1 sahna ichidagi progress, `t` umumiy vaqt (s). Bir xil `scene` nomli ketma-ket bo'limlar bitta uzluksiz kadrga birlashadi (kamera to'xtamaydi). Sahnalar orasida 0,22 s qora o'tish.
Vertikal (9:16) avtomatik: FOV kengayadi. Sinov: `solar/space.html?scene=<nom>&u=0.5`.

## Tayyor sahnalar
| Nom | Nima ko'rinadi | Qachon ishlatish |
|---|---|---|
| `jup_reveal` | sayyora yaqindan, kamera aylanib orqadagi Quyoshni ochadi | hook, final, epizod boshlanishi |
| `jup_close` | sayyora sirti, bulut kamarlari oqadi, sekin yaqinlashish | tushuntirish fonida, re-hook |
| `bary_wide` | Quyosh + sayyora umumiy massa markazi atrofida, chiziq + nuqta | orbitalar, massa, gravitatsiya |
| `sun_limb` | Quyosh sirti yaqindan, nuqta atrofida tebranish izi | Quyosh, yulduz harakati |
| `star_doppler` | uzoq yulduz ko'k↔qizil rangga o'zgaradi | ekzosayyoralar, spektr, Doppler |
| `comet_sling` | kometa sayyora yonidan gravitatsiya bilan burilib o'tadi (traektoriya) | kometalar, gravitatsion manyovr |
| `sl9_train` | bo'laklar qatori sayyoraga urilib chaqnaydi, chandiq qoladi | to'qnashuvlar, meteoritlar |
| `sl9_scar` | sirtdagi qora chandiqlar + masshtab uchun Yer | zarba oqibati, o'lcham taqqoslash |
| `disk_tack` | yosh Quyosh, protoplanetar disk, gigant sayyora ichkariga suzadi | Quyosh tizimi paydo bo'lishi |
| `disk_tack2` | ikki gigant tashqariga qaytadi | migratsiya, rezonans |
| `disk_mars` | asteroid kamari, Yer va kichik Mars ajratib ko'rsatiladi | sayyoralar tarixi |
| `cloud_dive` | bulutlar ichiga sho'ng'ish, chaqmoqlar | atmosfera, bo'ronlar |
| `mushballs` | qorong'i bulut ichida yog'ayotgan do'llar + chaqmoq | yog'ingarchilik, ichki qatlamlar |
| `core_fuzzy` | sayyora kesigi: qatlamlar, yadro | ichki tuzilma (har qanday sayyora) |
| `grs_close` | ulkan girdob (Katta qizil dog') yaqindan | bo'ronlar, girdoblar |
| `grs_earths` | girdob ustida Yer(lar) — masshtab | o'lcham taqqoslash |
| `europa` | muzli yo'ldosh old planda, orqada gigant sayyora | yo'ldoshlar, muz okeanlari |

Teksturalar (`solar/assets/`): jupiter, saturn (+saturn_ring.png), mars, mercury, venus, neptune, moon, sun, earth-blue-marble (+clouds, topology), milkyway.

## Yangi sahna qo'shish: `episodes/<seriya>/scenes.js`
```js
// ctx: THREE, S, cam, SCN, show, look, orbitCam, sm, lerp, V, rnd, tex, NOISE, PORT, ASP,
//      jup, jupU, jupG, resetJ, worldUV, faceUV, sunG, sun, sunGlow, mkGlow, sprite, ring, line, setLine,
//      earths, earthG, europa, addGroup(g), setPlanetTexture(url)
export default async function (ctx) {
  const { THREE, SCN, show, orbitCam, lerp, V, tex, addGroup, jupG, resetJ, setPlanetTexture } = ctx;
  await setPlanetTexture('assets/saturn.jpg');   // asosiy sayyora endi Saturn (2-argument true = Yupiterning qizil dog'i effekti)
  const ringTex = await tex('assets/saturn_ring.png');
  const g = new THREE.RingGeometry(1.25, 2.3, 256, 1);
  const pos = g.attributes.position, uv = g.attributes.uv;                 // halqa teksturasi radial: uv.x = radius
  for (let i = 0; i < pos.count; i++) { const r = Math.hypot(pos.getX(i), pos.getY(i)); uv.setXY(i, (r - 1.25) / 1.05, 0.5); }
  const rings = addGroup(new THREE.Mesh(g, new THREE.MeshBasicMaterial({ map: ringTex, transparent: true, side: THREE.DoubleSide })));
  rings.rotation.x = -Math.PI / 2 + 0.47;
  SCN.saturn_rings = (u, t) => {                              // yangi sahna nomi — JSON'da "scene":"saturn_rings"
    show(jupG, rings); resetJ();
    orbitCam(lerp(5, 3.2, u), lerp(0.35, 0.15, u), lerp(0.4, 1.1, u));
  };
}
```
Qoidalar: faqat `u` va `t` dan hisobla (tasodif — `ctx.rnd`, urug'li); har sahnada `show(...)` bilan kerakli guruhlarni yoq; kamera har doim harakatda bo'lsin; yangi sahnani push qilishdan oldin 3 ta kadr (u=0.1, 0.5, 0.9) render qilib ko'z bilan tekshir.
