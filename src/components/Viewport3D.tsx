import { forwardRef, useEffect, useImperativeHandle, useRef, useState } from 'react';
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { buildRuinsArena } from '../engine/arenaBuilder';
import { buildEnemyModel, EnemyRig } from '../engine/enemyBuilder';
import { buildHeroModel, HeroRig } from '../engine/heroBuilder';
import { CombatSimulation } from '../engine/simulation';
import { createProceduralTextures, ProceduralTextureSet } from '../engine/textures';
import {
  CameraPreset,
  EnemyConfig,
  LiveArenaTelemetry,
  SceneAtmosphere,
  WorkspaceMode,
} from '../types/enemy';
import { HeroConfig } from '../types/hero';

export interface Viewport3DHandle {
  triggerTestAttack: (attackId?: string) => void;
  triggerStomp: () => void;
  triggerHeroAttack: () => void;
  damageEnemy: (amount: number) => void;
  triggerParry: () => void;
  resetArena: () => void;
  setCameraPreset: (preset: CameraPreset) => void;
}

interface Viewport3DProps {
  enemy: EnemyConfig;
  hero: HeroConfig;
  mode: WorkspaceMode;
  atmosphere: SceneAtmosphere;
  onTelemetry: (t: LiveArenaTelemetry) => void;
}

const CAMERA_PRESETS: Record<CameraPreset, { pos: [number, number, number]; target: [number, number, number] }> = {
  hero: { pos: [4.3, 3.0, 6.2], target: [0, 1.25, 0] },
  front: { pos: [0.0, 2.2, 6.4], target: [0, 1.2, 0] },
  tactical: { pos: [0.0, 12.6, 14.0], target: [0, 0.6, 1.2] },
  closeup: { pos: [2.1, 2.1, 3.0], target: [0, 1.4, 0] },
};

const HERO_FORGE_CAMERA = {
  pos: [2.65, 2.0, 4.3] as [number, number, number],
  target: [0, 1.02, 0] as [number, number, number],
};

const ATMOSPHERE_RIGS: Record<
  SceneAtmosphere,
  {
    bg: string;
    fogDensity: number;
    keyColor: string;
    keyIntensity: number;
    hemiSky: string;
    hemiGround: string;
    hemiIntensity: number;
    rimColor: string;
    rimIntensity: number;
  }
> = {
  sanctuary: {
    bg: '#15202b',
    fogDensity: 0.018,
    keyColor: '#ffe8cc',
    keyIntensity: 2.35,
    hemiSky: '#68b8c9',
    hemiGround: '#1a2726',
    hemiIntensity: 0.95,
    rimColor: '#38e8d2',
    rimIntensity: 1.35,
  },
  studio: {
    bg: '#10141c',
    fogDensity: 0.024,
    keyColor: '#f5f8ff',
    keyIntensity: 2.4,
    hemiSky: '#9db4d4',
    hemiGround: '#161b24',
    hemiIntensity: 0.85,
    rimColor: '#60a5fa',
    rimIntensity: 1.45,
  },
  sunset: {
    bg: '#322938',
    fogDensity: 0.017,
    keyColor: '#ffb97a',
    keyIntensity: 2.55,
    hemiSky: '#d98a73',
    hemiGround: '#24202b',
    hemiIntensity: 0.9,
    rimColor: '#5eead4',
    rimIntensity: 1.15,
  },
};

const _camTargetPos = new THREE.Vector3();
const _camTargetLook = new THREE.Vector3();
const _targetBg = new THREE.Color();
const _targetKey = new THREE.Color();
const _targetHemiSky = new THREE.Color();
const _targetHemiGround = new THREE.Color();
const _targetRim = new THREE.Color();

function detectSoftwareWebGL(): boolean {
  try {
    const gl = document.createElement('canvas').getContext('webgl2');
    if (!gl) return true;
    const ext = gl.getExtension('WEBGL_debug_renderer_info');
    const param = ext ? ext.UNMASKED_RENDERER_WEBGL : gl.RENDERER;
    const gpu = String(gl.getParameter(param));
    gl.getExtension('WEBGL_lose_context')?.loseContext();
    return /SwiftShader|llvmpipe|softpipe|Software|Basic Render/i.test(gpu);
  } catch {
    return true;
  }
}

