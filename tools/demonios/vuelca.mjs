// Convierte los animales de animaJS (https://github.com/maxliebscher/animaJS, MIT) en demonios listos para juego:
// malla simplificada y deformada, pellejo con relieve y grietas de luz, cuernos, púas, colmillos, llamas, alas, y clips
// de Idle, Walk, Run, Attack, Hit, Death y SpecialSkill. El modelo mira a +Z con los pies en y = 0, en metros.
// Ver LEEME.md para usarlo.
import * as T from 'three';
import { readFileSync, mkdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { Document, Logger, NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS, KHRMaterialsEmissiveStrength, KHRMaterialsUnlit } from '@gltf-transform/extensions';
import { prune, dedup } from '@gltf-transform/functions';
import { MeshoptSimplifier } from 'meshoptimizer';
import sharp from 'sharp';
import { DEMONIOS, PASOS } from './datos.mjs';
import { Taller } from './taller.mjs';
import { TallerExotico, esExotico } from './exoticos.mjs';
globalThis.self ??= globalThis;
const { animalLibrary } = await import('animajs'), ANIMA = new URL('./', import.meta.resolve('animajs').replace(/src\/index\.js$/, ''));
await MeshoptSimplifier.ready;
const { smoothstep: ss, clamp, lerp } = T.MathUtils, V = (x, y, z) => new T.Vector3(x, y, z), C = (c) => new T.Color(c);
const [salida = '.', cuales] = process.argv.slice(2), packs = {};
mkdirSync(salida, { recursive: true });

const NIVEL = { LOD1: { tris: 8400, seg: 1, tex: 512 }, LOD2: { tris: 2100, seg: 0.5, tex: 256 } };
const HUESO = C('#d8c8a4'), CUERNO = C('#1c1614');

async function modelo(pack, key) {
  if (!packs[pack]) { const b = readFileSync(fileURLToPath(new URL(`assets/animals-${pack}.glb`, ANIMA))), g = await new GLTFLoader().parseAsync(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength), ''); packs[pack] = animalLibrary(g); }
  const m = packs[pack].get(key); if (!m) throw new Error(`animaJS no tiene ${pack}/${key}`); return m;
}
// Ruido suave de valores, para grietas y manchas
const h3 = (x, y, z) => { const s = Math.sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453; return s - Math.floor(s); };
function ruido(x, y, z) { const X = Math.floor(x), Y = Math.floor(y), Z = Math.floor(z), f = (t) => t * t * (3 - 2 * t), a = f(x - X), b = f(y - Y), c = f(z - Z); let r = 0; for (let i = 0; i < 8; i++) { const p = i & 1, q = (i >> 1) & 1, s = i >> 2; r += h3(X + p, Y + q, Z + s) * (p ? a : 1 - a) * (q ? b : 1 - b) * (s ? c : 1 - c); } return r; }

// ---------------------------------------------------------------- texturas
/** Pellejo que se repite sin costuras: relieve en `normal`, y tono en `color`. */
async function pellejo(tipo, lado) {
  const N = lado, H = new Float32Array(N * N), per = (n) => { const s = []; for (let i = 0; i < n; i++) s.push([h3(i, 1, tipo.length), h3(i, 2, tipo.length), h3(i, 3, 5)]); return s; };
  const celdas = (P, x, y, ax = 1) => { let a = 9, b = 9; for (const [px, py] of P) { let dx = Math.abs(x - px), dy = Math.abs(y - py); dx = Math.min(dx, 1 - dx) * ax; dy = Math.min(dy, 1 - dy); const d = dx * dx + dy * dy; if (d < a) { b = a; a = d; } else if (d < b) b = d; } return [Math.sqrt(a), Math.sqrt(b)]; };
  if (tipo === 'pelo') { // mechones cortos peinados hacia atrás, unos sobre otros
    for (let k = 0; k < 5200; k++) { let x = h3(k, 1, 1) * N, y = h3(k, 2, 2) * N; const L = N * (0.07 + 0.07 * h3(k, 3, 3)), a = 0.32 * (h3(k, 4, 4) - 0.5) + 0.25 * Math.sin((x / N) * 6.283) + 0.2, w = N / 512 * (1 + 1.6 * h3(k, 6, 6)), alt = 0.35 + 0.65 * h3(k, 5, 5); for (let s = 0; s < L; s++) { const t = s / L, r = Math.max(0.6, w * (1 - t)); for (let d = -Math.ceil(r); d <= Math.ceil(r); d++) { const X = ((Math.round(x - s * Math.cos(a)) % N) + N) % N, Y = ((Math.round(y + s * Math.sin(a) + d) % N) + N) % N, v = alt * (0.45 + 0.55 * Math.sin(Math.PI * Math.min(1, 0.15 + t))) * Math.max(0, 1 - Math.abs(d) / (r + 0.7)); const i = Y * N + X; H[i] = Math.max(H[i], v); } } }
  } else { const P = per(tipo === 'escama' ? 150 : 95), Q = per(420); for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const [a, b] = celdas(P, x / N, y / N, tipo === 'escama' ? 0.75 : 1); let v = Math.min(1, (b - a) * (tipo === 'escama' ? 26 : 15)); if (tipo === 'escama') v = v * (0.6 + 0.4 * (1 - a * 14)); else { const [c, d] = celdas(Q, x / N, y / N); v = v * (0.75 + 0.25 * Math.min(1, (d - c) * 40)); } H[y * N + x] = v; } }
  const n = Buffer.alloc(N * N * 3), c = Buffer.alloc(N * N * 3), at = (x, y) => H[((y + N) % N) * N + ((x + N) % N)], f = tipo === 'pelo' ? 1.5 : 1.9;
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const dx = (at(x + 1, y) - at(x - 1, y)) * f * (N / 512), dy = (at(x, y + 1) - at(x, y - 1)) * f * (N / 512), l = 1 / Math.hypot(dx, dy, 1), i = (y * N + x) * 3, v = 0.52 + 0.48 * at(x, y); n[i] = 127.5 + 127.5 * -dx * l; n[i + 1] = 127.5 + 127.5 * dy * l; n[i + 2] = 127.5 + 127.5 * l; c[i] = c[i + 1] = c[i + 2] = 255 * v; }
  const jpg = (b, q) => sharp(b, { raw: { width: N, height: N, channels: 3 } }).jpeg({ quality: q, chromaSubsampling: '4:4:4' }).toBuffer();
  return { normal: await jpg(n, 82), color: await jpg(c, 80) };
}
/** Fila de abajo apagada; en medio, la grieta; arriba, encendido entero. */
async function grietas() { const w = 256, h = 64, d = Buffer.alloc(w * h * 3); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const v = (y + 0.5) / h, u = Math.abs((x + 0.5) / w - 0.5), a = Math.max(0, 1 - u / 0.036) ** 1.2 + 0.24 * Math.max(0, 1 - u / 0.17) ** 2, k = Math.min(1, v < 0.5 ? a * v * 2 : lerp(a, 1, (v - 0.5) * 2)); d.fill(Math.round(255 * k), (y * w + x) * 3, (y * w + x) * 3 + 3); } return sharp(d, { raw: { width: w, height: h, channels: 3 } }).png().toBuffer(); }
const TEX = {}, GRIETAS = await grietas();

