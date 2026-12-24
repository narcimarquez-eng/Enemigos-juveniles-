// Aves, murciélagos, reptiles, anfibios y moluscos de animaJS para el mismo taller que los mamíferos.
// Las aves y los anfibios vienen en piezas rígidas: aquí se funden en una malla con un hueso por pieza. A todos se les
// ponen las marcas (ojos, hocico, nuca, lomo…) que espera `esculpir`.
import * as T from 'three';
import { makeAnimalMotion } from 'animajs';
import { Taller } from './taller.mjs';
const { smoothstep: ss, clamp, lerp } = T.MathUtils, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), lista = (v) => (v.toArray ? v.toArray() : [...v]);
const PATA = ['feet', 'tibia', 'shank'];

export const esExotico = (m) => m.kind !== 'mammal' || !!m.anchors.arms;

/** Ojos: la primera pareja de bolas simétricas de la cabeza. Devuelve [x, y, z>0, radio]. */
function ojosDe(geos, span) {
  const cand = []; for (const { geo, piv } of geos) {
    const P = geo.attributes.position, I = geo.index.array, mp = new Map(), u = []; for (let i = 0; i < P.count; i++) { const k = [P.getX(i), P.getY(i), P.getZ(i)].map((x) => Math.round(x * 2e4)).join(); if (!mp.has(k)) mp.set(k, i); u[i] = mp.get(k); }
    const f = (i) => { while (u[i] !== i) i = u[i] = u[u[i]]; return i; }; for (let i = 0; i < I.length; i += 3) { u[f(I[i])] = f(I[i + 1]); u[f(I[i + 1])] = f(I[i + 2]); }
    const n = new Map(), c = new Map(); for (let i = 0; i < I.length; i += 3) n.set(f(I[i]), (n.get(f(I[i])) ?? 0) + 1); for (let i = 0; i < P.count; i++) { const k = f(i); if (!c.has(k)) c.set(k, new T.Box3()); c.get(k).expandByPoint(V().fromBufferAttribute(P, i)); }
    const l = [...c].filter(([k]) => n.get(k) >= 90).map(([, b]) => ({ c: b.getCenter(V()).add(V(...piv)), s: b.getSize(V()) })), e = span * 0.004;
    for (const a of l) if (a.c.z > e / 8 && Math.min(...a.s) / Math.max(...a.s) > 0.35 && l.some((o) => Math.abs(o.c.z + a.c.z) < e && Math.abs(o.c.x - a.c.x) < e && Math.abs(o.c.y - a.c.y) < e)) cand.push([a.c.x, a.c.y, a.c.z, Math.max(...a.s) / 2]);
  }
  return cand[0];
}

