// original + nuevo.json -> glb: texturas, pesos y huesos del original (ahora encadenados), talle, arreos y clips nuevos. node montar.mjs original.glb medio|movil|juego salida.glb [clips...]
import {NodeIO} from '@gltf-transform/core';import {ALL_EXTENSIONS} from '@gltf-transform/extensions';import {resample,prune,unpartition,weld} from '@gltf-transform/functions';import fs from 'fs';
const [orig,cual,sal,...solo]=process.argv.slice(2),io=new NodeIO().registerExtensions(ALL_EXTENSIONS),d=await io.read(orig),r=d.getRoot(),o=JSON.parse(fs.readFileSync('nuevo.json')),buf=r.listBuffers()[0];
for(const a of r.listAnimations()){for(const c of a.listChannels())c.dispose();for(const s of a.listSamplers())s.dispose();a.dispose()}
const acc=(t,a,n)=>d.createAccessor().setType(t).setArray(a).setNormalized(!!n).setBuffer(buf),F=a=>new Float32Array(a),by=Object.fromEntries(r.listNodes().map(n=>[n.getName(),n])),raiz=by.nutria;
for(const h of o.huesos){const n=by[h.n]??=d.createNode(h.n);n.setTranslation(h.t).setRotation([0,0,0,1]).setScale([1,1,1])}
for(const h of o.huesos)(h.p?by[h.p]:raiz).addChild(by[h.n]);
const m=o.huesos.at(-1);by.Moneda.setScale([.001,.001,.001]);
for(const sk of r.listSkins()){const ib=[...sk.getInverseBindMatrices().getArray()];sk.addJoint(by.Moneda);ib.push(1,0,0,0,0,1,0,0,0,0,1,0,-m.q[0],-m.q[1],-m.q[2],1);sk.setInverseBindMatrices(acc('MAT4',F(ib)))}
let k=0;const {P,N}=o.piel[cual];
for(const me of r.listMeshes())for(const p of me.listPrimitives()){const n=p.getAttribute('POSITION').getCount();p.setAttribute('POSITION',acc('VEC3',F(P.slice(k*3,(k+n)*3)))).setAttribute('NORMAL',acc('VEC3',F(N.slice(k*3,(k+n)*3))));k+=n}
if(k*3!==P.length)throw Error('los vértices no casan');
const A=o.arreo,mat=d.createMaterial('cobro').setRoughnessFactor(.42).setMetallicFactor(.1),nodo=by.nutria_alas;
const pr=d.createPrimitive().setMaterial(mat).setIndices(acc('SCALAR',new Uint16Array(A.I))).setAttribute('POSITION',acc('VEC3',F(A.P))).setAttribute('NORMAL',acc('VEC3',F(A.N))).setAttribute('COLOR_0',acc('VEC4',new Uint8Array(A.C.map(x=>Math.round(x*255))),true)).setAttribute('JOINTS_0',acc('VEC4',new Uint8Array(A.J))).setAttribute('WEIGHTS_0',acc('VEC4',F(A.W)));
nodo.getParentNode().addChild(d.createNode('nutria_cobro').setMesh(d.createMesh('nutria_cobro').addPrimitive(pr)).setSkin(nodo.getSkin()));
const corto=v=>new Int16Array(v.map(x=>Math.round(Math.max(-1,Math.min(1,x))*32767)));
for(const a of o.anims){if(solo.length&&!solo.includes(a.name))continue;const an=d.createAnimation(a.name),t=acc('SCALAR',F(a.t)),ch=(n,path,s)=>{s=d.createAnimationSampler().setInput(t).setOutput(s).setInterpolation('LINEAR');an.addSampler(s).addChannel(d.createAnimationChannel().setTargetNode(by[n]).setTargetPath(path).setSampler(s))};
o.huesos.forEach((h,i)=>ch(h.n,'rotation',acc('VEC4',corto(a.rot[i]),true)));ch('H0','translation',acc('VEC3',F(a.pos)));o.hom.forEach((n,i)=>ch(n,'translation',acc('VEC3',F(a.hom[i]))));ch('Moneda','scale',acc('VEC3',F(a.ve)))}
await d.transform(weld(),resample({tolerance:1e-4}),prune({keepAttributes:true,keepLeaves:true}),unpartition());await io.write(sal,d);console.log(sal,fs.statSync(sal).size);