// ---------------------------------------------------------------- mallas
class Malla {
  constructor() { this.pos = []; this.col = []; this.uv = []; this.luz = []; this.j = []; this.w = []; this.ix = []; }
  get n() { return this.pos.length / 3; }
  /** Añade una geometría: color por punto, luz (0 apagado, 1 encendido) y el hueso o pesos que la mueven. */
  suma(geo, { color, luz = 0, piel }) {
    const g = geo.index ? geo : geo, v0 = this.n, P = g.attributes.position, p = V(), c = C('#fff');
    for (let i = 0; i < P.count; i++) { p.fromBufferAttribute(P, i); const u = g.attributes.uv ? [g.attributes.uv.getX(i), g.attributes.uv.getY(i)] : [0, 0]; this.pos.push(p.x, p.y, p.z); typeof color === 'function' ? c.copy(color(u, p)) : c.copy(color); this.col.push(c.r, c.g, c.b); this.uv.push(u[0] * 1.5, u[1] * 1.5); this.luz.push(0.5, clamp(typeof luz === 'function' ? luz(u, p) : luz, 0, 1)); const s = typeof piel === 'function' ? piel(p) : piel; this.j.push(...s.j); this.w.push(...s.w); }
    const ix = g.index ? g.index.array : [...Array(P.count).keys()]; for (const i of ix) this.ix.push(v0 + i);
  }
  normales() { const G = new T.BufferGeometry(); G.setAttribute('position', new T.Float32BufferAttribute(this.pos, 3)); G.setIndex(this.ix); G.computeVertexNormals(); return G.attributes.normal.array; }
}
/** Tubo que se afina por una curva; uv.y va de la base (0) a la punta (1). */
function tubo(pts, r, seg = 10, lados = 7, anillos = 0) {
  const c = new T.CatmullRomCurve3(pts), F = c.computeFrenetFrames(seg), pos = [], uv = [], ix = [], p = V(), d = V();
  for (let i = 0; i <= seg; i++) { const t = i / seg; c.getPoint(t, p); const R = (typeof r === 'function' ? r(t) : r * Math.pow(1 - t, 0.75)) * (1 + (anillos ? 0.09 * Math.sin(t * anillos * 6.283) : 0)) + 0.0008; for (let k = 0; k <= lados; k++) { const a = (k / lados) * Math.PI * 2; d.copy(F.normals[i]).multiplyScalar(Math.cos(a)).addScaledVector(F.binormals[i], Math.sin(a)); pos.push(p.x + d.x * R, p.y + d.y * R, p.z + d.z * R); uv.push(k / lados, t); if (i < seg && k < lados) { const q = i * (lados + 1) + k; ix.push(q, q + lados + 1, q + 1, q + 1, q + lados + 1, q + lados + 2); } } }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); g.setIndex(ix);
  // que las caras miren hacia fuera
  g.computeVertexNormals(); const n = V().fromBufferAttribute(g.attributes.normal, 1), q = V().fromBufferAttribute(g.attributes.position, 1).sub(c.getPoint(0)); if (n.dot(q) < 0) { for (let i = 0; i < ix.length; i += 3) [ix[i], ix[i + 1]] = [ix[i + 1], ix[i]]; g.setIndex(ix); }
  return g;
}
/** Lengua de fuego: lámina ondulada de dos caras cruzadas. */
function llama(o, dir, alto, ancho, giro, seg) {
  const pos = [], uv = [], ix = [], lado = V(Math.cos(giro), 0, Math.sin(giro)), p = V();
  for (let c = 0; c < 2; c++) { const v0 = pos.length / 3; if (c) lado.applyAxisAngle(V(0, 1, 0), Math.PI / 2); for (let i = 0; i <= seg; i++) { const t = i / seg, w = ancho * Math.sin(Math.PI * Math.min(1, 0.22 + t * 0.78)) * (1 - t * 0.35); p.copy(o).addScaledVector(dir, alto * t).addScaledVector(lado, Math.sin(t * 5 + giro * 3) * ancho * 0.45 * t); for (const s of [-1, 1]) { pos.push(p.x + lado.x * w * s, p.y, p.z + lado.z * w * s); uv.push((s + 1) / 2, t); } if (i < seg) { const q = v0 + i * 2; ix.push(q, q + 1, q + 2, q + 1, q + 3, q + 2); } } }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); g.setIndex(ix); return g;
}

