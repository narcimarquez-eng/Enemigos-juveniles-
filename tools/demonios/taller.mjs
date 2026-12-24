// Movimientos de los animales de animaJS (https://github.com/maxliebscher/animaJS, MIT), sacados a fotogramas de huesos.
// La clase viene de tools/animales/hornear.mjs de Mundos 2.0; aquí se le añaden los golpes y las habilidades de los demonios.
import * as T from 'three';
import { makeAnimalMotion, makeSurface } from 'animajs';
const { makeFrame, orient } = await import(new URL('src/frame.js', new URL('./', import.meta.resolve('animajs').replace(/src\/index\.js$/, ''))));
const { smoothstep: ss, clamp, lerp } = T.MathUtils, FPS = 20;

// Fotograma = matrices de los huesos con el cuerpo ya colocado (x adelante, y arriba). Todo se compone sobre ellos.
export class Taller {
  constructor(m, v, reposo) {
    this.m = m; this.v = v; this.reposo = reposo; this.n = m.anchors.skin; this.g = m.parts[0].geo; this.suelo = makeSurface(); this.movs = {}; this.marco = makeFrame(); this.B = new T.Matrix4();
    const P = this.g.attributes.position, J = this.g.attributes.skinIndex, W = this.g.attributes.skinWeight, s = Array.from({ length: this.n }, () => [0, 0, 0, 0]);
    for (let i = 0; i < P.count; i++) for (let k = 0; k < 4; k++) { const w = W.getComponent(i, k), a = s[J.getComponent(i, k)]; if (w > 0) { a[0] += P.getX(i) * w; a[1] += P.getY(i) * w; a[2] += P.getZ(i) * w; a[3] += w; } }
    // No todos los animales traen las mismas marcas: se completan las que falten
    this.g.computeBoundingBox(); const A = (m.anchors = { ...m.anchors }), L3 = (a, b, k) => a.map((x, i) => x + (b[i] - x) * k), y0 = this.g.boundingBox.min.y;
    A.roedor = !A.jaw; A.nape ??= L3(A.neck, A.head, 0.5); A.jaw ??= L3(A.head, A.nose, 0.5).map((x, i) => x - (i === 1 ? (A.nose[0] - A.head[0]) * 0.3 : 0)); A.feet ??= A.legs.map((l) => [l.at(-1)[0], y0, l.at(-1)[2]]); A.height = (A.chest[1] - y0) * 1.2;
    this.piv = s.map(a => new T.Vector3(a[0], a[1], a[2]).multiplyScalar(1 / (a[3] || 1)));
    this.cuello = new T.Vector3().fromArray(m.anchors.neck || m.anchors.chest); this.testa = new T.Vector3().fromArray(m.anchors.head);
    this.g.computeBoundingBox(); this.alto = this.g.boundingBox.max.y - this.g.boundingBox.min.y;
    // cuánto pertenece cada hueso a la cabeza
    this.wc = this.piv.map(p => p.y < this.g.boundingBox.min.y + this.alto * 0.38 ? 0 : ss(p.x, this.cuello.x - this.alto * 0.12, lerp(this.cuello.x, this.testa.x, 0.75)));
  }
  pose(act, t, v = 0, extra) {
    const mo = this.movs[act + v] ??= makeAnimalMotion({ model: this.m, ground: this.suelo, activity: act, path: (q, o) => o.set(v * q, 0) });
    const p = mo({ seconds: t, ...extra }), f = orient(this.marco, p.up, p.forward, p.bank, p.pitch);
    this.B.makeBasis(f.forward, f.up, f.across).setPosition(p.position.x - v * t, p.position.y, p.position.z);
    return p.skin.map(q => new T.Matrix4().multiplyMatrices(this.B, q));
  }
  dif(a, b) { let s = 0; const u = new T.Vector3(), w = new T.Vector3(); for (let i = 0; i < this.n; i++) s += u.copy(this.piv[i]).applyMatrix4(a[i]).distanceTo(w.copy(this.piv[i]).applyMatrix4(b[i])); return s / this.n; }
  mezcla(a, b, k) { return a.map((A, i) => { const p = [new T.Vector3(), new T.Vector3()], q = [new T.Quaternion(), new T.Quaternion()], s = [new T.Vector3(), new T.Vector3()], C = new T.Matrix4().makeTranslation(this.piv[i]), D = new T.Matrix4().makeTranslation(this.piv[i].clone().negate()); new T.Matrix4().multiplyMatrices(A, C).decompose(p[0], q[0], s[0]); new T.Matrix4().multiplyMatrices(b[i], C).decompose(p[1], q[1], s[1]); return new T.Matrix4().compose(p[0].lerp(p[1], k), q[0].slerp(q[1], k), s[0].lerp(s[1], k)).multiply(D); }); }
  // Zancada: la repetición más parecida a sí misma entre 0,25 y 2 s; el final se funde con el principio
  zancada(act, v) {
    const t0 = 2, ref = [0, 0.09, 0.21].map(d => this.pose(act, t0 + d, v)); let mejor = 1e9, L = 1; const e = [];
    for (let k = 0.25; k < 2; k += 1 / 120) { const d = ref.reduce((s, r, i) => s + this.dif(r, this.pose(act, t0 + [0, 0.09, 0.21][i] + k, v)), 0); e.push([k, d]); mejor = Math.min(mejor, d); }
    L = e.find(([, d], i) => d < mejor * 1.35 + this.alto * 0.004 && (i + 1 >= e.length || e[i + 1][1] >= d))[0];
    return this.bucle(act, L, v, t0, 0.12);
  }
  bucle(act, L, v = 0, t0 = 1, f = 0.7) { const n = Math.max(8, Math.round(L * FPS * (L < 1 ? 1.6 : 1))), l = []; for (let k = 0; k <= n; k++) { const t = L * k / n, a = this.pose(act, t0 + t, v), q = clamp((t - (L - f)) / f, 0, 1); l.push([t, q > 0 ? this.mezcla(a, this.pose(act, t0 + t - L, v), q * q * (3 - 2 * q)) : a]); } return l; }
  echado() { // los 4 s con el lomo más bajo de los 16 que dura «rise» (echarse y levantarse)
    const lomo = t => this.pose('rise', t).reduce((a, M, i) => a + this.piv[i].clone().applyMatrix4(M).y, 0); let t0 = 0, m = 1e9;
    for (let t = 0; t <= 11.5; t += 0.5) { const h = lomo(t) + lomo(t + 2) + lomo(t + 4); if (h < m) { m = h; t0 = t; } }
    return this.bucle('rise', 4, 0, t0);
  }
  tramo(act, L) { const l = []; for (let k = 0; k <= L * FPS; k++) l.push([k / FPS, this.pose(act, k / FPS, 0, { actionTime: k / FPS })]); return l; }
  girar(M, ang, eje = [0, 0, 1], pesos = this.wc, centro = this.cuello) { const i0 = this.piv.reduce((b, p, i) => p.distanceTo(centro) < this.piv[b].distanceTo(centro) ? i : b, 0), c = centro.clone().applyMatrix4(M[i0]), ax = new T.Vector3(...eje); return M.map((A, i) => pesos[i] ? new T.Matrix4().makeTranslation(c).multiply(new T.Matrix4().makeRotationAxis(ax, ang * pesos[i])).multiply(new T.Matrix4().makeTranslation(c.clone().negate())).multiply(A) : A); }
  mover(M, x, y, cab = 0) { return M.map(A => new T.Matrix4().makeTranslation(x, y, 0).multiply(new T.Matrix4().makeRotationZ(cab)).multiply(A)); }
  minimo(M) { const P = this.g.attributes.position, J = this.g.attributes.skinIndex, W = this.g.attributes.skinWeight, v = new T.Vector3(); let m = 1e9; for (let i = 0; i < P.count; i += 7) { let y = 0; for (let k = 0; k < 4; k++) { const w = W.getComponent(i, k); if (w) y += w * v.fromBufferAttribute(P, i).applyMatrix4(M[J.getComponent(i, k)]).y; } m = Math.min(m, y); } return m; }
  quieto(t = 0) { return this.pose(this.reposo, 1 + t); }
  serie(L, f) { const l = []; for (let k = 0; k <= Math.round(L * FPS); k++) l.push([k / FPS, f(k / FPS, this.quieto(k / FPS))]); return l; }
  // Baja la cabeza y la lanza hacia arriba: golpe en `golpe` s
  cabezazo(golpe, L, baja) { return this.serie(L, (t, M) => { const c = ss(t, 0, golpe * 0.72), g = ss(t, golpe * 0.78, golpe), v = 1 - ss(t, golpe + 0.08, L), a = baja * c * (1 - g) + 0.5 * g * v, H = this.alto; return this.mover(this.girar(M, a), -H * 0.1 * c * (1 - g) + H * 0.16 * g * v, 0); }); }
  dolor() { return this.serie(0.42, (t, M) => { const k = Math.sin(Math.PI * clamp(t / 0.42, 0, 1)) ** 0.8; return this.mover(this.girar(this.girar(M, 0.42 * k), 0.35 * k, [0, 1, 0]), -this.alto * 0.07 * k, 0); }); }
  mareo() { const L = 1.6, w = Math.PI * 2 / L; return this.serie(L, (t, M) => this.girar(this.girar(this.quieto(0), -0.42 + 0.09 * Math.sin(w * t * 2)), 0.42 * Math.sin(w * t), [0, 1, 0])); }
  // Cede de patas, cae de lado y se queda tumbado
  muerte(act) { const fin = this.pose(act, 6), pie = this.quieto(0); return this.serie(1.25, t => { const k = ss(t, 0.05, 0.62), r = ss(t, 0.3, 0.95) * 1.12; let M = this.girar(this.mezcla(pie, fin, k), -0.35 * ss(t, 0.2, 0.9)); M = M.map(A => new T.Matrix4().makeRotationX(r).multiply(A)); return this.mover(M, 0, -this.minimo(M)); }); }
  /** Gira el cuerpo entero sobre las patas traseras (se encabrita) y recoge las delanteras. */
  encabrita(M, a) {
    const P = this.m.anchors, c = new T.Vector3(P.hips[0], this.g.boundingBox.min.y, 0), k = Math.min(1, Math.abs(a) * 1.4), pecho = new T.Vector3().fromArray(P.chest);
    this.pd ??= this.piv.map((p) => (p.x > P.chest[0] - this.alto * 0.25 && p.y < P.chest[1] - this.alto * 0.04 && p.x < P.nape[0] + this.alto * 0.1 ? ss(p.y, P.chest[1], P.chest[1] - this.alto * 0.3) : 0));
    const base = c.clone().setY(0); if (a > 0) M = this.girar(M, -0.75 * k, [0, 0, 1], this.pd, pecho);
    const R = new T.Matrix4().makeTranslation(base).multiply(new T.Matrix4().makeRotationZ(a)).multiply(new T.Matrix4().makeTranslation(base.clone().negate())); return M.map((A) => R.clone().multiply(A));
  }
  gira(M, a) { const R = new T.Matrix4().makeRotationY(a); return M.map((A) => R.clone().multiply(A)); }
  zarpazo() { const L = 0.95; return this.serie(L, (t, M) => { const a = ss(t, 0, 0.36) * (1 - ss(t, 0.4, 0.55)), g = ss(t, 0.42, 0.55) * (1 - ss(t, 0.6, L)); return this.girar(this.mover(this.encabrita(M, 0.42 * a), this.alto * 0.22 * g, -this.alto * 0.04 * g), 0.25 * a - 0.45 * g); }); }
  /** Habilidad: el golpe llega siempre al 42 %. */
  habilidad(tipo, L) {
    const H = this.alto;
    return this.serie(L, (t, M) => {
      const u = t / L, sale = 1 - ss(u, 0.72, 1), pre = ss(u, 0, 0.18) * (1 - ss(u, 0.24, 0.38)), gol = ss(u, 0.36, 0.42) * sale, temblor = Math.sin(t * 44) * ss(u, 0.42, 0.46) * (1 - ss(u, 0.6, 0.75));
      if (tipo === 'rugido') return this.girar(this.mover(this.encabrita(M, 0.2 * gol), 0, -H * 0.07 * pre), -0.7 * pre + 0.62 * gol + 0.035 * temblor);
      if (tipo === 'pisoton') { const a = ss(u, 0.08, 0.3) * (1 - ss(u, 0.35, 0.42)); return this.girar(this.mover(this.encabrita(M, 0.8 * a), 0, -H * 0.05 * gol), 0.3 * a - 0.55 * gol + 0.03 * temblor); }
      if (tipo === 'salto') { const w = Math.max(0, Math.min(1, (u - 0.16) / 0.26)), y = 4 * w * (1 - w) * H * 0.72; return this.girar(this.mover(this.encabrita(M, 0.55 * Math.sin(w * Math.PI) * (1 - w)), 0, y - H * 0.09 * (pre * (w ? 0 : 1) + gol * (1 - ss(u, 0.5, 0.62)))), -0.4 * gol + 0.2 * w * (1 - gol)); }
      if (tipo === 'carga') { const x = -0.35 * ss(u, 0, 0.24) * (1 - ss(u, 0.28, 0.42)) + 1.25 * ss(u, 0.28, 0.42) * (1 - ss(u, 0.62, 1)); const c = u > 0.26 && u < 0.46 ? this.pose(this.corre, t, 0) : M; return this.girar(this.mover(c, x * H, 0), -0.8 * ss(u, 0.05, 0.25) * (1 - ss(u, 0.38, 0.44)) + 0.45 * gol); }
      const vueltas = ss(u, 0.14, 0.7) * Math.PI * 4; return this.girar(this.gira(this.mover(M, 0, -H * 0.05 * pre), vueltas), -0.35 * ss(u, 0.1, 0.2) * (1 - ss(u, 0.62, 0.75))); // giro
    });
  }
}
Taller.anima = { makeSurface, orient };