/** `modo`: 'vuelo' (alas abiertas, suspendida) o 'suelo'. */
export class TallerExotico extends Taller {
  constructor(orig, modo, reposo) {
    const rigido = !orig.anchors.skin, ave = orig.kind === 'bird', suelo = { surfaceY: 0 }; void suelo;
    const { makeSurface } = Taller.anima, lib = {}, mueve = (act, v) => (lib[act + v] ??= makeAnimalMotion({ model: orig, ground: makeSurface(), activity: act, path: (q, o) => o.set(v * q, 0) }));
    let geo, trozos = null; const vuela = modo === 'vuelo';
    if (rigido) {
      const p0 = mueve(ave ? (vuela ? 'flight' : 'walk') : 'rest', ave ? 0.3 : 0)({ seconds: 1 }), wz = Math.abs(V().setFromMatrixPosition(mueve(ave ? (vuela ? 'flight' : 'walk') : 'rest', ave ? 0.3 : 0)({ seconds: 1 }).transforms.tibia?.[0] ?? new T.Matrix4()).z);
      // al cisne le faltan muslos: se le arriman las patas a la panza
      const pt = (n) => orig.parts.find((p) => p.part === n), alt = (n, k) => { const p = pt(n); p.geo.computeBoundingBox(); return p.geo.boundingBox[k].y + lista(p.pivot)[1]; }, sube = ave && pt('neckAir') ? Math.max(0, alt('body', 'min') + 0.05 - Math.max(alt('tibia', 'max'), alt('shank', 'max'))) : 0;
      trozos = []; for (const p of orig.parts) { const pata = PATA.includes(p.part); if (p.part === 'trailing' || p.part === 'neckAir' || (!pata && !['neck', 'body'].includes(p.part) && !p0.transforms[p.part])) continue; const varias = !pata && Array.isArray(p0.transforms[p.part]) ? p0.transforms[p.part].map((_, i) => i) : null; for (const l of pata ? [0, 1] : varias ?? [null]) { const piv = V(...lista(p.pivot)); if (pata) { piv.z += (l ? 1 : -1) * wz; piv.y += sube; } trozos.push({ p, l, piv }); } }
      const pos = [], nor = [], col = [], j = [], w = [], ix = []; for (const [k, { p, piv }] of trozos.entries()) { const g = p.geo, v0 = pos.length / 3, P = g.attributes.position, N = g.attributes.normal, C = g.attributes.color, I = g.index.array; for (let i = 0; i < P.count; i++) { pos.push(P.getX(i) + piv.x, P.getY(i) + piv.y, P.getZ(i) + piv.z); nor.push(N.getX(i), N.getY(i), N.getZ(i)); col.push(C.getX(i), C.getY(i), C.getZ(i)); j.push(k, 0, 0, 0); w.push(1, 0, 0, 0); } for (const i of I) ix.push(v0 + i); }
      geo = new T.BufferGeometry(); for (const [n, a, t] of [['position', pos, 3], ['normal', nor, 3], ['color', col, 3], ['skinWeight', w, 4]]) geo.setAttribute(n, new T.Float32BufferAttribute(a, t)); geo.setAttribute('skinIndex', new T.Uint16BufferAttribute(j, 4)); geo.setIndex(ix);
    } else geo = orig.parts[0].geo;
    geo.computeBoundingBox(); const b = geo.boundingBox, a = orig.anchors, largo = b.max.x - b.min.x, y0 = b.min.y;
    const cab = orig.parts.find((p) => p.part === 'head') ?? orig.parts[0], ojo = a.eyes ? [...a.eyes[1], 0.002] : a.eyeRight ? [...a.eyeRight, orig.span * 0.05] : ojosDe([{ geo: cab.geo, piv: cab === orig.parts[0] ? [0, 0, 0] : lista(cab.pivot) }], orig.span);
    const w = ojo[2] + ojo[3] * 0.5, A = { skin: trozos ? trozos.length : a.skin, eyes: [[ojo[0], ojo[1], ojo[2]], [ojo[0], ojo[1], -ojo[2]]], ears: a.ears ?? [], exotico: orig.kind, radioOjo: ojo[3] * ({ reptile: 0.3, amphibian: 0.5 }[orig.kind] ?? 1) };
    const cuerpo = orig.parts.find((p) => p.part === 'body').geo; cuerpo.computeBoundingBox(); const cb = cuerpo.boundingBox, cl = cb.max.x - cb.min.x; let H, cy = 0;
    if (ave) {
      const n = V(...a.beak), t = V(ojo[0] - w * 0.3, ojo[1], 0), d = n.distanceTo(t); H = cl * 0.9; n.sub(t).multiplyScalar(Math.min(1, (w * 3) / d)).add(t); const pie = orig.parts.find((p) => p.part === 'feet').geo; pie.computeBoundingBox();
      Object.assign(A, { nose: n.toArray(), head: t.toArray(), nape: [t.x - w * 1.5, t.y - w * 0.7, 0], jaw: t.clone().lerp(n, 0.45).add(V(0, -w * 0.45, 0)).toArray(), neck: a.neck ?? [cb.max.x * 0.6, 0, 0], chest: [cb.max.x * 0.4, 0, 0], hips: [cb.min.x * 0.5, 0, 0], tail: [cb.min.x * 0.92, a.tail?.[1] ?? 0, 0], feet: trozos.filter((q) => q.p.part === 'feet').map((q) => [q.piv.x + pie.boundingBox.max.x - H * 0.06, y0, q.piv.z]) });
    } else if (a.arms) { H = 0.045; Object.assign(A, { nose: [b.max.x, 0.0005, 0], head: [ojo[0] - w * 0.8, ojo[1] + 0.001, 0], nape: [ojo[0] - w * 1.9, 0.002, 0], jaw: [ojo[0], -0.003, 0], neck: [0.008, 0, 0], chest: [0, 0, 0], hips: [-0.02, 0, 0], tail: [-0.03, 0, 0], feet: [] });
    } else if (orig.kind === 'reptile') {
      const sp = a.spine, en = (k) => { const x = b.min.x + largo * k; return [x, sp.reduce((m, q) => (Math.abs(q[0] - x) < Math.abs(m[0] - x) ? q : m))[1], 0]; }, patas = a.skinPoints.length && orig.key.includes('lizard') ? [46, 49, 52, 55].map((i) => a.skinPoints[i]) : []; H = patas.length ? largo * 0.24 : largo * 0.115; cy = en(0.6)[1];
      Object.assign(A, { nose: [b.max.x, ojo[1] - w * 0.5, 0], head: [ojo[0] - w * 0.5, ojo[1] - w * 0.2, 0], nape: [ojo[0] - w * 2.6, ojo[1] - w * 0.5, 0], jaw: [ojo[0] - w * 0.2, ojo[1] - w * 0.8, 0], neck: en(patas.length ? 0.83 : 0.72), chest: en(patas.length ? 0.76 : 0.66), hips: en(patas.length ? 0.5 : 0.18), tail: en(patas.length ? 0.42 : 0.08), feet: patas.map((p) => [p[0], y0, p[2]]) });
    } else if (orig.kind === 'amphibian') {
      const rana = !!a.snout; H = largo * (rana ? 0.62 : 0.3); A.nose = rana ? [...a.snout] : [b.max.x, ojo[1] - w * 0.3, 0]; Object.assign(A, { head: [ojo[0] - w * 0.35, ojo[1] - w * 0.25, 0], nape: rana ? [a.head[0], a.head[1] + w * 0.2, 0] : [a.head[0], a.head[1], 0], jaw: [ojo[0], ojo[1] - w * 0.9, 0], neck: [...a.head], chest: [rana ? cb.max.x * 0.1 : 0.022, 0, 0], hips: [rana ? cb.min.x * 0.6 : -0.03, 0, 0], tail: rana ? [cb.min.x, 0, 0] : [...a.tail], feet: (rana ? ['palm-left', 'palm-right', 'hindfoot-left', 'hindfoot-right'] : ['foreLeftToe', 'foreRightToe', 'hindLeftToe', 'hindRightToe']).map((k) => [a[k][0] + (rana && k[0] === 'h' ? largo * 0.35 : largo * 0.03), y0, a[k][2]]) });
    } else { H = 0.06; cy = 0.018; const f = b.max.x; Object.assign(A, { nose: [...a.nose], head: [f - 0.015, 0.012, 0], nape: [f - 0.028, 0.012, 0], jaw: [f - 0.008, 0.005, 0], neck: [f - 0.028, 0.01, 0], chest: [f * 0.2, 0.015, 0], hips: [b.min.x * 0.5, 0.012, 0], tail: [b.min.x * 0.8, 0.006, 0], feet: [] }); }
    // qué puntos son cabeza y cuello: los que se repiten en los demonios de varias cabezas
    if (trozos) { const si = new Set(trozos.flatMap(({ p }, k) => (['head', 'throat', 'neck', 'neckAir'].includes(p.part) ? [k] : []))), J = geo.attributes.skinIndex; A.esCabeza = (i) => si.has(J.getX(i)); if (ave) A.bisagra = [...A.neck]; }
    A.legs = []; A.height = H; A.base = cy - H * 0.68;
    super({ anchors: A, parts: [{ geo }], span: orig.span, kind: orig.kind }, 0, reposo); Object.assign(this, { orig, trozos, mueve, vuela, ave, y0, H, extra: null, fijo: ave && orig.parts.some((p) => p.part === 'neckAir'), sierpe: orig.kind === 'reptile' && !A.feet.length }); this.m.anchors.height = H; this.m.anchors.roedor = false;
    if (trozos) this.wc = trozos.map(({ p }) => ({ head: 1, throat: 1, neck: 1 })[p.part] ?? 0);
    else { const n0 = A.neck[0], n1 = A.head[0]; this.wc = this.piv.map((p) => (Math.abs(p.z) > H * 0.45 && !a.eyes ? 0 : ss(p.x, n0 - H * 0.15, lerp(n0, n1, 0.8)))); }
  }
  pose(act, t, v = 0) {
    const [modo, incl] = act.split(':'); if (this.orig.anchors.snout && modo !== 'hop') t = 0.6 + 0.3 * Math.sin(t * 1.745); // en reposo las ranas darían un salto suelto
    const p = this.mueve(modo, v)({ seconds: t }), B = new T.Matrix4(); let M;
    if (this.vuela) { const e = incl === undefined ? 0.5 : +incl, alto = -this.y0 + this.H * 0.45 + this.H * 0.05 * Math.sin(t * 3.49); B.makeRotationZ(e).setPosition(0, alto, 0); this.extra = e;
    } else { const f = Taller.anima.orient(this.marco, p.up, p.forward, p.bank ?? 0, p.pitch ?? 0); B.makeBasis(f.forward, f.up, f.across).setPosition(this.orig.kind === 'amphibian' ? 0 : p.position.x - v * t, p.position.y, this.orig.kind === 'amphibian' ? 0 : p.position.z); }
    if (this.trozos) M = this.trozos.map(({ p: q, l, piv }) => { const r = new T.Matrix4().makeTranslation(piv.clone().negate()); let X = p.transforms[q.part];
      if (this.vuela && l !== null) { const c = V(this.orig.anchors.feet[0], this.orig.anchors.feet[1], piv.z), g = -0.35 - 0.1 * Math.sin(t * 3.49 + l); return new T.Matrix4().multiplyMatrices(B, new T.Matrix4().makeTranslation(c).multiply(new T.Matrix4().makeRotationZ(g)).multiply(new T.Matrix4().makeTranslation(c.negate()))); }
      if (l !== null) X = X?.[l]; else if (!X && q.part === 'body') X = new T.Matrix4(); if (this.fijo && (q.part === 'neck' || q.part === 'head')) X = new T.Matrix4().makeTranslation(piv); if (!X) return new T.Matrix4().multiplyMatrices(B, new T.Matrix4().makeTranslation(piv).multiply(new T.Matrix4().makeScale(0.001, 0.001, 0.001)).multiply(r)); return new T.Matrix4().multiplyMatrices(B, X).multiply(r); });
    else M = p.skin.map((q) => new T.Matrix4().multiplyMatrices(B, q));
    if (this.sierpe) M = this.alza(M, t);
    return this.vuela && this.ave ? this.girar(M, -this.extra * 0.75) : M; // la cabeza sigue mirando al frente
  }
  /** La serpiente lleva el cuello erguido, en ese. */
  alza(M, t) { const L = this.g.boundingBox, x = (k) => lerp(L.min.x, L.max.x, k), y = 0.04 * Math.sin(t * 1.745); for (const [k, a] of [[0.62, 0.45 + y], [0.69, 0.45], [0.76, 0.2], [0.84, -0.4 - y], [0.9, -0.55]]) { this.wa ??= {}; const w = (this.wa[k] ??= this.piv.map((p) => ss(p.x, x(k - 0.02), x(k + 0.02)))); M = super.girar(M, a, [0, 0, 1], w, V(x(k), 0, 0)); } return M; }
  girar(M, ang, eje, pesos, centro) { const baja = !this.vuela && !this.ave && ang < 0 && !pesos && (!eje || eje[2]); return super.girar(M, baja ? ang * (this.sierpe ? 0.55 : 0.25) : ang, eje, pesos, centro); }
  muerte(act) {
    if (!this.vuela) return super.muerte(act); const pie = this.quieto(0), fin = this.pose(this.reposo, 1.35), alto = this.minimo(pie);
    return this.serie(1.25, (t) => { const c = ss(t, 0.12, 0.8), r = ss(t, 0.05, 0.85) * 1.9; let M = this.girar(this.mezcla(pie, fin, ss(t, 0, 0.3)), -0.5 * c); const X = new T.Matrix4().makeRotationX(r), q = V(0, -this.y0, 0), D = new T.Matrix4().makeTranslation(q).multiply(X).multiply(new T.Matrix4().makeTranslation(q.clone().negate())); M = M.map((A) => D.clone().multiply(A)); return this.mover(M, 0, -this.minimo(M) + alto * (1 - c * c)); });
  }
}