function esculpir(t, A, lod) {
  const g = t.g, N = g.attributes.position.count, P = Float32Array.from(g.attributes.position.array), Nor = g.attributes.normal, J = g.attributes.skinIndex, W = g.attributes.skinWeight, b = g.boundingBox, a = t.m.anchors, q = V(), v = V(), H = a.height ?? t.alto, L = b.max.x - b.min.x, y0 = a.base ?? b.min.y, S = lod.seg;
  const [pelo, carne, luz] = A.col.map(C), n = V(), ojos = a.eyes.map((e) => V(...e)), ORE = a.ears.map((e) => V(...e)), testa = V(...a.head), hocico = V(...a.nose), nuca = V(...a.nape), cad = V(...a.hips), pecho = V(...a.chest), quij = V(...a.jaw);
  const hc = testa.distanceTo(hocico), HC = hc * 1.5, up = Math.max(ORE[0]?.y ?? 0, ojos[0].y); // tamaño de la cabeza
  const col = new Float32Array(N * 3), uv = new Float32Array(N * 2), lz = new Float32Array(N * 2), c = C('#fff'), cola = V(...a.tail), F = 7.5 / H;
  const cosas = new Uint8Array(N); // astas y cuernos propios del animal
  for (let i = 0; i < N; i++) {
    let x = P[i * 3], y = P[i * 3 + 1], z = P[i * 3 + 2]; const u = (x - b.min.x) / L, h = (y - y0) / H; n.fromBufferAttribute(Nor, i); q.set(x, y, z);
    const cab = ss(x, nuca.x - hc * 0.1, testa.x) * (y > quij.y - hc && (!a.esCabeza || a.esCabeza(i)) ? 1 : 0), asta = A.astas && y > up + hc * 0.16 && x > nuca.x - hc * 0.4 && !ORE.some((e) => v.set(x, y, z).distanceTo(e) < hc * 0.42) || (A.astas && A.bulto < 0.2 && y > up + hc * 0.75); cosas[i] = asta ? 1 : 0;
    const enTronco = ss(x, cad.x - H * 0.12, cad.x + H * 0.1) * (1 - ss(x, pecho.x - H * 0.02, pecho.x + H * 0.12)) * ss(h, 0.42, 0.55);
    // corpulencia: cruz y cuello más altos y anchos, ijares hundidos
    const cruz = Math.exp(-(((x - pecho.x) / (H * 0.42)) ** 2)) * ss(h, 0.35, 0.65) * (1 - cab) * A.bulto, cy = y0 + H * 0.62; y = y + (y - cy) * cruz * 0.75; z *= 1 + cruz * 0.95;
    if (A.costillas) { const cx = lerp(cad.x, pecho.x, 0.28), ij = Math.exp(-(((x - cx) / (H * 0.16)) ** 2)) * ss(h, 0.38, 0.5) * A.costillas; z *= 1 - 0.3 * ij; if (n.y < -0.2) y += H * 0.05 * Math.min(1, ij); }
    const fase = (x + (y - cy) * 0.22) / (H * 0.062), cost = A.costillas ? Math.sin(fase * 6.283) * ss(x, cad.x + H * 0.13, cad.x + H * 0.24) * (1 - ss(x, pecho.x - H * 0.06, pecho.x + H * 0.02)) * ss(Math.abs(n.z), 0.35, 0.75) * ss(h, 0.46, 0.56) : 0;
    x += n.x * cost * H * 0.008; y += n.y * cost * H * 0.008; z += n.z * cost * H * 0.012 * (A.costillas ? 1 : 0);
    P[i * 3] = x; P[i * 3 + 1] = y; P[i * 3 + 2] = z;
    // color: pelaje con el claroscuro del animal; vientre, hocico y patas de carne; suciedad
    c.fromBufferAttribute(g.attributes.color, i); const lum = c.r * 0.35 + c.g * 0.5 + c.b * 0.15, man = ruido(x * 5 / H + 3, y * 5 / H, z * 5 / H), fino = ruido(x * 26 / H, y * 26 / H, z * 26 / H), pata = 1 - ss(h, 0.16, 0.46), vien = ss(-n.y, 0.35, 0.95) * (1 - pata), bozo = ss(x, lerp(testa.x, hocico.x, 0.45), hocico.x) * cab;
    c.copy(pelo).lerp(carne, clamp(Math.max(vien * 0.75, pata * 0.55 * man * 1.6, bozo * 0.8, ss(man, 0.6, 0.72) * 0.75), 0, 1)).multiplyScalar((0.72 + 0.9 * Math.sqrt(lum)) * (0.72 + 0.56 * fino) * (1 - 0.42 * ss(n.y, -0.1, -0.9)) * (1 + 0.38 * cost));
    // calavera: hueso desnudo en la cara, con cuencas y hocico hundidos
    if (A.craneo && cab > 0.02 && !asta) { let d = 9; for (const o of ojos) d = Math.min(d, q.distanceTo(o)); const hue = cab * ss(x, lerp(nuca.x, testa.x, 0.35), lerp(nuca.x, testa.x, 1.0) + hc * 0.12 * (fino - 0.5)) * (1 - 0.0), hu = c.clone().copy(HUESO).multiplyScalar((0.62 + 0.45 * fino) * (1 - 0.35 * ss(man, 0.5, 0.75))); hu.multiplyScalar(ss(d, hc * 0.1, hc * 0.3) * 0.94 + 0.06); const nz = Math.hypot(x - hocico.x, (y - hocico.y) * 1.2); if (Math.abs(z) > hc * 0.03) hu.multiplyScalar(0.12 + 0.88 * ss(nz, hc * 0.08, hc * 0.22)); const dientes = Math.abs(y - lerp(quij.y, hocico.y, ss(x, quij.x, hocico.x)) + hc * 0.12); if (x > quij.x - hc * 0.1 && Math.abs(n.z) > 0.4) hu.multiplyScalar(dientes < hc * 0.045 ? 0.25 : 1); c.lerp(hu, hue); }
    if (asta) { const k = ss(y, up + hc * 0.3, b.max.y); c.copy(CUERNO).lerp(HUESO, 0.25 + 0.35 * fino).lerp(luz, 0.5 * k); }
    c.toArray(col, i * 3);
    // el pellejo se proyecta de lado: u a lo largo, v por el flanco y el lomo
    uv[i * 2] = x * F * 0.5; uv[i * 2 + 1] = (y + Math.abs(z)) * F * 0.5;
    const gr = (A.grietas ?? 0) * (a.exotico || H < 0.3 ? 0.55 : 1), r1 = ruido(x * 6.5 / H + 9, y * 6.5 / H, z * 6.5 / H) * 0.7 + ruido(x * 15 / H, y * 15 / H + 4, z * 15 / H) * 0.3, zona = Math.max(ss(h, 0.5, 0.85) * (1 - cab) * 0.9, (1 - ss(h, 0.08, 0.34)) * 1.0, ss(ruido(x * 2.4 / H, y * 2.4 / H + 7, z * 2.4 / H), 0.5, 0.66)) * (1 - 0.85 * cab);
    lz[i * 2] = clamp(0.5 + (r1 - 0.5) * 3.4, 0, 1); lz[i * 2 + 1] = asta ? 0.5 + 0.5 * 0.7 * ss(y, up + hc * 0.8, b.max.y) : 0.5 * clamp(gr * zona, 0, 1); if (asta) lz[i * 2] = 0.1;
  }
  globalThis.V0 = { P: Array.from(P, (x) => +x.toFixed(5)), I: Array.from(g.index.array), J: Array.from(J.array), W: Array.from(W.array, (x) => +x.toFixed(4)), Wn: !!W.normalized, col: Array.from(g.attributes.color.array, (x) => +x.toFixed(3)), cosas: Array.from(cosas), cab: Array.from({ length: N }, (_, i) => a.esCabeza ? +!!a.esCabeza(i) : +(g.attributes.position.getX(i) > nuca.x && g.attributes.position.getY(i) > quij.y - hc * 0.7)), a: Object.fromEntries(Object.entries(a).filter(([, v]) => typeof v !== 'function')), H, y0 };
  // simplificar respetando color y grietas; la cabeza cuenta el doble
  const mapa = new Map(), rep = new Uint32Array(N); for (let i = 0; i < N; i++) { const k = [0, 1, 2].map((d) => Math.round(g.attributes.position.getComponent(i, d) * 2e4)).join(); if (!mapa.has(k)) mapa.set(k, i); rep[i] = mapa.get(k); }
  const I = g.index.array, cabT = [], resto = []; for (let k = 0; k < I.length; k += 3) { const [x, y, z] = [rep[I[k]], rep[I[k + 1]], rep[I[k + 2]]]; if (x === y || y === z || x === z) continue; ((a.esCabeza ? a.esCabeza(x) : g.attributes.position.getX(x) > nuca.x && g.attributes.position.getY(x) > quij.y - hc * 0.7) ? cabT : resto).push(x, y, z); }
  const at = new Float32Array(N * 5); for (let i = 0; i < N; i++) at.set([col[i * 3], col[i * 3 + 1], col[i * 3 + 2], lz[i * 2] * 0.6, lz[i * 2 + 1]], i * 5);
  // Algunos animales llevan el pelo en láminas sueltas, que no se pueden simplificar: se quedan unas pocas
  const jefe = new Int32Array(N).map((_, i) => i), raizDe = (i) => { while (jefe[i] !== i) i = jefe[i] = jefe[jefe[i]]; return i; };
  for (const l of [cabT, resto]) for (let k = 0; k < l.length; k += 3) { jefe[raizDe(l[k])] = raizDe(l[k + 1]); jefe[raizDe(l[k + 1])] = raizDe(l[k + 2]); }
  const cuantos = new Map(); for (const l of [cabT, resto]) for (let k = 0; k < l.length; k += 3) { const c0 = raizDe(l[k]); cuantos.set(c0, (cuantos.get(c0) ?? 0) + 1); }
  let sueltos = 0; for (const n0 of cuantos.values()) if (n0 < 40) sueltos += n0; const deja = S < 1 ? 0 : Math.min(1, (lod.tris * 0.1) / (sueltos || 1));
  const cuerpo = (l) => { const out = []; for (let k = 0; k < l.length; k += 3) { const c0 = raizDe(l[k]); if (cuantos.get(c0) >= 40 || h3(c0, 1, 2) < deja) out.push(l[k], l[k + 1], l[k + 2]); } return out; };
  const baja = (ix, tr) => MeshoptSimplifier.simplifyWithAttributes(new Uint32Array(ix), P, 3, at, 5, [0.5, 0.5, 0.5, 0.12, 0.25], null, Math.round(tr) * 3, 0.3, a.exotico ? [] : ['LockBorder'])[0];
  const nCab = A.cabezas ?? 1, tCab = (lod.tris * 0.4) / (nCab > 1 ? 1.4 : 1), m = new Malla(), cabeza = baja(cuerpo(cabT), tCab), usa = new Map();
  const mete = (i, m2, cambio) => { v.fromArray(P, i * 3); if (cambio) v.applyMatrix4(cambio); m2.pos.push(v.x, v.y, v.z); m2.col.push(col[i * 3], col[i * 3 + 1], col[i * 3 + 2]); m2.uv.push(uv[i * 2], uv[i * 2 + 1]); m2.luz.push(lz[i * 2], lz[i * 2 + 1]); for (let k = 0; k < 4; k++) { m2.j.push(J.getComponent(i, k)); m2.w.push(W.getComponent(i, k)); } return m2.n - 1; };
  for (const i of [...baja(cuerpo(resto), lod.tris * 0.6), ...cabeza]) { if (!usa.has(i)) usa.set(i, mete(i, m)); m.ix.push(usa.get(i)); }

  // ---------------- añadidos
  const base = m.n, fuego = new Malla(), alas = new Malla();
  const cerca = (p) => { let mj = 0, d = 1e9; for (let i = 0; i < base; i++) { const e = (m.pos[i * 3] - p.x) ** 2 + (m.pos[i * 3 + 1] - p.y) ** 2 + (m.pos[i * 3 + 2] - p.z) ** 2; if (e < d) { d = e; mj = i; } } return mj; };
  const pielDe = (i) => ({ j: m.j.slice(i * 4, i * 4 + 4), w: m.w.slice(i * 4, i * 4 + 4) }), pun = (i) => V().fromArray(m.pos, i * 3);
  // el punto de la piel que toca un rayo
  const geo = new T.BufferGeometry(); geo.setAttribute('position', new T.Float32BufferAttribute(m.pos.slice(), 3)); geo.setIndex(m.ix.slice()); const solido = new T.Mesh(geo, new T.MeshBasicMaterial({ side: T.DoubleSide })), rc = new T.Raycaster();
  const toca = (o, d) => { rc.set(o, d.clone().normalize()); const r = rc.intersectObject(solido); return r[0]?.point ?? null; };
  // en la boca se saltan los bigotes, que sobresalen de la cara
  const muerde = (o, d) => { rc.set(o, d.clone().normalize()); return rc.intersectObject(solido).find((r) => Math.abs(r.point.z) < Math.abs(ojos[0].z) * 1.15)?.point ?? null; };
  const seg = (n) => Math.max(3, Math.round(n * S * (n > 8 ? 0.8 : 0.7))), lad = S < 1 ? 4 : 7;
  const cuerno = (pts, r, piel, o = {}) => m.suma(tubo(pts, r, seg(o.seg ?? 16), lad, o.anillos ?? 0), { piel, color: ([, t], p) => C('#fff').copy(o.a ?? CUERNO).lerp(o.z ?? HUESO, ss(t, 0.25, 1) * 0.85).multiplyScalar(0.8 + 0.4 * h3(Math.round(t * 30), 1, 1)), luz: o.luz ?? 0 });
  // Cabezas: la propia y, si hay más, sus copias abiertas en abanico desde el cuello
  const bis = a.bisagra ? V(...a.bisagra) : V(nuca.x - hc * 0.55, nuca.y - hc * 0.2, 0), giros = nCab > 1 ? [null, ...[1, -1].slice(0, nCab === 2 ? 1 : 2).map((s) => new T.Matrix4().makeTranslation(bis.x, bis.y, s * hc * (a.bisagra ? (A.cabezas === 2 ? 0.7 : 0.3) : 0.42)).multiply(new T.Matrix4().makeRotationFromEuler(new T.Euler(s * (a.bisagra ? 0.4 : 0.12), -s * 0.62, -0.1))).multiply(new T.Matrix4().makeScale(0.94, 0.94, 0.94)).multiply(new T.Matrix4().makeTranslation(-bis.x, -bis.y, 0)))] : [null];
  const sienes = (s) => { const x = lerp(ojos[0].x, ORE[0]?.x ?? testa.x, 0.72), z = s * Math.abs(ojos[0].z) * 0.62, p = toca(V(x, up + hc * 3, z), V(0, -1, 0)); return p && p.y < up + hc * 0.45 ? p : V(x, ojos[0].y + hc * 0.22, z); };
  for (const G of giros) {
    if (G) { const mapa2 = new Map(); for (const i of cabeza) { if (!mapa2.has(i)) mapa2.set(i, mete(i, m, G)); m.ix.push(mapa2.get(i)); } }
    const M = (l) => (G ? l.map((p) => p.clone().applyMatrix4(G)) : l), ph = pielDe(cerca(hocico));
    for (const s of [1, -1]) {
      const o = sienes(s).add(V(0, -hc * 0.05, 0)), k = HC, d = (x, y, z) => V(o.x + x * k, o.y + y * k, o.z + s * z * k), r = k * 0.105, pc = pielDe(cerca(o));
      if (A.cuernos === 'carnero') cuerno(M([d(0, 0, 0), d(-0.14, 0.22, 0.12), d(-0.42, 0.16, 0.3), d(-0.5, -0.16, 0.42), d(-0.26, -0.36, 0.5), d(0.02, -0.26, 0.58), d(0.06, -0.04, 0.66)]), r * 1.35, pc, { seg: 30, anillos: 12 });
      if (A.cuernos === 'toro') cuerno(M([d(0, 0, 0), d(-0.02, 0.1, 0.3), d(0.08, 0.28, 0.62), d(0.24, 0.64, 0.66)]), r * 1.25, pc, { seg: 18 });
      if (A.cuernos === 'cabra') cuerno(M([d(0, 0, 0), d(-0.02, 0.3, 0.06), d(-0.22, 0.6, 0.14), d(-0.56, 0.74, 0.2)]), r, pc, { seg: 20, anillos: 10 });
      if (A.cuernos === 'recto') cuerno(M([d(0, 0, 0), d(0.08, 0.32, 0.06), d(0.1, 0.62, 0.02), d(0.22, 0.92, 0.0)]), r * 0.85, pc, { seg: 16, anillos: 8 });
      if (A.cuernos === 'corona') { cuerno(M([d(0, 0, 0), d(-0.02, 0.36, 0.1), d(-0.2, 0.74, 0.28), d(-0.16, 1.1, 0.22)]), r * 1.1, pc, { seg: 22, anillos: 11 }); cuerno(M([d(-0.1, -0.02, 0.06), d(-0.16, 0.12, 0.34), d(-0.02, 0.36, 0.56), d(0.12, 0.6, 0.52)]), r * 0.8, pc, { seg: 14, anillos: 7 }); }
      // ojos encendidos: los suyos, y los de más repartidos por la frente y la cara
      const E = ojos.find((e) => e.z * s > 0) ?? ojos[0], total = Math.max(2, A.ojos ?? 2), R = a.radioOjo ? Math.max(a.radioOjo * 1.05, hc * 0.06) : hc * 0.072, ver = [[V(E.x, E.y, E.z), 1]]; for (let e = 1; e < Math.floor(total / 2); e++) ver.push([V(E.x + hc * (0.2 - 0.17 * e), E.y + hc * (0.02 + 0.13 * e * (e % 2 ? 1 : -0.8)), E.z * (1 - 0.12 * e)), 0.72]);
      for (const [p, w] of ver) { const t2 = toca(p.clone().add(V(hc * 0.12, hc * 0.03, s * hc * 1.5)), V(-0.08, -0.02, -s)) ?? p, bola = new T.SphereGeometry(R * w, S < 1 ? 6 : 12, S < 1 ? 4 : 8); bola.scale(1.25, 0.8, 0.7); bola.translate(t2.x, t2.y, t2.z - s * R * w * 0.18); if (G) bola.applyMatrix4(G); m.suma(bola, { color: luz.clone().multiplyScalar(0.7), luz: 0.72, piel: pielDe(cerca(t2)) }); }
      // colmillos: dos arriba y uno abajo por lado
      if (A.colmillos) { const l = A.colmillos * HC * 0.9 + hc * 0.1, defensas = A.colmillos > 0.25; for (const [f, w, arriba] of defensas ? [[0.72, 1, 0], [0.5, 0.6, 0]] : [[0.8, 1, 1], [0.58, 0.6, 1], [0.7, 0.75, 0]]) { const x = lerp(quij.x, hocico.x, f), yb = lerp(quij.y, hocico.y, f) - hc * (arriba ? 0.1 : 0.2), p = a.roedor ? [0.36, 0.24, 0.14, 0.06].slice(arriba).reduce((q2, e) => { if (q2) return q2; const r = toca(V(hocico.x + hc, hocico.y - hc * e, s * hc * (0.1 + 0.16 * (1 - w))), V(-1, 0, 0)); return r && r.x > hocico.x - hc * 0.55 ? r : null; }, null) : [0, 0.08, 0.16, 0.24].reduce((q2, e) => q2 ?? muerde(V(x, yb + e * hc, s * hc * 2), V(0, 0, -s)), null); if (!p) continue; if (a.roedor) p.x -= hc * 0.03; else p.z -= s * hc * 0.03; cuerno(M([p, V(p.x + l * (arriba ? 0.06 : 0.22 * w), p.y + (arriba ? -0.5 : 0.4) * l * w, p.z + s * l * (defensas ? 0.34 : 0.14)), V(p.x + l * (arriba ? -0.1 : 0.25), p.y + (arriba ? -1 : 1) * l * w, p.z + s * l * (arriba ? 0.08 : defensas ? 0.42 : 0.3))]), hc * 0.042 * (0.6 + w * 0.5) * (1 + A.colmillos * 2), ph, { seg: 7, a: C('#b8a070'), z: C('#fff4d8') }); } }
    }
    if ((A.ojos ?? 2) % 2) { const p = toca(V(lerp(ojos[0].x, testa.x, 0.2), up + hc * 2, 0), V(0, -1, 0)); if (p) { const g3 = new T.SphereGeometry(hc * 0.085, S < 1 ? 7 : 14, S < 1 ? 5 : 9); g3.scale(1.35, 0.5, 0.75); g3.rotateZ(-0.5); g3.translate(p.x, p.y, 0); m.suma(g3, { color: luz.clone().multiplyScalar(0.7), luz: 0.72, piel: pielDe(cerca(p)) }); } }
  }
  // lomo: una fila grande y dos de escolta
  const lomo = (x, z = 0) => toca(V(x, b.max.y + H, z), V(0, -1, 0));
  if (A.puas) for (let e = 0; e < A.puas; e++) { const u = e / Math.max(1, A.puas - 1), x = lerp(cad.x - H * 0.12, nuca.x - hc * 0.15, u), alto = H * (0.09 + 0.13 * Math.sin(Math.PI * (0.15 + u * 0.75)) ) * (0.8 + 0.4 * h3(e, 3, 1)); for (const s of S < 1 ? [0] : e % 2 ? [0, 1, -1] : [0]) { const p = lomo(x + s * H * 0.01, s * H * 0.055); if (!p || p.y < y0 + H * 0.4) continue; const k = s ? 0.55 : 1, piel = pielDe(cerca(p)); cuerno([p.clone().add(V(0, -H * 0.02, 0)), p.clone().add(V(-alto * 0.16 * k, alto * 0.55 * k, s * alto * 0.2)), p.clone().add(V(-alto * 0.62 * k, alto * k, s * alto * 0.45))], H * (a.exotico ? 0.013 : 0.022) * (s ? 0.75 : 1.1), piel, { seg: 7, z: HUESO.clone().lerp(luz, 0.25), luz: ([, t]) => (a.exotico ? 0 : A.grietas ?? 0) * 0.3 * (1 - ss(t, 0, 0.3)) }); } }
  if (A.aleta) { const f = new T.BufferGeometry(), pos = [], uv2 = [], ix = [], n2 = seg(26); for (let e = 0; e <= n2; e++) { const u = e / n2, p = lomo(lerp(cad.x - H * 0.25, nuca.x, u)) ?? V(0, 0, 0), al = H * 0.26 * Math.sin(Math.PI * clamp(0.05 + u * 0.93, 0, 1)) * (e % 2 ? 1 : 0.72); pos.push(p.x, p.y - H * 0.02, 0, p.x - al * 0.55, p.y + al, 0); uv2.push(u, 0, u, 1); if (e < n2) { const k = e * 2; ix.push(k, k + 1, k + 2, k + 1, k + 3, k + 2); } } f.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); f.setAttribute('uv', new T.Float32BufferAttribute(uv2, 2)); f.setIndex(ix); alas.suma(f, { color: ([, t]) => carne.clone().lerp(luz, 0.65 * t), luz: ([, t]) => 0.62 * t, piel: (p) => pielDe(cerca(p.clone().setY(p.y - H * 0.1))) }); }
  // garras
  const PIES = a.feet.slice(0, 4).map((f) => V(...f)); if (A.garras) for (const f of PIES) for (const d of [-1, 0, 1]) { const w = H * 0.03, p = V(f.x + H * 0.045, f.y + H * 0.035, f.z + d * w * 0.75), piel = pielDe(cerca(p)); cuerno([p, p.clone().add(V(w * 1.4, w * 0.25, d * w * 0.3)), p.clone().add(V(w * 2.5, -w * 1.05, d * w * 0.5))], w * 0.42, piel, { seg: 6 }); }
  // llamas
  const lengua = (p, dir, alto, ancho, piel, s) => fuego.suma(llama(p, dir.clone().normalize(), alto, ancho, s, S < 1 ? 3 : 6), { color: ([, t]) => (t < 0.35 ? C('#fff6d0').lerp(luz.clone().lerp(C('#ffe06a'), 0.45), t / 0.35) : luz.clone().lerp(C('#ffe06a'), 0.45 * (1 - (t - 0.35) / 0.65)).multiplyScalar(1 - 0.6 * ss(t, 0.6, 1))), piel });
  const nl = (n0) => Math.round(n0 * (S < 1 ? 0.55 : 1));
  if (A.llamas?.includes('crin')) for (let e = 0, n0 = nl(26); e < n0; e++) { const u = e / (n0 - 1), x = lerp(pecho.x - H * 0.08, testa.x - hc * 0.05, u), z = (h3(e, 1, 7) - 0.5) * H * 0.07, p = lomo(x, z); if (p && (x < nuca.x || p.y < up + hc * 0.5)) lengua(p.add(V(0, -H * 0.015, 0)), V(-0.75 - 0.4 * h3(e, 2, 7), 1, z * 3), H * (0.15 + 0.13 * h3(e, 3, 7)) * (1.15 - 0.3 * u), H * 0.032, pielDe(cerca(p)), e * 1.9); }
  if (A.llamas?.includes('cola')) { const cl = []; for (let i = 0; i < base; i++) if (m.pos[i * 3] < cola.x - H * 0.02 && m.pos[i * 3 + 1] > y0 + H * 0.2) cl.push(i); for (let e = 0, n0 = nl(44); e < n0 && cl.length; e++) { const i = cl[Math.floor(h3(e, 9, 2) * cl.length)], p = pun(i); lengua(p, V(-0.8, 0.75 + 0.4 * h3(e, 1, 9), (h3(e, 2, 9) - 0.5) * 0.7), H * (0.2 + 0.16 * h3(e, 3, 9)), H * 0.042, pielDe(i), e * 2.3); } }
  if (A.llamas?.includes('patas')) for (const [k, f] of PIES.entries()) for (let e = 0, n0 = nl(6); e < n0; e++) { const an = e * 1.05 + k, p = V(f.x + Math.cos(an) * H * 0.03 - H * 0.01, f.y + H * (0.05 + 0.03 * h3(e, k, 1)), f.z + Math.sin(an) * H * 0.03); lengua(p, V(-0.7, 1, Math.sin(an) * 0.35), H * (0.09 + 0.06 * h3(e, k, 2)), H * 0.02, pielDe(cerca(p)), an); }
  // cola de diablo con punta de lanza
  if (A.diablo) { const p = pun(cerca(V(b.min.x, cola.y, 0))), o = cola.clone(), piel = pielDe(cerca(cola)), z = V(o.x - H * 0.62, o.y + H * 0.28, 0); void p; cuerno([o, V(o.x - H * 0.2, o.y - H * 0.02, 0), V(o.x - H * 0.42, o.y + H * 0.02, H * 0.05), z], (t2) => H * (0.03 - 0.018 * t2), piel, { seg: 20, a: pelo, z: carne }); const l = new T.ConeGeometry(H * 0.055, H * 0.15, 4, 1); l.scale(0.35, 1, 1); l.rotateY(Math.PI / 2); l.rotateZ(0.35); l.translate(z.x - H * 0.02, z.y + H * 0.055, z.z); m.suma(l, { color: carne.clone().lerp(luz, 0.35), luz: 0.3, piel }); }
  // más colas: copias de la suya en abanico
  if (A.colas) { const tri = []; for (let k = 0; k < base; ) { k = base; } const lim = cola.x - H * 0.01, dentro = (i) => i < base && m.pos[i * 3] < lim && m.pos[i * 3 + 1] > y0 + H * 0.18; const orig = m.ix.length; for (let k = 0; k < orig; k += 3) if (dentro(m.ix[k]) && dentro(m.ix[k + 1]) && dentro(m.ix[k + 2])) tri.push(m.ix[k], m.ix[k + 1], m.ix[k + 2]); for (let e = 0; e < A.colas - 1; e++) { const s = e % 2 ? 1 : -1, an = s * (0.42 + 0.4 * Math.floor(e / 2)), R = new T.Matrix4().makeTranslation(cola).multiply(new T.Matrix4().makeRotationFromEuler(new T.Euler(0, an, -0.35 + 0.16 * Math.floor(e / 2)))).multiply(new T.Matrix4().makeTranslation(cola.clone().negate())), mp = new Map(); for (const i of tri) { if (!mp.has(i)) { const p = pun(i).applyMatrix4(R); mp.set(i, m.n); m.pos.push(p.x, p.y, p.z); for (const [k, w] of [['col', 3], ['uv', 2], ['luz', 2], ['j', 4], ['w', 4]]) m[k].push(...m[k].slice(i * w, i * w + w)); } m.ix.push(mp.get(i)); } } }
  // collar de pinchos y cadena rota
  if (A.collar) { const cx = lerp(pecho.x, nuca.x, 0.52), o = V(cx, lerp(pecho.y, nuca.y, 0.52), 0), eje = nuca.clone().sub(pecho).normalize(), u1 = V(-eje.y, eje.x, 0), pts = [], n0 = S < 1 ? 14 : 26, hierro = C('#4a4a52'); const en = (an) => { const d = u1.clone().multiplyScalar(Math.cos(an)).add(V(0, 0, Math.sin(an))), p = toca(o.clone().addScaledVector(d, H), d.clone().negate()) ?? o.clone().addScaledVector(d, H * 0.15); return [p, d]; }; for (let e = 0; e < n0; e++) pts.push(en((e / n0) * 6.283)[0]); const piel = (p) => pielDe(cerca(p)); m.suma(tubo([...pts, pts[0]], () => H * 0.022, n0 * 2, 5), { color: hierro, piel }); for (let e = 0; e < (S < 1 ? 6 : 11); e++) { const [p, d] = en((e / (S < 1 ? 6 : 11)) * 6.283); cuerno([p, p.clone().addScaledVector(d, H * 0.05), p.clone().addScaledVector(d, H * 0.1)], H * 0.02, piel(p), { seg: 3, a: hierro, z: C('#c8c8d0') }); } const [ab] = en(Math.PI), pz = piel(ab); for (let e = 0; e < 5; e++) { const g4 = new T.TorusGeometry(H * 0.026, H * 0.008, S < 1 ? 4 : 6, S < 1 ? 7 : 12); g4.scale(0.75, 1.25, 1); if (e % 2) g4.rotateY(Math.PI / 2); g4.translate(ab.x + H * 0.02, ab.y - H * (0.045 + e * 0.05), ab.z); m.suma(g4, { color: hierro, piel: pz }); } }
  // alas de murciélago: brazo y mano son dos huesos nuevos por lado
  const huesos = []; if (A.alas) { const K = H * A.alas; for (const s of [1, -1]) { const o = lomo(pecho.x - H * 0.06, s * H * 0.07) ?? pecho.clone(); o.y -= H * 0.03; const id = t.n + huesos.length, w = (x, y, z) => V(o.x + x * K, o.y + y * K, o.z + s * z * K), codo = w(-0.06, 0.34, 0.42), punta = [w(-0.12, 0.62, 1.25), w(-0.55, 0.28, 1.2), w(-0.82, -0.02, 0.92), w(-0.85, -0.1, 0.5)], raiz = w(-0.55, -0.06, 0.06); huesos.push({ piv: o, padre: pecho, s, parte: 0 }, { piv: codo, padre: id, s, parte: 1 }); const brazo = { j: [id, 0, 0, 0], w: [1, 0, 0, 0] }, mano = { j: [id + 1, 0, 0, 0], w: [1, 0, 0, 0] }, palo = pelo.clone().lerp(carne, 0.4), tb = (p, r, k) => alas.suma(tubo(p, r, seg(12), S < 1 ? 4 : 6), { color: ([, q2]) => palo.clone().lerp(HUESO, 0.35 * q2), piel: k });
    tb([o, w(-0.08, 0.2, 0.2), codo], (q2) => K * (0.04 - 0.012 * q2), brazo); cuerno([codo, codo.clone().add(V(K * 0.05, K * 0.1, 0)), codo.clone().add(V(K * 0.12, K * 0.15, 0))], K * 0.022, mano, { seg: 5 }); const curva = punta.map((p) => { const md = codo.clone().lerp(p, 0.5).add(V(0, K * 0.09, 0)); return new T.CatmullRomCurve3([codo, md, p]); }); for (const cv of curva) tb([cv.getPoint(0), cv.getPoint(0.5), cv.getPoint(1)], K * 0.018, mano);
    const nx = S < 1 ? 3 : 6, ny = S < 1 ? 4 : 8, borde = new T.CatmullRomCurve3([codo, codo.clone().lerp(raiz, 0.5).add(V(-K * 0.05, 0, 0)), raiz]), todas = [...curva, borde]; for (let e = 0; e < todas.length - 1; e++) { const pos = [], uv2 = [], ix = []; for (let i = 0; i <= nx; i++) for (let j = 0; j <= ny; j++) { const f = i / nx, t2 = j / ny, hund = 4 * f * (1 - f), p = todas[e].getPoint(t2 * (1 - 0.17 * hund)).lerp(todas[e + 1].getPoint(t2 * (1 - 0.17 * hund)), f); p.y -= K * 0.05 * hund * t2; pos.push(p.x, p.y, p.z); uv2.push(e + f, t2); if (i < nx && j < ny) { const k = i * (ny + 1) + j; ix.push(k, k + 1, k + ny + 1, k + 1, k + ny + 2, k + ny + 1); } } const gg = new T.BufferGeometry(); gg.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); gg.setAttribute('uv', new T.Float32BufferAttribute(uv2, 2)); gg.setIndex(ix); alas.suma(gg, { color: ([f, t2]) => carne.clone().lerp(pelo, 0.45).multiplyScalar(0.7 + 0.5 * h3(Math.round(f * 7), Math.round(t2 * 9), 3)).lerp(luz, 0.12 * t2), luz: 0, piel: (p) => { const k = e === todas.length - 2 ? ss(p.distanceTo(raiz), K * 0.55, 0) : 0; return { j: [id + 1, id, 0, 0], w: [1 - k, k, 0, 0] }; } }); } } }
  return { m, fuego, alas, huesos, boca: hocico.clone().add(V(hc * 0.15, 0, 0)), H, y0 };
}

