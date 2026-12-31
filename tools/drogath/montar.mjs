// original + nuevo.json -> glb: malla, texturas y huesos originales; pesos, huesos nuevos y clips del json. node montar.mjs original.glb medio|movil|juego salida.glb [clips...]
import {NodeIO} from '@gltf-transform/core';import {ALL_EXTENSIONS} from '@gltf-transform/extensions';import {resample,prune,unpartition} from '@gltf-transform/functions';import fs from 'fs';
const [orig,cual,sal,...solo]=process.argv.slice(2),io=new NodeIO().registerExtensions(ALL_EXTENSIONS),d=await io.read(orig),r=d.getRoot(),o=JSON.parse(fs.readFileSync('nuevo.json')),buf=r.listBuffers()[0];
for(const a of r.listAnimations()){for(const c of a.listChannels())c.dispose();for(const s of a.listSamplers())s.dispose();a.dispose()}
const acc=(t,a,n)=>d.createAccessor().setType(t).setArray(a).setNormalized(!!n).setBuffer(buf),F=a=>new Float32Array(a),by=Object.fromEntries(r.listNodes().map(n=>[n.getName(),n]));
for(const [k,b] of o.nuevos.entries()){const n=d.createNode(b.n).setTranslation(b.t).setRotation(b.r);by[b.p].addChild(n);by[b.n]=n}
for(const sk of r.listSkins()){const ib=[...sk.getInverseBindMatrices().getArray()];for(const b of o.nuevos){sk.addJoint(by[b.n]);ib.push(1,0,0,0,0,1,0,0,0,0,1,0,-b.q[0],-b.q[1],-b.q[2],1)}sk.setInverseBindMatrices(acc('MAT4',F(ib)))}
let k=0;const {J,W}=o.pesos[cual];
for(const m of r.listMeshes())for(const p of m.listPrimitives()){const n=p.getAttribute('POSITION').getCount();p.setAttribute('JOINTS_0',acc('VEC4',new Uint8Array(J.slice(k*4,(k+n)*4)))).setAttribute('WEIGHTS_0',acc('VEC4',F(W.slice(k*4,(k+n)*4))));k+=n}
if(k*4!==J.length)throw Error('los vértices no casan');
const corto=v=>new Int16Array(v.map(x=>Math.round(Math.max(-1,Math.min(1,x))*32767)));
for(const a of o.anims){if(solo.length&&!solo.includes(a.name))continue;const an=d.createAnimation(a.name),t=acc('SCALAR',F(a.t)),ch=(n,path,s)=>{s=d.createAnimationSampler().setInput(t).setOutput(s).setInterpolation('LINEAR');an.addSampler(s).addChannel(d.createAnimationChannel().setTargetNode(by[n]).setTargetPath(path).setSampler(s))};
o.nm.forEach((n,i)=>ch(n,'rotation',acc('VEC4',corto(a.rot[i]),true)));ch('Pelvis_Chassis','translation',acc('VEC3',F(a.pos)))}
await d.transform(resample({tolerance:1e-4}),prune({keepAttributes:true,keepLeaves:true}),unpartition());await io.write(sal,d);console.log(sal,fs.statSync(sal).size);
