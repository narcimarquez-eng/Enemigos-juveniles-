import * as THREE from 'three';
import { ProceduralTextureSet } from './textures';

export interface ArenaObjects {
  root: THREE.Group;
  groundRaycastMesh: THREE.Mesh;
  enemyShadow: THREE.Mesh;
  heroShadow: THREE.Mesh;
  waypointRing: THREE.Mesh;
  dispose: () => void;
}

function seeded(seed: number) {
  let s = seed % 2147483647;
  if (s <= 0) s += 2147483646;
  return () => {
    s = (s * 16807) % 2147483647;
    return (s - 1) / 2147483646;
  };
}

export function buildRuinsArena(textures: ProceduralTextureSet): ArenaObjects {
  const root = new THREE.Group();
  const geometries: THREE.BufferGeometry[] = [];
  const materials: THREE.Material[] = [];

  const trackGeo = <T extends THREE.BufferGeometry>(g: T): T => {
    geometries.push(g);
    return g;
  };
  const trackMat = <T extends THREE.Material>(m: T): T => {
    materials.push(m);
    return m;
  };

  // 1. Expansive sunlit meadow ground extending out to horizon fog
  const meadowGeo = trackGeo(new THREE.CircleGeometry(95, 48));
  meadowGeo.rotateX(-Math.PI / 2);
  const meadowMat = trackMat(
    new THREE.MeshStandardMaterial({
      map: textures.meadowColor,
      roughness: 0.94,
      metalness: 0.0,
    })
  );
  const meadow = new THREE.Mesh(meadowGeo, meadowMat);
  meadow.position.y = -0.04;
  meadow.receiveShadow = true;
  root.add(meadow);

  // 2. Central Ancient Temple Stone Courtyard (flush at y = 0)
  const courtyardRadius = 12.2;
  const courtyardGeo = trackGeo(new THREE.CylinderGeometry(courtyardRadius, courtyardRadius + 0.5, 0.16, 48));
  const courtyardMat = trackMat(
    new THREE.MeshStandardMaterial({
      map: textures.courtyardColor,
      bumpMap: textures.courtyardBump,
      bumpScale: 0.06,
      roughness: 0.82,
      metalness: 0.04,
    })
  );
  const courtyard = new THREE.Mesh(courtyardGeo, courtyardMat);
  courtyard.position.y = -0.08;
  courtyard.receiveShadow = true;
  root.add(courtyard);

  // Invisible flat raycast plane for smooth click-to-move in Arena mode
  const raycastGeo = trackGeo(new THREE.CircleGeometry(courtyardRadius - 0.6, 32));
  raycastGeo.rotateX(-Math.PI / 2);
  const raycastMat = trackMat(new THREE.MeshBasicMaterial({ visible: false }));
  const groundRaycastMesh = new THREE.Mesh(raycastGeo, raycastMat);
  groundRaycastMesh.position.y = 0.005;
  groundRaycastMesh.layers.set(1);
  root.add(groundRaycastMesh);

  // 3. Carved Basalt Monoliths & Glowing Rune Bands framing the clearing
  const stoneMat = trackMat(
    new THREE.MeshStandardMaterial({
      color: '#343c48',
      roughness: 0.78,
      metalness: 0.14,
      bumpMap: textures.courtyardBump,
      bumpScale: 0.04,
    })
  );
  const mossCapMat = trackMat(
    new THREE.MeshStandardMaterial({
      color: '#28453d',
      roughness: 0.9,
      metalness: 0.02,
    })
  );
  const goldTrimMat = trackMat(
    new THREE.MeshStandardMaterial({
      color: '#2dd4bf',
      emissive: '#0d9488',
      emissiveIntensity: 1.4,
      roughness: 0.25,
      metalness: 0.4,
    })
  );

  const rand = seeded(9183);

  // 8 Ancient weathered pillars around courtyard rim (with natural gaps)
  const pillarCount = 8;
  const pillarBaseGeo = trackGeo(new THREE.BoxGeometry(1.15, 0.36, 1.15));
  const pillarShaftGeo = trackGeo(new THREE.CylinderGeometry(0.42, 0.48, 1.0, 8));
  const pillarCapGeo = trackGeo(new THREE.BoxGeometry(1.06, 0.24, 1.06));
  const runeBandGeo = trackGeo(new THREE.TorusGeometry(0.46, 0.035, 6, 8));

  for (let i = 0; i < pillarCount; i++) {
    const angle = (i / pillarCount) * Math.PI * 2 + 0.32;
    const dist = courtyardRadius + 0.85;
    const px = Math.cos(angle) * dist;
    const pz = Math.sin(angle) * dist;
    const height = 1.4 + rand() * 2.8;

    const pGroup = new THREE.Group();
    pGroup.position.set(px, 0, pz);
    pGroup.rotation.y = -angle;

    const base = new THREE.Mesh(pillarBaseGeo, stoneMat);
    base.position.y = 0.18;
    base.castShadow = true;
    base.receiveShadow = true;
    pGroup.add(base);

    const shaft = new THREE.Mesh(pillarShaftGeo, stoneMat);
    shaft.scale.set(1, height, 1);
    shaft.position.y = 0.36 + height * 0.5;
    shaft.castShadow = true;
    shaft.receiveShadow = true;
    pGroup.add(shaft);

    const band = new THREE.Mesh(runeBandGeo, goldTrimMat);
    band.rotation.x = Math.PI / 2;
    band.position.y = 0.36 + Math.min(height * 0.72, 2.2);
    pGroup.add(band);

    if (height > 2.8) {
      const cap = new THREE.Mesh(pillarCapGeo, mossCapMat);
      cap.position.y = 0.36 + height + 0.12;
      cap.castShadow = true;
      pGroup.add(cap);
    }

    root.add(pGroup);
  }

  // 4. Natural Outdoor Perimeter: Instanced Cliff Rocks & Boulders (44 instances)
  const rockCount = 44;
  const rockGeo = trackGeo(new THREE.DodecahedronGeometry(1.0, 1));
  const rockMat = trackMat(
    new THREE.MeshStandardMaterial({
      color: '#ffffff',
      roughness: 0.92,
      metalness: 0.03,
      flatShading: true,
    })
  );
  const rockInst = new THREE.InstancedMesh(rockGeo, rockMat, rockCount);
  rockInst.castShadow = true;
  rockInst.receiveShadow = true;

  const dummy = new THREE.Object3D();
  const color = new THREE.Color();

  for (let i = 0; i < rockCount; i++) {
    const a = (i / rockCount) * Math.PI * 2 + (rand() - 0.5) * 0.25;
    const isOuterCliff = i % 3 === 0;
    const r = isOuterCliff ? 23 + rand() * 14 : 14.5 + rand() * 8;
    const sx = isOuterCliff ? 2.4 + rand() * 2.8 : 0.7 + rand() * 1.1;
    const sy = isOuterCliff ? 1.8 + rand() * 3.0 : 0.45 + rand() * 0.8;
    const sz = isOuterCliff ? 2.2 + rand() * 2.6 : 0.7 + rand() * 1.1;

    dummy.position.set(Math.cos(a) * r, sy * 0.38 - 0.06, Math.sin(a) * r);
    dummy.rotation.set((rand() - 0.5) * 0.4, rand() * Math.PI * 2, (rand() - 0.5) * 0.4);
    dummy.scale.set(sx, sy, sz);
    dummy.updateMatrix();
    rockInst.setMatrixAt(i, dummy.matrix);

    const tone = 0.38 + rand() * 0.14;
    color.setRGB(tone * 0.96, tone * 1.0, tone * 0.92);
    rockInst.setColorAt(i, color);
  }
  rockInst.instanceMatrix.needsUpdate = true;
  if (rockInst.instanceColor) rockInst.instanceColor.needsUpdate = true;
  rockInst.computeBoundingSphere();
  root.add(rockInst);

  // 5. Natural Woodland Grove Perimeter: Multi-Part Instanced Pines (38 trees = 3 instanced layers)
  const treeCount = 38;
  const trunkGeo = trackGeo(new THREE.CylinderGeometry(0.18, 0.3, 2.2, 7));
  const trunkMat = trackMat(new THREE.MeshStandardMaterial({ color: '#583f2b', roughness: 0.92 }));
  const canopy1Geo = trackGeo(new THREE.ConeGeometry(1.7, 3.0, 7));
  const canopy2Geo = trackGeo(new THREE.ConeGeometry(1.25, 2.5, 7));
  const canopyMat = trackMat(
    new THREE.MeshStandardMaterial({
      color: '#ffffff',
      roughness: 0.84,
      flatShading: true,
    })
  );

  const trunkInst = new THREE.InstancedMesh(trunkGeo, trunkMat, treeCount);
  const canopy1Inst = new THREE.InstancedMesh(canopy1Geo, canopyMat, treeCount);
  const canopy2Inst = new THREE.InstancedMesh(canopy2Geo, canopyMat, treeCount);
  trunkInst.castShadow = true;
  canopy1Inst.castShadow = true;
  canopy2Inst.castShadow = true;

  for (let i = 0; i < treeCount; i++) {
    const a = (i / treeCount) * Math.PI * 2 + (rand() - 0.5) * 0.18;
    const r = 17.5 + rand() * 19.0;
    const sc = 0.85 + rand() * 0.65;
    const x = Math.cos(a) * r;
    const z = Math.sin(a) * r;
    const rotY = rand() * Math.PI * 2;

    dummy.position.set(x, 1.05 * sc - 0.05, z);
    dummy.rotation.set(0, rotY, 0);
    dummy.scale.setScalar(sc);
    dummy.updateMatrix();
    trunkInst.setMatrixAt(i, dummy.matrix);

    dummy.position.set(x, 2.9 * sc, z);
    dummy.updateMatrix();
    canopy1Inst.setMatrixAt(i, dummy.matrix);

    dummy.position.set(x, 4.4 * sc, z);
    dummy.rotation.set(0, rotY + 0.5, 0);
    dummy.updateMatrix();
    canopy2Inst.setMatrixAt(i, dummy.matrix);

    const g = 0.36 + rand() * 0.16;
    color.setRGB(g * 0.58, g, g * 0.52);
    canopy1Inst.setColorAt(i, color);
    color.setRGB(g * 0.66, g * 1.12, g * 0.55);
    canopy2Inst.setColorAt(i, color);
  }
  trunkInst.instanceMatrix.needsUpdate = true;
  canopy1Inst.instanceMatrix.needsUpdate = true;
  canopy2Inst.instanceMatrix.needsUpdate = true;
  if (canopy1Inst.instanceColor) canopy1Inst.instanceColor.needsUpdate = true;
  if (canopy2Inst.instanceColor) canopy2Inst.instanceColor.needsUpdate = true;
  trunkInst.computeBoundingSphere();
  canopy1Inst.computeBoundingSphere();
  canopy2Inst.computeBoundingSphere();
  root.add(trunkInst, canopy1Inst, canopy2Inst);

  // 6. Stylized Grass Tufts around the clearing edge (80 instances)
  const tuftCount = 80;
  const tuftGeo = trackGeo(new THREE.ConeGeometry(0.18, 0.52, 4));
  const tuftMat = trackMat(
    new THREE.MeshStandardMaterial({ color: '#ffffff', roughness: 0.9, flatShading: true })
  );
  const tuftInst = new THREE.InstancedMesh(tuftGeo, tuftMat, tuftCount);
  for (let i = 0; i < tuftCount; i++) {
    const a = rand() * Math.PI * 2;
    const r = 12.6 + rand() * 14;
    const sc = 0.7 + rand() * 0.7;
    dummy.position.set(Math.cos(a) * r, 0.22 * sc - 0.04, Math.sin(a) * r);
    dummy.rotation.set((rand() - 0.5) * 0.25, rand() * Math.PI, (rand() - 0.5) * 0.25);
    dummy.scale.set(sc, sc * (0.9 + rand() * 0.4), sc);
    dummy.updateMatrix();
    tuftInst.setMatrixAt(i, dummy.matrix);
    color.setRGB(0.28 + rand() * 0.14, 0.45 + rand() * 0.18, 0.22 + rand() * 0.08);
    tuftInst.setColorAt(i, color);
  }
  tuftInst.instanceMatrix.needsUpdate = true;
  if (tuftInst.instanceColor) tuftInst.instanceColor.needsUpdate = true;
  tuftInst.computeBoundingSphere();
  root.add(tuftInst);

  // 7. Soft Radial Contact Shadows (never floating!)
  const shadowGeo = trackGeo(new THREE.PlaneGeometry(2.6, 2.6));
  shadowGeo.rotateX(-Math.PI / 2);
  const shadowMat = trackMat(
    new THREE.MeshBasicMaterial({
      map: textures.contactShadow,
      transparent: true,
      opacity: 0.72,
      depthWrite: false,
      polygonOffset: true,
      polygonOffsetFactor: -1,
      polygonOffsetUnits: -1,
    })
  );

  const enemyShadow = new THREE.Mesh(shadowGeo, shadowMat);
  enemyShadow.position.y = 0.015;
  root.add(enemyShadow);

  const heroShadow = new THREE.Mesh(shadowGeo, shadowMat);
  heroShadow.scale.setScalar(0.75);
  heroShadow.position.set(0, 0.015, 5.2);
  root.add(heroShadow);

  // 9. Click-to-move waypoint indicator ring
  const wpGeo = trackGeo(new THREE.RingGeometry(0.28, 0.4, 24));
  wpGeo.rotateX(-Math.PI / 2);
  const wpMat = trackMat(
    new THREE.MeshBasicMaterial({
      color: '#2dd4bf',
      transparent: true,
      opacity: 0,
      side: THREE.DoubleSide,
      depthWrite: false,
      polygonOffset: true,
      polygonOffsetFactor: -2,
      polygonOffsetUnits: -2,
    })
  );
  const waypointRing = new THREE.Mesh(wpGeo, wpMat);
  waypointRing.position.y = 0.03;
  root.add(waypointRing);

  return {
    root,
    groundRaycastMesh,
    enemyShadow,
    heroShadow,
    waypointRing,
    dispose: () => {
      for (const g of geometries) g.dispose();
      for (const m of materials) m.dispose();
    },
  };
}