// ---------------------------------------------------------------- clips
function clips(t, id, A, pose, seg) {
  const [, , paso, carrera] = A.base, [W, R, I, D] = PASOS[id]; t.corre = R;
  const cae = () => { for (const d of [D, 'rest', 'sleep', I]) { try { return t.muerte(d); } catch { /* este animal no tiene esa postura */ } } throw new Error('sin postura de muerte'); };
  return { Idle: t.bucle(I, 3.6), Walk: t.zancada(W, paso), Run: t.zancada(R, carrera), Attack: A.ataque === 'zarpazo' ? t.zarpazo() : t.cabezazo(0.5, 0.95, -0.95), Hit: t.dolor(), Death: cae(), SpecialSkill: t.habilidad(pose, seg) };
}
/** Aleteo: ángulo del brazo y de la mano en cada momento de cada clip. */
function aleteo(clip, u, L, parte) { const S = Math.sin, w = Math.PI * 2; if (clip === 'Death') return (parte ? -0.35 : -0.75) * ss(u, 0, 0.6) + (parte ? 0.42 : 0.3) * (1 - ss(u, 0, 0.6)); if (clip === 'SpecialSkill') { const ab = ss(u, 0.1, 0.36) * (1 - ss(u, 0.38, 0.45)), des = ss(u, 0.45, 0.55) * (1 - ss(u, 0.8, 1)); return (parte ? 0.35 : 0.25) * (1 - ab) - 0.62 * ab + 0.35 * S(u * w * 5) * des; } const n = Math.max(1, Math.round(L * (clip === 'Run' ? 1.6 : clip === 'Walk' ? 0.8 : 0.5))), am = clip === 'Run' ? 0.42 : clip === 'Idle' ? 0.09 : 0.16; return (parte ? 0.42 : 0.3) + am * S(u * w * n - parte * 0.9); }

