import * as THREE from 'three';

export interface ProceduralTextureSet {
  courtyardColor: THREE.CanvasTexture;
  courtyardBump: THREE.CanvasTexture;
  meadowColor: THREE.CanvasTexture;
  armorBump: THREE.CanvasTexture;
  maliceVeins: THREE.CanvasTexture;
  maliceBump: THREE.CanvasTexture;
  contactShadow: THREE.CanvasTexture;
  dispose: () => void;
}

function seededRandom(seed: number) {
  let s = seed % 2147483647;
  if (s <= 0) s += 2147483646;
  return () => {
    s = (s * 16807) % 2147483647;
    return (s - 1) / 2147483646;
  };
}

export function createProceduralTextures(maxAnisotropy: number): ProceduralTextureSet {
  // 1. Modern Sleek Carved Basalt Sanctuary Courtyard (Color + Bump)
  const size = 512;
  const colorCanvas = document.createElement('canvas');
  colorCanvas.width = size;
  colorCanvas.height = size;
  const ctx = colorCanvas.getContext('2d')!;

  const bumpCanvas = document.createElement('canvas');
  bumpCanvas.width = size;
  bumpCanvas.height = size;
  const bCtx = bumpCanvas.getContext('2d')!;

  const rand = seededRandom(4207);

  ctx.fillStyle = '#222832';
  ctx.fillRect(0, 0, size, size);
  bCtx.fillStyle = '#808080';
  bCtx.fillRect(0, 0, size, size);

  const cx = size / 2;
  const cy = size / 2;

  const rings = [46, 102, 158, 212, 252];
  for (let rIdx = 0; rIdx < rings.length; rIdx++) {
    const innerR = rIdx === 0 ? 0 : rings[rIdx - 1];
    const outerR = rings[rIdx];
    const segs = rIdx === 0 ? 1 : 8 + rIdx * 6;
    for (let s = 0; s < segs; s++) {
      const a0 = (s / segs) * Math.PI * 2;
      const a1 = ((s + 1) / segs) * Math.PI * 2;
      const base = 34 + Math.floor(rand() * 14);
      ctx.beginPath();
      if (rIdx === 0) {
        ctx.arc(cx, cy, outerR, 0, Math.PI * 2);
      } else {
        ctx.arc(cx, cy, outerR, a0, a1);
        ctx.arc(cx, cy, innerR, a1, a0, true);
      }
      ctx.closePath();
      ctx.fillStyle = `rgb(${base}, ${base + 6}, ${base + 14})`;
      ctx.fill();
      ctx.lineWidth = 2.5;
      ctx.strokeStyle = '#131820';
      ctx.stroke();

      const bVal = Math.floor(136 + rand() * 36);
      bCtx.beginPath();
      if (rIdx === 0) {
        bCtx.arc(cx, cy, outerR, 0, Math.PI * 2);
      } else {
        bCtx.arc(cx, cy, outerR, a0, a1);
        bCtx.arc(cx, cy, innerR, a1, a0, true);
      }
      bCtx.closePath();
      bCtx.fillStyle = `rgb(${bVal},${bVal},${bVal})`;
      bCtx.fill();
      bCtx.lineWidth = 3.5;
      bCtx.strokeStyle = '#202020';
      bCtx.stroke();
    }
  }

  // Modern glowing teal inlaid tactical rings & ticks
  ctx.strokeStyle = 'rgba(45, 212, 191, 0.38)';
  ctx.lineWidth = 2.5;
  ctx.beginPath();
  ctx.arc(cx, cy, 158, 0, Math.PI * 2);
  ctx.stroke();

  ctx.strokeStyle = 'rgba(45, 212, 191, 0.25)';
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.arc(cx, cy, 46, 0, Math.PI * 2);
  ctx.stroke();

  for (let i = 0; i < 16; i++) {
    const a = (i / 16) * Math.PI * 2;
    const isMajor = i % 4 === 0;
    ctx.strokeStyle = isMajor ? 'rgba(45, 212, 191, 0.5)' : 'rgba(148, 163, 184, 0.2)';
    ctx.lineWidth = isMajor ? 3 : 1.5;
    ctx.beginPath();
    ctx.moveTo(cx + Math.cos(a) * (isMajor ? 146 : 152), cy + Math.sin(a) * (isMajor ? 146 : 152));
    ctx.lineTo(cx + Math.cos(a) * (isMajor ? 170 : 164), cy + Math.sin(a) * (isMajor ? 170 : 164));
    ctx.stroke();
  }

  for (let i = 0; i < 220; i++) {
    const angle = rand() * Math.PI * 2;
    const dist = 56 + Math.pow(rand(), 0.72) * 195;
    const x = cx + Math.cos(angle) * dist;
    const y = cy + Math.sin(angle) * dist;
    const rad = 1.5 + rand() * 5.5;
    if (dist > 180 && rand() < 0.35) {
      ctx.fillStyle = `rgba(38, 78, 68, ${0.18 + rand() * 0.16})`;
    } else {
      ctx.fillStyle = `rgba(12, 16, 22, ${0.14 + rand() * 0.12})`;
    }
    ctx.beginPath();
    ctx.arc(x, y, rad, 0, Math.PI * 2);
    ctx.fill();
  }

  const courtyardColor = new THREE.CanvasTexture(colorCanvas);
  courtyardColor.colorSpace = THREE.SRGBColorSpace;
  courtyardColor.anisotropy = maxAnisotropy;

  const courtyardBump = new THREE.CanvasTexture(bumpCanvas);
  courtyardBump.anisotropy = maxAnisotropy;

  // 2. Modern Lush Deep-Emerald Highland Meadow
  const mCanvas = document.createElement('canvas');
  mCanvas.width = 512;
  mCanvas.height = 512;
  const mCtx = mCanvas.getContext('2d')!;
  mCtx.fillStyle = '#1b2b26';
  mCtx.fillRect(0, 0, 512, 512);

  for (let i = 0; i < 1200; i++) {
    const x = rand() * 512;
    const y = rand() * 512;
    const r = 4 + rand() * 16;
    const g = 46 + Math.floor(rand() * 24);
    const rr = 22 + Math.floor(rand() * 14);
    const b = 38 + Math.floor(rand() * 18);
    mCtx.fillStyle = `rgba(${rr}, ${g}, ${b}, 0.28)`;
    mCtx.beginPath();
    mCtx.arc(x, y, r, 0, Math.PI * 2);
    mCtx.fill();
  }

  const meadowColor = new THREE.CanvasTexture(mCanvas);
  meadowColor.colorSpace = THREE.SRGBColorSpace;
  meadowColor.wrapS = THREE.RepeatWrapping;
  meadowColor.wrapT = THREE.RepeatWrapping;
  meadowColor.repeat.set(10, 10);
  meadowColor.anisotropy = maxAnisotropy;

  // 3. Forged Dark Armor / Chitin Micro-Bump Texture
  const aCanvas = document.createElement('canvas');
  aCanvas.width = 256;
  aCanvas.height = 256;
  const aCtx = aCanvas.getContext('2d')!;
  aCtx.fillStyle = '#808080';
  aCtx.fillRect(0, 0, 256, 256);

  for (let i = 0; i < 700; i++) {
    const x = rand() * 256;
    const y = rand() * 256;
    const v = 90 + Math.floor(rand() * 76);
    aCtx.fillStyle = `rgba(${v},${v},${v},0.34)`;
    aCtx.beginPath();
    aCtx.ellipse(x, y, 2 + rand() * 8, 1 + rand() * 2.5, rand() * Math.PI, 0, Math.PI * 2);
    aCtx.fill();
  }
  const armorBump = new THREE.CanvasTexture(aCanvas);
  armorBump.wrapS = THREE.RepeatWrapping;
  armorBump.wrapT = THREE.RepeatWrapping;
  armorBump.repeat.set(2, 2);
  armorBump.anisotropy = maxAnisotropy;

  // 4. Procedural Malice / Gloom Glowing Corruption Vein Map + Matching Etched Crack Bump
  const vSize = 512;
  const veinCanvas = document.createElement('canvas');
  veinCanvas.width = vSize;
  veinCanvas.height = vSize;
  const vCtx = veinCanvas.getContext('2d')!;

  const vBumpCanvas = document.createElement('canvas');
  vBumpCanvas.width = vSize;
  vBumpCanvas.height = vSize;
  const vbCtx = vBumpCanvas.getContext('2d')!;

  vCtx.fillStyle = '#000000';
  vCtx.fillRect(0, 0, vSize, vSize);
  vbCtx.fillStyle = '#9a9a9a';
  vbCtx.fillRect(0, 0, vSize, vSize);

  const vRand = seededRandom(6661);
  // Draw organic forked Malice lightning/magma fissures (tile-friendly)
  const drawBranch = (
    x0: number,
    y0: number,
    angle: number,
    steps: number,
    width: number,
    depth: number
  ) => {
    let x = x0;
    let y = y0;
    let a = angle;

    for (let s = 0; s < steps; s++) {
      const len = 10 + vRand() * 14;
      a += (vRand() - 0.5) * 0.72;
      const nx = x + Math.cos(a) * len;
      const ny = y + Math.sin(a) * len;
      const w = Math.max(0.8, width * (1 - s / (steps * 1.15)));

      // Soft outer glow halo on emissive map
      vCtx.strokeStyle = 'rgba(180, 180, 180, 0.35)';
      vCtx.lineWidth = w * 3.0;
      vCtx.lineCap = 'round';
      vCtx.beginPath();
      vCtx.moveTo(x, y);
      vCtx.lineTo(nx, ny);
      vCtx.stroke();

      // Razor bright white core on emissive map (tinted by material.emissive)
      vCtx.strokeStyle = 'rgba(255, 255, 255, 0.95)';
      vCtx.lineWidth = w;
      vCtx.beginPath();
      vCtx.moveTo(x, y);
      vCtx.lineTo(nx, ny);
      vCtx.stroke();

      // Deep recessed groove on bump map
      vbCtx.strokeStyle = '#181818';
      vbCtx.lineWidth = w * 1.8;
      vbCtx.lineCap = 'round';
      vbCtx.beginPath();
      vbCtx.moveTo(x, y);
      vbCtx.lineTo(nx, ny);
      vbCtx.stroke();

      if (depth > 0 && vRand() < 0.28) {
        const forkAngle = a + (vRand() > 0.5 ? 1 : -1) * (0.45 + vRand() * 0.55);
        drawBranch(nx, ny, forkAngle, Math.max(4, Math.floor(steps * 0.6)), w * 0.75, depth - 1);
      }

      x = nx;
      y = ny;
    }
  };

  for (let i = 0; i < 18; i++) {
    const sx = vRand() * vSize;
    const sy = vRand() * vSize;
    drawBranch(sx, sy, vRand() * Math.PI * 2, 10 + Math.floor(vRand() * 10), 2.8 + vRand() * 2.2, 2);
  }

  // Subtle glowing corruption pores/embers
  for (let i = 0; i < 45; i++) {
    const px = vRand() * vSize;
    const py = vRand() * vSize;
    const pr = 1.5 + vRand() * 4.0;
    const g = vCtx.createRadialGradient(px, py, 0, px, py, pr * 2.2);
    g.addColorStop(0, 'rgba(255,255,255,0.85)');
    g.addColorStop(1, 'rgba(0,0,0,0)');
    vCtx.fillStyle = g;
    vCtx.beginPath();
    vCtx.arc(px, py, pr * 2.2, 0, Math.PI * 2);
    vCtx.fill();
  }

  const maliceVeins = new THREE.CanvasTexture(veinCanvas);
  maliceVeins.colorSpace = THREE.SRGBColorSpace;
  maliceVeins.wrapS = THREE.RepeatWrapping;
  maliceVeins.wrapT = THREE.RepeatWrapping;
  maliceVeins.repeat.set(1.5, 1.5);
  maliceVeins.anisotropy = maxAnisotropy;

  const maliceBump = new THREE.CanvasTexture(vBumpCanvas);
  maliceBump.wrapS = THREE.RepeatWrapping;
  maliceBump.wrapT = THREE.RepeatWrapping;
  maliceBump.repeat.set(1.5, 1.5);
  maliceBump.anisotropy = maxAnisotropy;

  // 5. Radial Contact Shadow Texture
  const sCanvas = document.createElement('canvas');
  sCanvas.width = 128;
  sCanvas.height = 128;
  const sCtx = sCanvas.getContext('2d')!;
  const grad = sCtx.createRadialGradient(64, 64, 6, 64, 64, 60);
  grad.addColorStop(0, 'rgba(3, 6, 10, 0.84)');
  grad.addColorStop(0.55, 'rgba(3, 6, 10, 0.38)');
  grad.addColorStop(1, 'rgba(3, 6, 10, 0)');
  sCtx.fillStyle = grad;
  sCtx.fillRect(0, 0, 128, 128);
  const contactShadow = new THREE.CanvasTexture(sCanvas);

  return {
    courtyardColor,
    courtyardBump,
    meadowColor,
    armorBump,
    maliceVeins,
    maliceBump,
    contactShadow,
    dispose: () => {
      courtyardColor.dispose();
      courtyardBump.dispose();
      meadowColor.dispose();
      armorBump.dispose();
      maliceVeins.dispose();
      maliceBump.dispose();
      contactShadow.dispose();
    },
  };
}