export const Viewport3D = forwardRef<Viewport3DHandle, Viewport3DProps>(
  function Viewport3D({ enemy, hero, mode, atmosphere, onTelemetry }, ref) {
    const mountRef = useRef<HTMLDivElement | null>(null);
    const [contextError, setContextError] = useState<string | null>(null);

    const simRef = useRef<CombatSimulation | null>(null);
    const sceneRef = useRef<THREE.Scene | null>(null);
    const texturesRef = useRef<ProceduralTextureSet | null>(null);
    const enemyRigRef = useRef<EnemyRig | null>(null);
    const heroRigRef = useRef<HeroRig | null>(null);
    const isSoftwareGlRef = useRef<boolean>(false);

    const cameraGoalRef = useRef<{
      active: boolean;
      pos: THREE.Vector3;
      look: THREE.Vector3;
    }>({
      active: false,
      pos: new THREE.Vector3(...CAMERA_PRESETS.hero.pos),
      look: new THREE.Vector3(...CAMERA_PRESETS.hero.target),
    });

    const latestEnemyRef = useRef(enemy);
    const latestHeroRef = useRef(hero);
    const latestModeRef = useRef(mode);
    const latestAtmosphereRef = useRef(atmosphere);
    const onTelemetryRef = useRef(onTelemetry);
    latestEnemyRef.current = enemy;
    latestHeroRef.current = hero;
    latestModeRef.current = mode;
    latestAtmosphereRef.current = atmosphere;
    onTelemetryRef.current = onTelemetry;

    const appearanceKey = JSON.stringify({
      archetype: enemy.appearance.archetype,
      scale: enemy.appearance.scale,
      primaryColor: enemy.appearance.primaryColor,
      secondaryColor: enemy.appearance.secondaryColor,
      accentColor: enemy.appearance.accentColor,
      element: enemy.appearance.element,
      weapon: enemy.appearance.weapon,
      hasShield: enemy.appearance.hasShield,
      hasCrest: enemy.appearance.hasCrest,
      hasWings: enemy.appearance.hasWings,
      hasTail: enemy.appearance.hasTail,
    });

    const heroKey = JSON.stringify({
      armorSet: hero.armorSet,
      headgear: hero.headgear,
      weapon: hero.weapon,
      shield: hero.shield,
      cape: hero.cape,
      tunicColor: hero.tunicColor,
      trimColor: hero.trimColor,
      hairColor: hero.hairColor,
      capeColor: hero.capeColor,
      scale: hero.scale,
    });

    useImperativeHandle(ref, () => ({
      triggerTestAttack: (attackId?: string) => {
        simRef.current?.triggerTestAttack(attackId);
      },
      triggerStomp: () => simRef.current?.triggerStomp(),
      triggerHeroAttack: () => {
        simRef.current?.triggerHeroAttack();
      },
      damageEnemy: (amount: number) => {
        simRef.current?.damageEnemy(amount);
      },
      triggerParry: () => {
        simRef.current?.triggerParryTest();
      },
      resetArena: () => {
        simRef.current?.resetArena();
      },
      setCameraPreset: (preset: CameraPreset) => {
        const p =
          latestModeRef.current === 'hero' && preset === 'hero'
            ? HERO_FORGE_CAMERA
            : CAMERA_PRESETS[preset];
        cameraGoalRef.current.pos.set(p.pos[0], p.pos[1], p.pos[2]);
        cameraGoalRef.current.look.set(p.target[0], p.target[1], p.target[2]);
        cameraGoalRef.current.active = true;
      },
    }));

    // Mount Three.js scene ONCE
    useEffect(() => {
      const container = mountRef.current;
      if (!container) return;

      const isSoftwareGl = detectSoftwareWebGL();
      isSoftwareGlRef.current = isSoftwareGl;

      let renderer: THREE.WebGLRenderer;
      try {
        renderer = new THREE.WebGLRenderer({
          antialias: !isSoftwareGl,
          powerPreference: 'high-performance',
        });
      } catch {
        setContextError('No se pudo inicializar WebGL en este navegador.');
        return;
      }

      renderer.outputColorSpace = THREE.SRGBColorSpace;
      renderer.toneMapping = THREE.ACESFilmicToneMapping;
      renderer.toneMappingExposure = 1.12;
      renderer.setPixelRatio(isSoftwareGl ? 1 : Math.min(window.devicePixelRatio, 2));
      renderer.shadowMap.enabled = !isSoftwareGl;
      renderer.shadowMap.type = THREE.PCFSoftShadowMap;
      renderer.setSize(container.clientWidth, container.clientHeight);
      renderer.domElement.style.display = 'block';
      renderer.domElement.style.width = '100%';
      renderer.domElement.style.height = '100%';
      container.appendChild(renderer.domElement);

      const handleContextLost = (e: Event) => {
        e.preventDefault();
        setContextError('Contexto WebGL interrumpido. Intentando restaurar…');
      };
      const handleContextRestored = () => {
        setContextError(null);
      };
      renderer.domElement.addEventListener('webglcontextlost', handleContextLost);
      renderer.domElement.addEventListener('webglcontextrestored', handleContextRestored);

      const initialRigCfg = ATMOSPHERE_RIGS[latestAtmosphereRef.current];
      const scene = new THREE.Scene();
      const bgCol = new THREE.Color(initialRigCfg.bg);
      scene.background = bgCol;
      const fog = new THREE.FogExp2(initialRigCfg.bg, initialRigCfg.fogDensity);
      scene.fog = fog;
      sceneRef.current = scene;

      // Mandatory Studio Environment Reflections (PMREM + RoomEnvironment) on every device
      const pmrem = new THREE.PMREMGenerator(renderer);
      const envRT = pmrem.fromScene(new RoomEnvironment(), 0.04);
      scene.environment = envRT.texture;
      pmrem.dispose();

      // Cinematic 3-Point PBR Lighting Rig
      const hemi = new THREE.HemisphereLight(
        initialRigCfg.hemiSky,
        initialRigCfg.hemiGround,
        initialRigCfg.hemiIntensity
      );
      hemi.position.set(0, 35, 0);
      scene.add(hemi);

      const keyLight = new THREE.DirectionalLight(initialRigCfg.keyColor, initialRigCfg.keyIntensity);
      keyLight.position.set(10, 17, 11);
      keyLight.castShadow = !isSoftwareGl;
      keyLight.shadow.mapSize.set(1024, 1024);
      keyLight.shadow.camera.near = 2;
      keyLight.shadow.camera.far = 48;
      const d = 15;
      keyLight.shadow.camera.left = -d;
      keyLight.shadow.camera.right = d;
      keyLight.shadow.camera.top = d;
      keyLight.shadow.camera.bottom = -d;
      keyLight.shadow.bias = -0.0005;
      keyLight.shadow.normalBias = 0.025;
      scene.add(keyLight);

      const rimLight = new THREE.DirectionalLight(initialRigCfg.rimColor, initialRigCfg.rimIntensity);
      rimLight.position.set(-10, 8, -12);
      scene.add(rimLight);

      const camera = new THREE.PerspectiveCamera(
        45,
        container.clientWidth / Math.max(1, container.clientHeight),
        0.1,
        160
      );
      camera.position.set(...CAMERA_PRESETS.hero.pos);

      const controls = new OrbitControls(camera, renderer.domElement);
      controls.enableDamping = !isSoftwareGl;
      controls.dampingFactor = 0.06;
      controls.maxPolarAngle = Math.PI * 0.47;
      controls.minPolarAngle = 0.14;
      controls.minDistance = 2.4;
      controls.maxDistance = 26;
      controls.target.set(...CAMERA_PRESETS.hero.target);
      controls.update();

      const cancelCamTransition = () => {
        cameraGoalRef.current.active = false;
      };
      controls.addEventListener('start', cancelCamTransition);

      const textures = createProceduralTextures(renderer.capabilities.getMaxAnisotropy());
      texturesRef.current = textures;

      const arena = buildRuinsArena(textures);
      scene.add(arena.root);

      const initialRig = buildEnemyModel(latestEnemyRef.current.appearance, textures, isSoftwareGl);
      scene.add(initialRig.root);
      enemyRigRef.current = initialRig;

      const initialHeroRig = buildHeroModel(latestHeroRef.current, textures, isSoftwareGl);
      scene.add(initialHeroRig.root);
      heroRigRef.current = initialHeroRig;

      const sim = new CombatSimulation(
        scene,
        arena,
        initialRig,
        initialHeroRig,
        latestEnemyRef.current,
        latestHeroRef.current,
        (t) => onTelemetryRef.current(t)
      );
      simRef.current = sim;

      if (!isSoftwareGl) {
        renderer.compile(scene, camera);
      }

      // Click-to-move Hero Dummy on Layer 1 in Arena Mode
      const raycaster = new THREE.Raycaster();
      raycaster.layers.set(1);
      const ndc = new THREE.Vector2();
      let pointerDownX = 0;
      let pointerDownY = 0;

      const onPointerDown = (e: PointerEvent) => {
        pointerDownX = e.clientX;
        pointerDownY = e.clientY;
      };
      const onPointerUp = (e: PointerEvent) => {
        if (latestModeRef.current !== 'arena') return;
        const distPx = Math.hypot(e.clientX - pointerDownX, e.clientY - pointerDownY);
        if (distPx > 6) return;
        const rect = renderer.domElement.getBoundingClientRect();
        ndc.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
        ndc.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
        raycaster.setFromCamera(ndc, camera);
        const hits = raycaster.intersectObject(arena.groundRaycastMesh, false);
        if (hits.length > 0) {
          sim.setHeroDestination(hits[0].point);
        }
      };
      renderer.domElement.addEventListener('pointerdown', onPointerDown);
      renderer.domElement.addEventListener('pointerup', onPointerUp);

      const onKeyDown = (e: KeyboardEvent) => {
        const tag = (e.target as HTMLElement | null)?.tagName;
        if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return;
        sim.keysPressed[e.code] = true;
        if (e.code === 'Space' && !e.repeat && (latestModeRef.current === 'arena' || latestModeRef.current === 'hero')) {
          e.preventDefault();
          sim.triggerHeroAttack();
        } else if (e.code === 'KeyF' && !e.repeat && (latestModeRef.current === 'arena' || latestModeRef.current === 'hero')) {
          sim.triggerParryTest();
        }
      };
      const onKeyUp = (e: KeyboardEvent) => {
        sim.keysPressed[e.code] = false;
      };
      window.addEventListener('keydown', onKeyDown);
      window.addEventListener('keyup', onKeyUp);

      const handleResize = () => {
        if (!container) return;
        const w = container.clientWidth;
        const h = Math.max(1, container.clientHeight);
        camera.aspect = w / h;
        camera.updateProjectionMatrix();
        renderer.setSize(w, h);
      };
      window.addEventListener('resize', handleResize);

      let frameId = 0;
      let disposed = false;
      let lastTime = performance.now();

      function afterDraw(cb: () => void) {
        const gl = renderer.getContext() as WebGL2RenderingContext;
        if (!gl || typeof gl.fenceSync !== 'function') {
          frameId = window.setTimeout(cb, 80);
          return;
        }
        const sync = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0);
        gl.flush();
        const poll = () => {
          if (disposed) {
            if (sync) gl.deleteSync(sync);
            return;
          }
          const state = sync && gl.getSyncParameter(sync, gl.SYNC_STATUS);
          if (state === gl.UNSIGNALED) {
            frameId = window.setTimeout(poll, 5);
          } else {
            if (sync) gl.deleteSync(sync);
            frameId = window.setTimeout(cb, 80);
          }
        };
        frameId = window.setTimeout(poll, 5);
      }

      const tick = () => {
        if (disposed) return;
        const now = performance.now();
        const dt = Math.min((now - lastTime) / 1000, 0.1);
        lastTime = now;

        // Smoothly damp atmospheric lighting preset transitions
        const rigCfg = ATMOSPHERE_RIGS[latestAtmosphereRef.current];
        const envFactor = 1 - Math.exp(-5.0 * dt);
        _targetBg.set(rigCfg.bg);
        bgCol.lerp(_targetBg, envFactor);
        fog.color.copy(bgCol);
        fog.density = THREE.MathUtils.damp(fog.density, rigCfg.fogDensity, 5.0, dt);

        _targetKey.set(rigCfg.keyColor);
        keyLight.color.lerp(_targetKey, envFactor);
        keyLight.intensity = THREE.MathUtils.damp(keyLight.intensity, rigCfg.keyIntensity, 5.0, dt);

        _targetHemiSky.set(rigCfg.hemiSky);
        _targetHemiGround.set(rigCfg.hemiGround);
        hemi.color.lerp(_targetHemiSky, envFactor);
        hemi.groundColor.lerp(_targetHemiGround, envFactor);
        hemi.intensity = THREE.MathUtils.damp(hemi.intensity, rigCfg.hemiIntensity, 5.0, dt);

        _targetRim.set(rigCfg.rimColor);
        rimLight.color.lerp(_targetRim, envFactor);
        rimLight.intensity = THREE.MathUtils.damp(rimLight.intensity, rigCfg.rimIntensity, 5.0, dt);

        // Smooth camera preset transition
        if (cameraGoalRef.current.active) {
          const factor = 1 - Math.exp(-6.5 * dt);
          _camTargetPos.copy(cameraGoalRef.current.pos);
          _camTargetLook.copy(cameraGoalRef.current.look);
          camera.position.lerp(_camTargetPos, factor);
          controls.target.lerp(_camTargetLook, factor);
          if (
            camera.position.distanceToSquared(_camTargetPos) < 0.002 &&
            controls.target.distanceToSquared(_camTargetLook) < 0.002
          ) {
            camera.position.copy(_camTargetPos);
            controls.target.copy(_camTargetLook);
            cameraGoalRef.current.active = false;
          }
        }

        controls.update();
        sim.update(dt);
        renderer.render(scene, camera);

        if (isSoftwareGl) {
          afterDraw(tick);
        } else {
          frameId = requestAnimationFrame(tick);
        }
      };

      tick();

      return () => {
        disposed = true;
        cancelAnimationFrame(frameId);
        clearTimeout(frameId);
        window.removeEventListener('resize', handleResize);
        window.removeEventListener('keydown', onKeyDown);
        window.removeEventListener('keyup', onKeyUp);
        controls.removeEventListener('start', cancelCamTransition);
        renderer.domElement.removeEventListener('pointerdown', onPointerDown);
        renderer.domElement.removeEventListener('pointerup', onPointerUp);
        renderer.domElement.removeEventListener('webglcontextlost', handleContextLost);
        renderer.domElement.removeEventListener('webglcontextrestored', handleContextRestored);
        controls.dispose();
        sim.dispose();
        enemyRigRef.current?.dispose();
        heroRigRef.current?.dispose();
        arena.dispose();
        textures.dispose();
        envRT.dispose();
        renderer.dispose();
        if (renderer.domElement.parentNode === container) {
          container.removeChild(renderer.domElement);
        }
      };
    }, []);

    useEffect(() => {
      const scene = sceneRef.current;
      const textures = texturesRef.current;
      const sim = simRef.current;
      if (!scene || !textures || !sim) return;

      const oldRig = enemyRigRef.current;
      if (oldRig) {
        scene.remove(oldRig.root);
        oldRig.dispose();
      }
      const nextRig = buildEnemyModel(enemy.appearance, textures, isSoftwareGlRef.current);
      scene.add(nextRig.root);
      enemyRigRef.current = nextRig;
      sim.setEnemyRig(nextRig);
      // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [appearanceKey]);

    useEffect(() => {
      const scene = sceneRef.current;
      const textures = texturesRef.current;
      const sim = simRef.current;
      if (!scene || !textures || !sim) return;

      const oldHero = heroRigRef.current;
      if (oldHero) {
        scene.remove(oldHero.root);
        oldHero.dispose();
      }
      const nextHero = buildHeroModel(hero, textures, isSoftwareGlRef.current);
      scene.add(nextHero.root);
      heroRigRef.current = nextHero;
      sim.setHeroRig(nextHero);
      sim.setHeroConfig(hero);
      // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [heroKey]);

    useEffect(() => {
      simRef.current?.setConfig(enemy);
    }, [enemy]);

    useEffect(() => {
      simRef.current?.setHeroConfig(hero);
    }, [hero]);

    useEffect(() => {
      simRef.current?.setMode(mode);
      const preset =
        mode === 'arena'
          ? CAMERA_PRESETS.tactical
          : mode === 'hero'
            ? HERO_FORGE_CAMERA
            : CAMERA_PRESETS.hero;
      cameraGoalRef.current.pos.set(preset.pos[0], preset.pos[1], preset.pos[2]);
      cameraGoalRef.current.look.set(preset.target[0], preset.target[1], preset.target[2]);
      cameraGoalRef.current.active = true;
    }, [mode]);

    return (
      <div className="fixed inset-0 w-full h-full bg-[#090c11]">
        <div ref={mountRef} className="w-full h-full" />
        {contextError && (
          <div className="fixed inset-0 z-30 flex items-center justify-center bg-[#090c11]/95 px-6 text-center">
            <div className="max-w-md border border-white/10 bg-[#11161f] p-6 rounded-2xl">
              <p className="font-display text-lg font-semibold text-white mb-2">Visor 3D en pausa</p>
              <p className="text-sm text-slate-400">{contextError}</p>
            </div>
          </div>
        )}
      </div>
    );
  }
);
