import { useCallback, useEffect, useRef, useState } from 'react';
import { ControlDock } from './components/ControlDock';
import { JsonModal } from './components/JsonModal';
import { TopBar } from './components/TopBar';
import { Viewport3D, Viewport3DHandle } from './components/Viewport3D';
import { DEFAULT_HERO, normalizeHeroConfig } from './data/heroPresets';
import { DEFAULT_PRESETS, isVisibleArchetype, normalizeEnemyConfig } from './data/presets';
import { sfx } from './engine/audio';
import {
  CameraPreset,
  EnemyConfig,
  LiveArenaTelemetry,
  SceneAtmosphere,
  WorkspaceMode,
} from './types/enemy';
import { HeroConfig } from './types/hero';

const STORAGE_KEY = 'forja_de_bestias_bestiary_v7';
// Se lee pero no se reescribe: ahí quedan intactos los modelos de serie retirados que alguien editara
const V6_KEY = 'forja_de_bestias_bestiary_v6';
const HERO_STORAGE_KEY = 'forja_de_bestias_hero_v1';
const LEGACY_KEYS = [
  'forja_de_bestias_bestiary_v5',
  'forja_de_bestias_bestiary_v4',
  'forja_de_bestias_bestiary_v3',
  'forja_de_bestias_bestiary_v2',
  'forja_de_bestias_bestiary_v1',
];

/** De serie en su orden habitual y, detrás, las creaciones propias. */
const order = (id: string) => {
  const i = DEFAULT_PRESETS.findIndex((p) => p.id === id);
  return i < 0 ? DEFAULT_PRESETS.length : i;
};

function loadBestiary(): EnemyConfig[] {
  try {
    const raw = localStorage.getItem(STORAGE_KEY) ?? localStorage.getItem(V6_KEY);
    if (raw) {
      const parsed = JSON.parse(raw) as EnemyConfig[];
      if (Array.isArray(parsed) && parsed.length > 0) {
        // Fuera los modelos de serie retirados; las creaciones propias se conservan
        const normalized = parsed
          .map(normalizeEnemyConfig)
          .filter((item) => !String(item.id).startsWith('preset-') || isVisibleArchetype(item.appearance.archetype));
        const existingIds = new Set(normalized.map((item) => item.id));
        const missingPresets = DEFAULT_PRESETS.filter((p) => !existingIds.has(p.id));
        return [...normalized, ...missingPresets].sort((a, b) => order(a.id) - order(b.id));
      }
    }
    for (const key of LEGACY_KEYS) {
      const rawLegacy = localStorage.getItem(key);
      if (rawLegacy) {
        const parsedLegacy = JSON.parse(rawLegacy) as EnemyConfig[];
        if (Array.isArray(parsedLegacy)) {
          const customEntries = parsedLegacy
            .filter((item) => item && typeof item.id === 'string' && !item.id.startsWith('preset-'))
            .map(normalizeEnemyConfig);
          return [...DEFAULT_PRESETS, ...customEntries];
        }
      }
    }
  } catch {
    // Fall back safely to default presets
  }
  return DEFAULT_PRESETS;
}

function loadHero(): HeroConfig {
  try {
    const raw = localStorage.getItem(HERO_STORAGE_KEY);
    if (raw) {
      return normalizeHeroConfig(JSON.parse(raw) as Partial<HeroConfig>);
    }
  } catch {
    // Fall back safely to default Link-inspired hero
  }
  return structuredClone(DEFAULT_HERO);
}

