// Réacteur à double flux dessiné en code (schéma original, aucun modèle réel).
// Axe = X (l'air va de gauche à droite). Angle 0 = dessus, π/2 = vers la caméra.
// Script classique (pas de module) pour que la page s'ouvre aussi d'un double-clic.
window.creerReacteur = function (THREE) {
  const PI = Math.PI, groupe = new THREE.Group();
  const RETIRE = [-PI / 4, 3 * PI / 4];                 // quartier avant-haut découpé
  const garde = t => { const a = ((t - RETIRE[0]) % (2 * PI) + 2 * PI) % (2 * PI); return a > RETIRE[1] - RETIRE[0]; };
  const metal = (color, o = {}) => new THREE.MeshStandardMaterial({ color, metalness: .85, roughness: .34, side: THREE.DoubleSide, ...o });
  const M = {
    peau: metal(0xe6eaf0, { metalness: .25, roughness: .42 }), levre: metal(0xf4f6fa, { metalness: 1, roughness: .12 }),
    coupe: metal(0x5c1f1a, { metalness: 0, roughness: 1 }), carter: metal(0x77808d), aube: metal(0xc9d1dc, { roughness: .24 }),
    titane: metal(0x8fa0b8), acier: metal(0x6b7484), chaud: metal(0xb98a5e, { roughness: .42 }),
    tuyau: metal(0xa9863f, { roughness: .3 }), sombre: metal(0x3a414d, { roughness: .55 })
  };
  const ajouter = (geo, mat, parent = groupe) => { const m = new THREE.Mesh(geo, mat); parent.add(m); return m; };
  const tour = (profil, segments, debut, longueur) => {
    const g = new THREE.LatheGeometry(profil.map(([x, r]) => new THREE.Vector2(r, x)), segments, debut, longueur);
    g.rotateZ(-PI / 2); return g;
  };
  // Pièce creuse à paroi épaisse : surface de révolution + les deux faces de coupe.
  const coque = (profil, mat, ouverture = PI, tranche = M.coupe) => {
    const t0 = PI / 4 + ouverture / 2, t1 = t0 + 2 * PI - ouverture, ferme = [...profil, profil[0]];
    ajouter(tour(ferme, 96, t0 - PI / 2, t1 - t0), mat);
    const forme = new THREE.Shape(profil.map(([x, r]) => new THREE.Vector2(x, r)));
    for (const t of [t0, t1]) { const g = new THREE.ShapeGeometry(forme); g.rotateX(t); ajouter(g, tranche); }
  };
  const plein = (profil, mat, parent = groupe) => ajouter(tour(profil, 64, 0, 2 * PI), mat, parent);
  const arc = (x, r, epais, mat, ouverture = PI) => {
    const g = new THREE.TorusGeometry(r, epais, 10, 96, 2 * PI - ouverture);
    g.rotateZ(PI / 4 + ouverture / 2 + PI / 2); g.rotateY(PI / 2); g.translate(x, 0, 0); ajouter(g, mat);
  };

  // Une aube : profil d'aile empilé du moyeu au bout, avec vrillage et flèche.
  function aube(r0, r1, c0, c1, calage0, calage1, fleche = 0) {
    const N = 14, S = 9, sommets = [], faces = [];
    for (let j = 0; j <= S; j++) {
      const s = j / S, r = r0 + (r1 - r0) * s, c = c0 + (c1 - c0) * Math.sin(s * PI / 2);
      const b = calage0 + (calage1 - calage0) * s, ep = c * (.07 - .045 * s);
      for (let i = 0; i < N; i++) {
        const u = i / N * 2 * PI, a = Math.cos(u) / 2;
        const t = c * .09 * (1 - 4 * a * a) + Math.sin(u) * ep * Math.sqrt(Math.max(0, .5 - a));
        sommets.push(fleche * s * s + a * c * Math.cos(b) - t * Math.sin(b), r, a * c * Math.sin(b) + t * Math.cos(b));
      }
    }
    for (let j = 0; j < S; j++) for (let i = 0; i < N; i++) {
      const p = j * N + i, q = j * N + (i + 1) % N;
      faces.push(p, p + N, q, q, p + N, q + N);
    }
    for (let i = 1; i < N - 1; i++) faces.push(S * N, S * N + i + 1, S * N + i);
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(sommets, 3));
    g.setIndex(faces); g.computeVertexNormals(); return g;
  }
  // Une couronne d'aubes. Les aubes fixes (redresseurs) ne sont gardées que hors de la découpe.
  function couronne(x, geo, n, mat, parent = groupe, fixe = false) {
    const angles = [...Array(n).keys()].map(i => i / n * 2 * PI).filter(t => !fixe || garde(t));
    const m = new THREE.InstancedMesh(geo, mat, angles.length), o = new THREE.Object3D();
    angles.forEach((t, i) => { o.position.set(x, 0, 0); o.rotation.x = t; o.updateMatrix(); m.setMatrixAt(i, o.matrix); });
    parent.add(m); return m;
  }

  // Nacelle et lèvre d'entrée
  coque([[-3.5,1.68],[-3.42,1.82],[-3.1,1.9],[-2.2,1.94],[-.9,1.9],[.2,1.8],[1.1,1.62],[1.1,1.57],[.2,1.68],[-.9,1.66],
         [-2.2,1.63],[-2.9,1.6],[-3.3,1.6],[-3.45,1.62]], M.peau, PI * 1.08);
  arc(-3.49, 1.68, .055, M.levre, PI * 1.08);
  // Carter du cœur, bec de séparation, tuyère
  coque([[-2.42,.86],[-2.3,.92],[-1.6,.87],[-1.3,.84],[-.1,.76],[.1,.84],[.9,.86],[1.2,.78],[2.35,.98],[2.6,.95],
         [2.6,.9],[2.35,.89],[1.2,.72],[.9,.8],[.1,.76],[-.1,.66],[-1.3,.76],[-1.6,.84],[-2.3,.87]], M.carter);
  coque([[2.6,.96],[3.25,.72],[3.25,.69],[2.6,.89]], M.sombre);
  plein([[2.38,0],[2.38,.42],[2.75,.38],[3.55,0]], M.sombre);
  for (const [x, r] of [[-1.55,.89],[-1,.83],[-.45,.8],[.1,.86],[.9,.88],[1.5,.85],[2.35,1]]) arc(x, r, .022, M.acier);

  // Corps basse pression (soufflante, compresseur BP, turbine BP) et corps haute pression
  const bp = new THREE.Group(), hp = new THREE.Group(); groupe.add(bp, hp);
  plein([[-3.55,0],[-3.4,.17],[-3.15,.34],[-2.95,.45],[-2.6,.47],[-2.6,0]], M.sombre, bp);
  const spirale = []; for (let i = 0; i <= 60; i++) { const s = i / 60, a = s * 2.6 * PI, r = .04 + .39 * s;
    spirale.push(new THREE.Vector3(-3.54 + .58 * Math.pow(s, .8), r * Math.cos(a), r * Math.sin(a))); }
  ajouter(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(spirale), 80, .018, 6), M.levre, bp);
  couronne(-2.78, aube(.43, 1.56, .34, .56, .45, 1.12, .12), 24, M.aube, bp);
  plein([[-2.6,0],[-2.6,.47],[-1.5,.5],[-1.5,0]], M.acier, bp);
  [-2.18, -1.9, -1.62].forEach((x, i) => {
    couronne(x, aube(.47, .83 - i * .025, .15, .12, .55, .9), 40, M.titane, bp);
    couronne(x + .14, aube(.5, .86 - i * .025, .11, .11, -.45, -.6), 44, M.acier, groupe, true);
  });
  couronne(-2.25, aube(.93, 1.62, .2, .22, -.3, -.45), 44, M.acier, groupe, true);   // redresseurs du flux froid
  plein([[-1.42,0],[-1.42,.4],[-.05,.55],[-.05,0]], M.sombre, hp);
  for (let i = 0; i < 9; i++) {
    const x = -1.34 + i * .148, moyeu = .42 + i * .015, bout = .735 - i * .011;
    couronne(x, aube(moyeu, bout, .1, .085, .5, .95), 46, i % 2 ? M.titane : M.aube, hp);
    couronne(x + .074, aube(moyeu + .02, bout + .015, .065, .065, -.5, -.7), 52, M.acier, groupe, true);
  }
  couronne(.88, aube(.45, .76, .2, .2, -.6, -.8), 30, M.chaud, groupe, true);
  couronne(1.08, aube(.42, .715, .17, .14, .7, 1.05), 50, M.chaud, hp);
  plein([[.95,0],[.95,.42],[1.2,.42],[1.2,0]], M.sombre, hp);
  plein([[1.28,0],[1.28,.34],[2.38,.42],[2.38,0]], M.sombre, bp);
  [1.45, 1.71, 1.97, 2.23].forEach((x, i) => {
    couronne(x, aube(.36 + i * .015, .74 + i * .045, .15, .13, .6, 1), 48, M.chaud, bp);
    couronne(x - .13, aube(.4 + i * .015, .75 + i * .045, .11, .11, -.5, -.75), 40, M.carter, groupe, true);
  });
  plein([[-3,0],[-3,.085],[2.45,.085],[2.45,0]], M.levre, bp);                        // arbre BP
  plein([[-1.45,.16],[1.15,.16],[1.15,.2],[-1.45,.2]], M.acier, hp);                  // arbre HP

  // Chambre de combustion : deux parois, injecteurs, flamme
  coque([[.08,.66],[.25,.74],[.82,.72],[.82,.695],[.27,.715],[.11,.645]], M.chaud);
  coque([[.08,.56],[.25,.46],[.82,.45],[.82,.475],[.27,.485],[.11,.575]], M.chaud);
  for (let i = 0; i < 20; i++) {
    const t = i / 20 * 2 * PI, inj = ajouter(new THREE.CylinderGeometry(.022, .03, .24, 8), M.tuyau);
    inj.position.set(.14, .72 * Math.cos(t), .72 * Math.sin(t)); inj.rotation.x = t; inj.visible = garde(t);
  }
  const flammeMat = new THREE.MeshBasicMaterial({ color: 0xff7a18, transparent: true, opacity: .75, blending: THREE.AdditiveBlending, depthWrite: false });
  const flamme = ajouter(new THREE.TorusGeometry(.595, .085, 14, 90), flammeMat);
  flamme.rotation.y = PI / 2; flamme.position.x = .45;

  // Tuyauteries, boîtier d'accessoires, bras de soutien
  const tuyau = (points, r) => ajouter(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(points.map(
    ([x, rr, t]) => new THREE.Vector3(x, rr * Math.cos(t), rr * Math.sin(t)))), 70, r, 8), M.tuyau);
  tuyau([[-1.7,.93,3.5],[-1,.95,3.2],[-.4,.86,3.6],[.2,.95,3.4],[.8,.93,3.9]], .022);
  tuyau([[-1.9,.95,4.4],[-1.1,.92,4.1],[-.2,.9,4.5],[.6,.96,4.2],[1.5,.95,4.6]], .03);
  tuyau([[-1.6,.93,2.6],[-.9,1.05,2.9],[-.3,.9,2.7],[.2,.95,2.5]], .018);
  for (const [x, l, r] of [[-1.15,.5,.14],[-.62,.34,.11],[-.25,.26,.09]]) {
    const c = ajouter(new THREE.CylinderGeometry(r, r, l, 20), M.acier);
    c.rotation.z = PI / 2; c.position.set(x, -1.04, -.05);
  }
  for (const t of [PI, 3 * PI / 2 - .25, 3 * PI / 2 + .25]) {
    const b = ajouter(new THREE.BoxGeometry(.22, .8, .045), M.carter);
    b.position.set(-1.75, 1.26 * Math.cos(t), 1.26 * Math.sin(t)); b.rotation.x = t;
  }

  // Flux d'air : particules dont la couleur suit la température
  const N = 900, pos = new Float32Array(N * 3), col = new Float32Array(N * 3), grains = [];
  const interp = (table, x) => { let i = 1; while (i < table.length - 1 && x > table[i][0]) i++;
    const [a, va] = table[i - 1], [b, vb] = table[i]; return va + (vb - va) * Math.min(1, Math.max(0, (x - a) / (b - a))); };
  const COEUR = [[-4.4,.65],[-2.7,.66],[-1.6,.65],[-.1,.6],[.45,.59],[1.1,.57],[2.3,.62],[3.2,.56],[4.4,.55]];
  const FROID = [[-4.4,1.15],[-2.7,1.2],[-1.5,1.3],[0,1.25],[1.1,1.2],[2.6,1.1],[4.4,1.05]];
  const teinte = [[-4.4,[.3,.65,1]],[-1.4,[.35,.75,1]],[-.1,[1,.85,.35]],[.6,[1,.3,.1]],[1.5,[1,.45,.12]],[4.4,[.75,.3,.25]]];
  for (let i = 0; i < N; i++) grains.push({ x: -4.4 + Math.random() * 8.8, t: Math.random() * 2 * PI, d: Math.random() - .5, froid: i % 3 === 0 });
  const geoFlux = new THREE.BufferGeometry();
  geoFlux.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  geoFlux.setAttribute('color', new THREE.BufferAttribute(col, 3));
  const flux = new THREE.Points(geoFlux, new THREE.PointsMaterial({ size: .045, vertexColors: true, transparent: true, opacity: .85, depthWrite: false }));
  flux.frustumCulled = false; groupe.add(flux);
  function animer(dt, temps) {
    bp.rotation.x += dt * 2.2; hp.rotation.x += dt * 3.6;
    flammeMat.opacity = .65 + .2 * Math.sin(temps * 23) * Math.sin(temps * 7);
    grains.forEach((g, i) => {
      g.x += dt * (g.froid ? 1.9 : g.x > .6 ? 2.6 : 1.3); if (g.x > 4.4) g.x = -4.4;
      const r = interp(g.froid ? FROID : COEUR, g.x) + g.d * (g.froid ? .4 : .13), t = g.t + g.x * .35;
      pos.set([g.x, r * Math.cos(t), r * Math.sin(t)], i * 3);
      const k = teinte.map(v => v[0]);
      for (let c = 0; c < 3; c++) col[i * 3 + c] = g.froid ? teinte[0][1][c] : interp(k.map((x, j) => [x, teinte[j][1][c]]), g.x);
    });
    geoFlux.attributes.position.needsUpdate = geoFlux.attributes.color.needsUpdate = true;
  }
  animer(0, 0);
  return { groupe, flux, animer };
};