const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);
for (const id of cuales ? cuales.split(',') : Object.keys(DEMONIOS)) {
  const [nombre, , , , , , , A, [, , pose, segundos]] = DEMONIOS[id], [pack, key, paso, , alto] = A.base, orig = await modelo(pack, key), t = esExotico(orig) ? new TallerExotico(orig, A.vuela ? 'vuelo' : 'suelo', PASOS[id][2]) : new Taller(orig, paso, PASOS[id][2]), info = [];
  const tex = (TEX[A.piel] ??= {}); for (const [k, l] of Object.entries(NIVEL)) tex[k] ??= await pellejo(A.piel, l.tex);
  for (const [lv, lod] of Object.entries(NIVEL)) {
    const e = esculpir(t, A, lod), k0 = alto / e.H, R = new T.Matrix4().makeRotationY(-Math.PI / 2), Ri = R.clone().invert(), doc = new Document(), buf = doc.createBuffer(), luz = C(A.col[2]);
    let suelo = 1e9; for (let i = 1; i < e.m.pos.length; i += 3) suelo = Math.min(suelo, e.m.pos[i]);
    { const { writeFileSync } = await import('node:fs'); writeFileSync(`${salida}/${id}.json`, JSON.stringify({ id, A, ficha: DEMONIOS[id].slice(0, 7), suelo, k0, boca: e.boca.toArray(), exotico: !!t.trozos, vuela: !!A.vuela, col: orig.kind, piv: t.piv.map((p) => p.toArray()), huesos: e.huesos.map((h) => ({ piv: h.piv.toArray(), s: h.s, parte: h.parte })), wc: t.wc, ...globalThis.V0 })); console.log(id, V0.P.length / 3, V0.I.length / 3); break; }
    const acc = (tipo, arr, norm) => { const a = doc.createAccessor().setType(tipo).setArray(arr).setBuffer(buf); if (norm) a.setNormalized(true); return a; }, lleva = (p) => V(-p[2], p[1], p[0]);
    const piv = [...t.piv, ...e.huesos.map((h) => h.piv)].map((p) => p.clone().applyMatrix4(R)), rep = piv.map((p) => p.clone().setY(p.y - suelo).multiplyScalar(k0));
    const textura = (n, d, tipo) => doc.createTexture(n).setImage(new Uint8Array(d)).setMimeType(tipo);
    const mat = doc.createMaterial(`${id}_piel`).setBaseColorTexture(textura('pelaje', tex[lv].color, 'image/jpeg')).setNormalTexture(textura('relieve', tex[lv].normal, 'image/jpeg')).setNormalScale(A.piel === 'pelo' ? 0.9 : 1).setRoughnessFactor(A.piel === 'escama' ? 0.38 : A.piel === 'cuero' ? 0.62 : 0.8).setMetallicFactor(0).setDoubleSided(!!t.trozos || !!A.vuela).setEmissiveTexture(textura('grietas', GRIETAS, 'image/png')).setEmissiveFactor(luz.toArray()).setExtension('KHR_materials_emissive_strength', doc.createExtension(KHRMaterialsEmissiveStrength).createEmissiveStrength().setEmissiveStrength(2.6));
    mat.getEmissiveTextureInfo().setTexCoord(1).setWrapS(33071).setWrapT(33071);
    const prim = (m, material) => {
      const nor = m.normales(), P = new Float32Array(m.pos.length), N = new Float32Array(m.pos.length); for (let i = 0; i < m.pos.length; i += 3) { const p = lleva([m.pos[i], m.pos[i + 1] - suelo, m.pos[i + 2]]).multiplyScalar(k0), n = lleva([nor[i], nor[i + 1], nor[i + 2]]); p.toArray(P, i); n.toArray(N, i); }
      const w = new Uint8Array(m.w.length), oct = (x) => Math.round(clamp(x, 0, 1) * 255); for (let i = 0; i < w.length; i += 4) { const s = m.w[i] + m.w[i + 1] + m.w[i + 2] + m.w[i + 3] || 1; let q = 255, g = 0; for (let k = 0; k < 4; k++) { w[i + k] = Math.round((m.w[i + k] / s) * 255); q -= w[i + k]; if (w[i + k] > w[i + g]) g = k; } w[i + g] += q; }
      const p = doc.createPrimitive().setMaterial(material).setIndices(acc('SCALAR', m.n > 65535 ? new Uint32Array(m.ix) : new Uint16Array(m.ix))).setAttribute('POSITION', acc('VEC3', P)).setAttribute('NORMAL', acc('VEC3', N)).setAttribute('COLOR_0', acc('VEC4', new Uint8Array(m.col.flatMap((x, i) => (i % 3 === 2 ? [oct(x), 255] : [oct(x)]))), true)).setAttribute('JOINTS_0', acc('VEC4', new Uint8Array(m.j))).setAttribute('WEIGHTS_0', acc('VEC4', w, true));
      if (material !== fue) p.setAttribute('TEXCOORD_0', acc('VEC2', new Float32Array(m.uv))).setAttribute('TEXCOORD_1', acc('VEC2', new Uint16Array(m.luz.map((x) => Math.round(x * 65535))), true)); return p;
    };
    const fue = doc.createMaterial(`${id}_fuego`).setDoubleSided(true).setExtension('KHR_materials_unlit', doc.createExtension(KHRMaterialsUnlit).createUnlit()), ala = mat.clone().setName(`${id}_alas`).setDoubleSided(true);
    const raiz = doc.createNode(id).setExtras({ nombre, origen: 'animaJS (MIT), maxliebscher' }), nodos = rep.map((p, i) => doc.createNode(`H${i}`).setTranslation(p.toArray())), ibm = new Float32Array(16 * rep.length); rep.forEach((p, i) => new T.Matrix4().makeTranslation(p.clone().negate()).toArray(ibm, i * 16));
    const piel = doc.createSkin().setInverseBindMatrices(acc('MAT4', ibm)); for (const h of nodos) { piel.addJoint(h); raiz.addChild(h); }
    let tris = 0, dib = 0; for (const [n, m, mt] of [['piel', e.m, mat], ['alas', e.alas, ala], ['fuego', e.fuego, fue]]) if (m.n) { raiz.addChild(doc.createNode(`${id}_${n}`).setMesh(doc.createMesh(`${id}_${n}`).addPrimitive(prim(m, mt))).setSkin(piel)); tris += m.ix.length / 3; dib++; }
    doc.createScene(id).addChild(raiz);
    for (const [clip, fr] of Object.entries(mov)) {
      const an = doc.createAnimation(clip), ti = acc('SCALAR', new Float32Array(fr.map((f) => f[0]))), dur = fr.at(-1)[0], p = V(), q = new T.Quaternion(), s = V(), X = new T.Matrix4(), jp = t.piv.reduce((mj, a, i) => (a.distanceTo(V(...t.m.anchors.chest)) < t.piv[mj].distanceTo(V(...t.m.anchors.chest)) ? i : mj), 0);
      const extra = fr.map(([tt, M]) => { const out = []; for (const h of e.huesos) { const pa = h.parte ? out[h.padre - t.n] : M[jp], an2 = aleteo(clip, tt / dur, dur, h.parte), ej = V(1, 0, 0), c0 = h.piv.clone(); out.push(pa.clone().multiply(new T.Matrix4().makeTranslation(c0)).multiply(new T.Matrix4().makeRotationAxis(ej, h.s * an2)).multiply(new T.Matrix4().makeTranslation(c0.clone().negate()))); } return out; });
      if ((t.ave && !t.vuela) || ['Death', 'Attack', 'SpecialSkill'].includes(clip)) fr.forEach((f, k) => { // cuernos, alas y cabezas de más no atraviesan el suelo
        let mn = 1e9; for (const m of [e.m, e.alas]) for (let i = 0; i < m.n; i += 3) { let y = 0, sw = 0; p.fromArray(m.pos, i * 3); for (let c = 0; c < 4; c++) { const w = m.w[i * 4 + c], j = m.j[i * 4 + c]; if (w) { sw += w; y += w * s.copy(p).applyMatrix4(j < t.n ? f[1][j] : extra[k][j - t.n]).y; } } mn = Math.min(mn, y / (sw || 1)); }
        if (mn < 0) { const U = new T.Matrix4().makeTranslation(0, -mn, 0); f[1] = f[1].map((M) => U.clone().multiply(M)); extra[k] = extra[k].map((M) => U.clone().multiply(M)); } });
      for (let i = 0; i < rep.length; i++) {
        const tr = [], ro = [], es = []; let ant = null, dT = 0, dR = 0, dS = 0, p0 = null, q0 = null;
        for (const [f, [, M]] of fr.entries()) { X.copy(R).multiply(i < t.n ? M[i] : extra[f][i - t.n]).multiply(Ri).multiply(new T.Matrix4().makeTranslation(piv[i])); X.decompose(p, q, s); p.multiplyScalar(k0); if (ant && ant.dot(q) < 0) q.set(-q.x, -q.y, -q.z, -q.w); ant = q.clone(); p0 ??= p.clone(); q0 ??= q.clone(); dT = Math.max(dT, p.distanceTo(p0)); dR = Math.max(dR, 1 - Math.abs(q.dot(q0))); dS = Math.max(dS, Math.abs(s.x - 1), Math.abs(s.y - 1), Math.abs(s.z - 1)); tr.push(p.x, p.y, p.z); ro.push(...[q.x, q.y, q.z, q.w].map((x) => Math.round(clamp(x, -1, 1) * 32767))); es.push(s.x, s.y, s.z); }
        const pista = (camino, tipo, arr, norm) => { const sm = doc.createAnimationSampler().setInput(ti).setOutput(acc(tipo, arr, norm)); an.addSampler(sm).addChannel(doc.createAnimationChannel().setTargetNode(nodos[i]).setTargetPath(camino).setSampler(sm)); };
        pista('translation', 'VEC3', new Float32Array(tr)); pista('rotation', 'VEC4', new Int16Array(ro), true); if (dS > 0.02) pista('scale', 'VEC3', new Float32Array(es));
      }
    }
    await doc.setLogger(new Logger(Logger.Verbosity.WARN)).transform(prune({ keepExtras: true }), dedup()); const bin = await io.writeBinary(doc); (await import('node:fs')).writeFileSync(`${salida}/${id}_${lv}.glb`, bin); info.push(`${lv} ${tris | 0} tri ${dib} dib ${(bin.length / 1024) | 0} KB`);
    if (lv === 'LOD1') (await import('node:fs')).writeFileSync(`${salida}/${id}.boca.json`, JSON.stringify([0, (e.boca.y - suelo) * k0, e.boca.x * k0].map((x) => +x.toFixed(2))));
  }
  console.log(id, '·', info.join(' · '));
}