export default function App() {
  const viewportRef = useRef<Viewport3DHandle | null>(null);
  const [bestiary, setBestiary] = useState<EnemyConfig[]>(() => loadBestiary());
  const [enemy, setEnemy] = useState<EnemyConfig>(() => structuredClone(loadBestiary()[0]));
  const [hero, setHero] = useState<HeroConfig>(() => loadHero());
  const [mode, setMode] = useState<WorkspaceMode>('studio');
  const [atmosphere, setAtmosphere] = useState<SceneAtmosphere>('sanctuary');
  const [dockCollapsed, setDockCollapsed] = useState(false);
  const [muted, setMuted] = useState(false);
  const [exportOpen, setExportOpen] = useState(false);
  const [savedNotice, setSavedNotice] = useState<string | null>(null);

  const [telemetry, setTelemetry] = useState<LiveArenaTelemetry>({
    enemyHp: enemy.stats.maxHp,
    enemyMaxHp: enemy.stats.maxHp,
    enraged: false,
    aiState: 'Patrulla',
    activeAttackName: null,
    distanceToHero: 4.8,
    heroHitsTaken: 0,
    lastDamageHearts: null,
    playerDetected: false,
  });

  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(bestiary));
    } catch {
      // Ignore storage quota errors
    }
  }, [bestiary]);

  useEffect(() => {
    try {
      localStorage.setItem(HERO_STORAGE_KEY, JSON.stringify(hero));
    } catch {
      // Ignore storage quota errors
    }
  }, [hero]);

  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      const tag = (e.target as HTMLElement | null)?.tagName;
      if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return;
      if (e.key === 'h' || e.key === 'H') {
        setDockCollapsed((prev) => !prev);
      }
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, []);

  const flashNotice = useCallback((msg: string) => {
    setSavedNotice(msg);
    window.setTimeout(() => setSavedNotice(null), 2000);
  }, []);

  const handleToggleMute = () => {
    const next = !muted;
    sfx.muted = next;
    setMuted(next);
  };

  const handleSaveToBestiary = () => {
    setBestiary((prev) => {
      const idx = prev.findIndex((item) => item.id === enemy.id);
      if (idx >= 0) {
        const copy = [...prev];
        copy[idx] = structuredClone(enemy);
        return copy;
      }
      return [...prev, structuredClone(enemy)];
    });
    flashNotice('Guardado en el bestiario');
  };

  const handleDuplicateEnemy = () => {
    const clone: EnemyConfig = {
      ...structuredClone(enemy),
      id: `custom-${Date.now()}`,
      name: `${enemy.name} II`,
    };
    setBestiary((prev) => [...prev, clone]);
    setEnemy(clone);
    flashNotice('Variante duplicada');
  };

  const handleDeleteFromBestiary = (id: string) => {
    setBestiary((prev) => {
      const next = prev.filter((item) => item.id !== id);
      if (enemy.id === id && next[0]) {
        setEnemy(structuredClone(next[0]));
      }
      return next.length > 0 ? next : DEFAULT_PRESETS;
    });
  };

  const handleResetDefault = () => {
    const base =
      DEFAULT_PRESETS.find((p) => p.id === enemy.id) || DEFAULT_PRESETS[0];
    setEnemy(structuredClone(base));
    flashNotice('Valores restablecidos');
  };

  const handleCameraPreset = (preset: CameraPreset) => {
    viewportRef.current?.setCameraPreset(preset);
  };

  return (
    <main className="relative w-screen h-screen overflow-hidden select-none">
      <Viewport3D
        ref={viewportRef}
        enemy={enemy}
        hero={hero}
        mode={mode}
        atmosphere={atmosphere}
        onTelemetry={setTelemetry}
      />

      <TopBar
        enemy={enemy}
        hero={hero}
        mode={mode}
        muted={muted}
        telemetry={telemetry}
        onModeChange={setMode}
        onToggleMute={handleToggleMute}
        onCameraPreset={handleCameraPreset}
        onOpenExport={() => setExportOpen(true)}
        onHeroAttack={() => viewportRef.current?.triggerHeroAttack()}
        onTriggerParry={() => viewportRef.current?.triggerParry()}
        onResetArena={() => viewportRef.current?.resetArena()}
      />

      <ControlDock
        enemy={enemy}
        hero={hero}
        bestiary={bestiary}
        collapsed={dockCollapsed}
        mode={mode}
        atmosphere={atmosphere}
        savedNotice={savedNotice}
        onToggleCollapsed={() => setDockCollapsed((c) => !c)}
        onUpdateEnemy={setEnemy}
        onUpdateHero={setHero}
        onTriggerTestAttack={(id) => viewportRef.current?.triggerTestAttack(id)}
        onStomp={() => viewportRef.current?.triggerStomp()}
        onTriggerHeroAttack={() => viewportRef.current?.triggerHeroAttack()}
        onTriggerHeroParry={() => viewportRef.current?.triggerParry()}
        onCameraPreset={handleCameraPreset}
        onAtmosphereChange={setAtmosphere}
        onModeChange={setMode}
        onSelectPreset={(item) => setEnemy(structuredClone(item))}
        onSaveToBestiary={handleSaveToBestiary}
        onDuplicateEnemy={handleDuplicateEnemy}
        onDeleteFromBestiary={handleDeleteFromBestiary}
        onResetDefault={handleResetDefault}
      />

      {exportOpen && (
        <JsonModal
          enemy={enemy}
          onImport={(imported) => {
            setEnemy(imported);
            setBestiary((prev) => [...prev, imported]);
            flashNotice('Enemigo importado');
          }}
          onClose={() => setExportOpen(false)}
        />
      )}
    </main>
  );
}
