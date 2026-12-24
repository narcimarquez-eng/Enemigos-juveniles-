import { useEffect, useState } from 'react';
import {
  ChevronDown,
  ChevronUp,
  Copy,
  Play,
  Plus,
  RotateCcw,
  Save,
  Search,
  Shield,
  Sun,
  Swords,
  Sparkles,
  Trash2,
} from 'lucide-react';
import {
  computeHeroCombatSummary,
  HERO_ARMOR_META,
  HERO_CAPE_LABELS,
  HERO_HEADGEAR_LABELS,
  HERO_PRESETS,
  HERO_SHIELD_LABELS,
  HERO_WEAPON_META,
} from '../data/heroPresets';
import {
  AFFINITY_LABELS,
  ARCHETYPE_LABELS,
  ATTACK_PATTERN_LABELS,
  COMBAT_STYLE_LABELS,
  computeEnemyMetrics,
  DEFAULT_PRESETS,
  ELEMENT_META,
  getCreatureCategory,
  INFANTIL_ARCHETYPES,
  isCharmingArchetype,
  JUVENIL_ARCHETYPES,
  LOOT_LABELS,
  OSCURO_ARCHETYPES,
  PARRY_REACTION_LABELS,
  PATROL_LABELS,
  STATUS_EFFECT_LABELS,
  WEAPON_LABELS,
} from '../data/presets';
import {
  AffinityModifier,
  AttackPattern,
  CameraPreset,
  CombatStyle,
  CreatureCategory,
  ElementType,
  EnemyArchetype,
  EnemyAttack,
  EnemyConfig,
  LootDrop,
  ParryReaction,
  PatrolPattern,
  SceneAtmosphere,
  StatusEffect,
  WeaponType,
  WorkspaceMode,
} from '../types/enemy';
import {
  HeroArmorSet,
  HeroCapeStyle,
  HeroConfig,
  HeroHeadgearType,
  HeroShieldType,
  HeroWeaponType,
} from '../types/hero';

type DockTab = 'model' | 'hero' | 'stats' | 'attacks' | 'ai' | 'bestiary';

interface ControlDockProps {
  enemy: EnemyConfig;
  hero: HeroConfig;
  bestiary: EnemyConfig[];
  collapsed: boolean;
  mode: WorkspaceMode;
  atmosphere: SceneAtmosphere;
  savedNotice: string | null;
  onToggleCollapsed: () => void;
  onUpdateEnemy: (next: EnemyConfig) => void;
  onUpdateHero: (next: HeroConfig) => void;
  onTriggerTestAttack: (attackId?: string) => void;
  onTriggerHeroAttack: () => void;
  onTriggerHeroParry: () => void;
  onCameraPreset: (preset: CameraPreset) => void;
  onAtmosphereChange: (atmo: SceneAtmosphere) => void;
  onModeChange: (mode: WorkspaceMode) => void;
  onSelectPreset: (item: EnemyConfig) => void;
  onSaveToBestiary: () => void;
  onDuplicateEnemy: () => void;
  onDeleteFromBestiary: (id: string) => void;
  onResetDefault: () => void;
}

const ELEMENTS: ElementType[] = ['physical', 'fire', 'ice', 'lightning', 'shadow'];
const WEAPONS: WeaponType[] = ['sword', 'axe', 'spear', 'staff', 'bow', 'none'];
const AFFINITIES: AffinityModifier[] = ['weak', 'normal', 'resist', 'immune'];

const CHARMING_SWATCHES = [
  { name: 'Volt', primary: '#f59e0b', secondary: '#fffbeb', accent: '#38bdf8' },
  { name: 'Aqua', primary: '#06b6d4', secondary: '#f59e0b', accent: '#e0f2fe' },
  { name: 'Prisma', primary: '#6366f1', secondary: '#334155', accent: '#22d3ee' },
  { name: 'Solar', primary: '#ea580c', secondary: '#1e293b', accent: '#facc15' },
  { name: 'Bosque', primary: '#4ade80', secondary: '#a16207', accent: '#fde047' },
  { name: 'Coral', primary: '#fb7185', secondary: '#fde68a', accent: '#38bdf8' },
];

const DARK_SWATCHES = [
  { name: 'Malicia', primary: '#1b1720', secondary: '#0c0910', accent: '#ff3b5c' },
  { name: 'Cataclismo', primary: '#2b161b', secondary: '#140b0e', accent: '#e11d48' },
  { name: 'Abismo', primary: '#221833', secondary: '#0e0a18', accent: '#a855f7' },
  { name: 'Obsidiana', primary: '#202632', secondary: '#0e1218', accent: '#2dd4bf' },
  { name: 'Escarcha', primary: '#1d2f45', secondary: '#0d1724', accent: '#38bdf8' },
  { name: 'Hueso', primary: '#3d3630', secondary: '#1c1816', accent: '#d9c498' },
];

function RangeField({
  label,
  value,
  display,
  min,
  max,
  step,
  onChange,
}: {
  label: string;
  value: number;
  display: string;
  min: number;
  max: number;
  step: number;
  onChange: (val: number) => void;
}) {
  const pct = Math.max(0, Math.min(100, ((value - min) / Math.max(0.0001, max - min)) * 100));
  return (
    <div>
      <div className="flex items-center justify-between text-xs mb-1.5">
        <span className="text-slate-400">{label}</span>
        <span className="font-mono-num text-slate-100 font-medium">{display}</span>
      </div>
      <input
        type="range"
        min={min}
        max={max}
        step={step}
        value={value}
        onChange={(e) => onChange(Number(e.target.value))}
        className="w-full forge-slider"
        style={{
          background: `linear-gradient(to right, #14b8a6 0%, #14b8a6 ${pct}%, rgba(255,255,255,0.12) ${pct}%, rgba(255,255,255,0.12) 100%)`,
        }}
      />
    </div>
  );
}

function ToggleSwitch({
  label,
  checked,
  onChange,
}: {
  label: string;
  checked: boolean;
  onChange: (next: boolean) => void;
}) {
  return (
    <button
      type="button"
      role="switch"
      aria-checked={checked}
      onClick={() => onChange(!checked)}
      className="inline-flex items-center gap-2.5 text-xs text-slate-300 hover:text-white transition-colors cursor-pointer"
    >
      <span
        className={`relative inline-flex h-5 w-9 shrink-0 items-center rounded-full transition-colors ${
          checked ? 'bg-[#14b8a6]' : 'bg-white/15'
        }`}
      >
        <span
          className={`inline-block h-3.5 w-3.5 rounded-full bg-white shadow transition-transform ${
            checked ? 'translate-x-4.5' : 'translate-x-1'
          }`}
        />
      </span>
      <span className="whitespace-nowrap">{label}</span>
    </button>
  );
}

export function ControlDock({
  enemy,
  hero,
  bestiary,
  collapsed,
  mode,
  atmosphere,
  savedNotice,
  onToggleCollapsed,
  onUpdateEnemy,
  onUpdateHero,
  onTriggerTestAttack,
  onTriggerHeroAttack,
  onTriggerHeroParry,
  onCameraPreset,
  onAtmosphereChange,
  onModeChange,
  onSelectPreset,
  onSaveToBestiary,
  onDuplicateEnemy,
  onDeleteFromBestiary,
  onResetDefault,
}: ControlDockProps) {
  const [tab, setTab] = useState<DockTab>('model');
  const [styleGroup, setStyleGroup] = useState<CreatureCategory>(() =>
    getCreatureCategory(enemy.appearance.archetype)
  );
  const [archSearch, setArchSearch] = useState('');
  const [bestiaryFilter, setBestiaryFilter] = useState<'all' | CreatureCategory>('all');
  const [bestiarySearch, setBestiarySearch] = useState('');
  const [selectedAttackId, setSelectedAttackId] = useState<string>(enemy.attacks[0]?.id || '');

  useEffect(() => {
    if (mode === 'hero') {
      setTab('hero');
    } else if (mode === 'studio') {
      setTab((prev) => (prev === 'hero' ? 'model' : prev));
    }
  }, [mode]);

  const heroCombat = computeHeroCombatSummary(hero);
  const patchHero = (patch: Partial<HeroConfig>) => {
    onUpdateHero({ ...hero, ...patch });
  };

  const isCurrentCharming = isCharmingArchetype(enemy.appearance.archetype);
  const allArchetypes: EnemyArchetype[] = [
    ...INFANTIL_ARCHETYPES,
    ...JUVENIL_ARCHETYPES,
    ...OSCURO_ARCHETYPES,
  ];
  const normalizedArchQuery = archSearch.trim().toLowerCase();
  const categoryArchetypes =
    styleGroup === 'infantil'
      ? INFANTIL_ARCHETYPES
      : styleGroup === 'juvenil'
        ? JUVENIL_ARCHETYPES
        : OSCURO_ARCHETYPES;
  const visibleArchetypes = normalizedArchQuery
    ? allArchetypes.filter((arch) =>
        ARCHETYPE_LABELS[arch].toLowerCase().includes(normalizedArchQuery)
      )
    : categoryArchetypes;

  const activeSwatches = isCurrentCharming ? CHARMING_SWATCHES : DARK_SWATCHES;
  const normalizedBestiaryQuery = bestiarySearch.trim().toLowerCase();
  const filteredBestiary = bestiary.filter((item) => {
    if (bestiaryFilter !== 'all' && getCreatureCategory(item.appearance.archetype) !== bestiaryFilter) {
      return false;
    }
    if (normalizedBestiaryQuery) {
      const label = ARCHETYPE_LABELS[item.appearance.archetype].toLowerCase();
      return (
        item.name.toLowerCase().includes(normalizedBestiaryQuery) ||
        label.includes(normalizedBestiaryQuery)
      );
    }
    return true;
  });

  const skillAttack = enemy.attacks.find((a) => a.skill);
  const activeAttack =
    enemy.attacks.find((a) => a.id === selectedAttackId) || enemy.attacks[0] || null;

  const metrics = computeEnemyMetrics(enemy);

  const patchAppearance = (patch: Partial<EnemyConfig['appearance']>) => {
    onUpdateEnemy({
      ...enemy,
      appearance: { ...enemy.appearance, ...patch },
    });
  };

  const handleSelectArchetype = (arch: EnemyArchetype) => {
    setStyleGroup(getCreatureCategory(arch));
    const matchingPreset = DEFAULT_PRESETS.find((p) => p.appearance.archetype === arch);
    if (matchingPreset) {
      patchAppearance({
        ...matchingPreset.appearance,
        scale: enemy.appearance.scale,
      });
      return;
    }
    patchAppearance({ archetype: arch });
  };

  const patchStats = (patch: Partial<EnemyConfig['stats']>) => {
    onUpdateEnemy({
      ...enemy,
      stats: { ...enemy.stats, ...patch },
    });
  };

  const patchAI = (patch: Partial<EnemyConfig['ai']>) => {
    onUpdateEnemy({
      ...enemy,
      ai: { ...enemy.ai, ...patch },
    });
  };

  const patchAttack = (id: string, patch: Partial<EnemyAttack>) => {
    onUpdateEnemy({
      ...enemy,
      attacks: enemy.attacks.map((a) => (a.id === id ? { ...a, ...patch } : a)),
    });
  };

  const addAttack = () => {
    if (enemy.attacks.length >= 4) return;
    const newAtk: EnemyAttack = {
      id: `atk-${Date.now()}`,
      name: `Ataque ${enemy.attacks.length + 1}`,
      pattern: 'melee_arc',
      damageHearts: 1.5,
      range: 3.0,
      arcDegrees: 120,
      windupSec: 0.65,
      cooldownSec: 2.5,
      element: enemy.appearance.element,
      statusEffect: 'none',
    };
    onUpdateEnemy({ ...enemy, attacks: [...enemy.attacks, newAtk] });
    setSelectedAttackId(newAtk.id);
  };

  const removeAttack = (id: string) => {
    if (enemy.attacks.length <= 1) return;
    const remaining = enemy.attacks.filter((a) => a.id !== id);
    onUpdateEnemy({ ...enemy, attacks: remaining });
    setSelectedAttackId(remaining[0]?.id || '');
  };

  const tabs: { id: DockTab; label: string }[] = [
    { id: 'model', label: 'Modelo 3D' },
    { id: 'hero', label: 'Héroe y Equipo' },
    { id: 'stats', label: 'Estadísticas' },
    { id: 'attacks', label: `Ataques (${enemy.attacks.length})` },
    { id: 'ai', label: 'IA y Combate' },
    { id: 'bestiary', label: `Bestiario (${bestiary.length})` },
  ];

  const handleSelectTab = (nextTab: DockTab) => {
    setTab(nextTab);
    if (nextTab === 'hero' && mode === 'studio') {
      onModeChange('hero');
    } else if (nextTab !== 'hero' && mode === 'hero') {
      onModeChange('studio');
    }
  };

  return (
    <div
      className="fixed bottom-4 left-1/2 z-20 w-[min(980px,95vw)] transition-transform duration-200 ease-out"
      style={{
        transform: collapsed
          ? 'translate(-50%, calc(100% - 34px))'
          : 'translate(-50%, 0)',
      }}
    >
      {/* Sleek Collapse / Expand Handle */}
      <div className="flex justify-center">
        <button
          type="button"
          onClick={onToggleCollapsed}
          className="inline-flex items-center gap-1.5 px-4 py-1.5 text-xs font-medium text-slate-300 hover:text-white bg-[#0c1017]/95 hover:bg-[#141a24] border border-b-0 border-white/10 rounded-t-xl transition-colors cursor-pointer whitespace-nowrap"
        >
          {collapsed ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
          <span>{collapsed ? 'Mostrar panel (H)' : 'Ocultar panel (H)'}</span>
        </button>
      </div>

      {/* Main Modern Studio Dock (Solid carbon surface — zero backdrop-filter over WebGL) */}
      <div className="bg-[#0c1017]/96 border border-white/10 rounded-2xl shadow-[0_24px_60px_rgba(0,0,0,0.65)] overflow-hidden">
        {/* Dock Segmented Header + Quick Actions */}
        <div className="flex items-center justify-between gap-3 px-4 py-2.5 border-b border-white/8 bg-[#090c11]">
          <div className="flex items-center gap-1 p-1 bg-white/5 rounded-xl overflow-x-auto forge-scroll">
            {tabs.map((item) => (
              <button
                key={item.id}
                type="button"
                onClick={() => handleSelectTab(item.id)}
                className={`px-3 py-1.5 text-xs font-medium rounded-lg transition-colors whitespace-nowrap shrink-0 cursor-pointer ${
                  tab === item.id
                    ? 'bg-white text-[#090c11] font-semibold'
                    : 'text-slate-400 hover:text-white'
                }`}
              >
                {item.label}
              </button>
            ))}
          </div>

          <div className="flex items-center gap-2 shrink-0">
            {savedNotice && (
              <span className="hidden md:inline text-xs text-[#2dd4bf] whitespace-nowrap">
                {savedNotice}
              </span>
            )}
            {tab === 'hero' ? (
              <>
                <button
                  type="button"
                  onClick={onTriggerHeroAttack}
                  className="inline-flex items-center gap-1.5 px-3.5 py-2 text-xs font-semibold text-[#061312] bg-[#2dd4bf] hover:bg-[#5eead4] rounded-lg transition-colors whitespace-nowrap shrink-0 cursor-pointer"
                >
                  <Swords className="w-3.5 h-3.5" />
                  <span>Probar arma</span>
                </button>
                <button
                  type="button"
                  onClick={onTriggerHeroParry}
                  className="inline-flex items-center gap-1.5 px-3 py-2 text-xs font-medium text-slate-200 bg-white/8 hover:bg-white/14 rounded-lg transition-colors whitespace-nowrap shrink-0 cursor-pointer"
                >
                  <Shield className="w-3.5 h-3.5" />
                  <span className="hidden sm:inline">Parada</span>
                </button>
              </>
            ) : (
              <>
                <button
                  type="button"
                  onClick={() => onTriggerTestAttack(activeAttack?.id)}
                  className="inline-flex items-center gap-1.5 px-3.5 py-2 text-xs font-semibold text-[#061312] bg-[#2dd4bf] hover:bg-[#5eead4] rounded-lg transition-colors whitespace-nowrap shrink-0 cursor-pointer"
                >
                  <Play className="w-3.5 h-3.5 fill-current" />
                  <span>Probar ataque</span>
                </button>
                {skillAttack && (
                  <button
                    type="button"
                    onClick={() => onTriggerTestAttack(skillAttack.id)}
                    title={skillAttack.name}
                    className="inline-flex items-center gap-1.5 px-3.5 py-2 text-xs font-semibold text-[#1b1203] bg-[#fbbf24] hover:bg-[#fcd34d] rounded-lg transition-colors whitespace-nowrap shrink-0 cursor-pointer"
                  >
                    <Sparkles className="w-3.5 h-3.5" />
                    <span>Habilidad especial</span>
                  </button>
                )}
                <button
                  type="button"
                  onClick={onSaveToBestiary}
                  className="inline-flex items-center gap-1.5 px-3 py-2 text-xs font-medium text-slate-200 bg-white/8 hover:bg-white/14 rounded-lg transition-colors whitespace-nowrap shrink-0 cursor-pointer"
                >
                  <Save className="w-3.5 h-3.5" />
                  <span className="hidden sm:inline">Guardar</span>
                </button>
              </>
            )}
          </div>
        </div>

        {/* Dock Body */}
        <div className="p-4 max-h-[255px] overflow-y-auto forge-scroll">
          {tab === 'model' && (
            <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
              {/* Column 1: Name, Rank, Archetype */}
              <div className="space-y-3">
                <div className="grid grid-cols-3 gap-2">
                  <label className="col-span-2 block">
                    <span className="block text-xs text-slate-400 mb-1">Nombre</span>
                    <input
                      type="text"
                      value={enemy.name}
                      onChange={(e) => onUpdateEnemy({ ...enemy, name: e.target.value })}
                      className="w-full px-3 py-1.5 text-xs bg-[#141a24] border border-white/10 rounded-lg text-white focus:outline-none focus:border-[#2dd4bf]"
                    />
                  </label>
                  <label className="block">
                    <span className="block text-xs text-slate-400 mb-1">Rango</span>
                    <select
                      value={enemy.rank}
                      onChange={(e) =>
                        onUpdateEnemy({
                          ...enemy,
                          rank: e.target.value as EnemyConfig['rank'],
                        })
                      }
                      className="w-full px-2 py-1.5 text-xs bg-[#141a24] border border-white/10 rounded-lg text-white focus:outline-none focus:border-[#2dd4bf]"
                    >
                      <option value="Común">Común</option>
                      <option value="Élite">Élite</option>
                      <option value="Minijefe">Minijefe</option>
                      <option value="Jefe">Jefe</option>
                    </select>
                  </label>
                </div>

                <div className="space-y-1.5">
                  <div className="flex items-center justify-between gap-1.5">
                    <span className="text-xs text-slate-400 shrink-0">Arquetipo 3D</span>
                    <div className="inline-flex items-center gap-0.5 p-0.5 bg-white/6 rounded-lg">
                      {(
                        [
                          ['infantil', `Infantil (${INFANTIL_ARCHETYPES.length})`],
                          ['juvenil', `Juvenil (${JUVENIL_ARCHETYPES.length})`],
                          ['oscuro', `Oscuro (${OSCURO_ARCHETYPES.length})`],
                        ] as const
                      ).map(([catId, catLabel]) => (
                        <button
                          key={catId}
                          type="button"
                          onClick={() => {
                            setStyleGroup(catId);
                            setArchSearch('');
                          }}
                          className={`px-1.5 py-0.5 text-[10px] rounded-md transition-colors whitespace-nowrap cursor-pointer ${
                            styleGroup === catId && !normalizedArchQuery
                              ? catId === 'oscuro'
                                ? 'bg-white text-[#090c11] font-semibold'
                                : 'bg-[#2dd4bf] text-[#061312] font-semibold'
                              : 'text-slate-400 hover:text-white'
                          }`}
                        >
                          {catLabel}
                        </button>
                      ))}
                    </div>
                  </div>
                  <div className="relative">
                    <Search className="w-3 h-3 text-slate-500 absolute left-2.5 top-1/2 -translate-y-1/2 pointer-events-none" />
                    <input
                      type="text"
                      value={archSearch}
                      onChange={(e) => setArchSearch(e.target.value)}
                      placeholder={`Buscar entre ${allArchetypes.length} criaturas...`}
                      className="w-full pl-7 pr-2.5 py-1 text-[11px] bg-[#141a24] border border-white/8 rounded-lg text-white placeholder:text-slate-500 focus:outline-none focus:border-[#2dd4bf]"
                    />
                  </div>
                  <div className="grid grid-cols-2 gap-1 max-h-[108px] overflow-y-auto forge-scroll pr-0.5">
                    {visibleArchetypes.map((arch) => (
                      <button
                        key={arch}
                        type="button"
                        onClick={() => handleSelectArchetype(arch)}
                        className={`px-2 py-1 text-[11px] text-left rounded-lg border transition-colors truncate cursor-pointer ${
                          enemy.appearance.archetype === arch
                            ? 'bg-[#14b8a6]/16 border-[#2dd4bf] text-white font-medium'
                            : 'bg-[#121721] border-white/8 text-slate-400 hover:text-white hover:border-white/20'
                        }`}
                      >
                        {ARCHETYPE_LABELS[arch]}
                      </button>
                    ))}
                    {visibleArchetypes.length === 0 && (
                      <div className="col-span-2 py-3 text-center text-[11px] text-slate-500">
                        Sin resultados para “{archSearch}”
                      </div>
                    )}
                  </div>
                </div>
              </div>

              {/* Column 2: Equipment, Scale & Modern Toggles */}
              <div className="space-y-3">
                <div className="grid grid-cols-2 gap-2">
                  <label className="block">
                    <span className="block text-xs text-slate-400 mb-1">Arma</span>
                    <select
                      value={enemy.appearance.weapon}
                      onChange={(e) => patchAppearance({ weapon: e.target.value as WeaponType })}
                      className="w-full px-2.5 py-1.5 text-xs bg-[#141a24] border border-white/10 rounded-lg text-white focus:outline-none focus:border-[#2dd4bf]"
                    >
                      {WEAPONS.map((w) => (
                        <option key={w} value={w}>
                          {WEAPON_LABELS[w]}
                        </option>
                      ))}
                    </select>
                  </label>

                  <label className="block">
                    <span className="block text-xs text-slate-400 mb-1">Elemento</span>
                    <select
                      value={enemy.appearance.element}
                      onChange={(e) => patchAppearance({ element: e.target.value as ElementType })}
                      className="w-full px-2.5 py-1.5 text-xs bg-[#141a24] border border-white/10 rounded-lg text-white focus:outline-none focus:border-[#2dd4bf]"
                    >
                      {ELEMENTS.map((el) => (
                        <option key={el} value={el}>
                          {ELEMENT_META[el].label}
                        </option>
                      ))}
                    </select>
                  </label>
                </div>

                <RangeField
                  label="Escala del modelo"
                  value={enemy.appearance.scale}
                  display={`${enemy.appearance.scale.toFixed(2)}×`}
                  min={0.65}
                  max={1.7}
                  step={0.05}
                  onChange={(v) => patchAppearance({ scale: v })}
                />

                <RangeField
                  label="Corrupción / Malicia"
                  value={enemy.appearance.corruption}
                  display={`${enemy.appearance.corruption}%`}
                  min={0}
                  max={100}
                  step={5}
                  onChange={(v) => patchAppearance({ corruption: v })}
                />

                <div className="grid grid-cols-2 gap-x-3 gap-y-2 pt-0.5">
                  <ToggleSwitch
                    label="Escudo"
                    checked={enemy.appearance.hasShield}
                    onChange={(v) => patchAppearance({ hasShield: v })}
                  />
                  <ToggleSwitch
                    label="Cuernos / Cresta"
                    checked={enemy.appearance.hasCrest}
                    onChange={(v) => patchAppearance({ hasCrest: v })}
                  />
                  <ToggleSwitch
                    label="Alas demoníacas"
                    checked={enemy.appearance.hasWings}
                    onChange={(v) => patchAppearance({ hasWings: v })}
                  />
                  <ToggleSwitch
                    label="Cola espinosa"
                    checked={enemy.appearance.hasTail}
                    onChange={(v) => patchAppearance({ hasTail: v })}
                  />
                </div>
              </div>

              {/* Column 3: Modern Swatches, Colors, Lighting & Camera */}
              <div className="space-y-3">
                <div>
                  <div className="flex items-center justify-between mb-1.5">
                    <span className="text-xs text-slate-400">Paleta de acabado</span>
                    <div className="flex items-center gap-1.5">
                      {activeSwatches.map((sw) => (
                        <button
                          key={sw.name}
                          type="button"
                          title={sw.name}
                          onClick={() =>
                            patchAppearance({
                              primaryColor: sw.primary,
                              secondaryColor: sw.secondary,
                              accentColor: sw.accent,
                            })
                          }
                          className="w-4 h-4 rounded-full border border-white/25 hover:scale-115 transition-transform cursor-pointer"
                          style={{
                            background: `linear-gradient(135deg, ${sw.primary} 55%, ${sw.accent} 55%)`,
                          }}
                        />
                      ))}
                    </div>
                  </div>
                  <div className="grid grid-cols-3 gap-2">
                    <label className="flex items-center gap-2 px-2 py-1.5 bg-[#121721] border border-white/10 rounded-lg cursor-pointer hover:border-white/20">
                      <input
                        type="color"
                        value={enemy.appearance.primaryColor}
                        onChange={(e) => patchAppearance({ primaryColor: e.target.value })}
                        className="w-4 h-4 rounded bg-transparent border-0 cursor-pointer"
                      />
                      <span className="text-[11px] text-slate-300">Base</span>
                    </label>
                    <label className="flex items-center gap-2 px-2 py-1.5 bg-[#121721] border border-white/10 rounded-lg cursor-pointer hover:border-white/20">
                      <input
                        type="color"
                        value={enemy.appearance.secondaryColor}
                        onChange={(e) => patchAppearance({ secondaryColor: e.target.value })}
                        className="w-4 h-4 rounded bg-transparent border-0 cursor-pointer"
                      />
                      <span className="text-[11px] text-slate-300">Capa</span>
                    </label>
                    <label className="flex items-center gap-2 px-2 py-1.5 bg-[#121721] border border-white/10 rounded-lg cursor-pointer hover:border-white/20">
                      <input
                        type="color"
                        value={enemy.appearance.accentColor}
                        onChange={(e) => patchAppearance({ accentColor: e.target.value })}
                        className="w-4 h-4 rounded bg-transparent border-0 cursor-pointer"
                      />
                      <span className="text-[11px] text-slate-300">Metal</span>
                    </label>
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-2">
                  <div>
                    <span className="flex items-center gap-1 text-[11px] text-slate-400 mb-1">
                      <Sun className="w-3 h-3" /> Iluminación
                    </span>
                    <div className="grid grid-cols-3 gap-1 p-0.5 bg-white/5 rounded-lg">
                      {(
                        [
                          ['sanctuary', 'Noche'],
                          ['studio', 'Estudio'],
                          ['sunset', 'Ocaso'],
                        ] as [SceneAtmosphere, string][]
                      ).map(([id, label]) => (
                        <button
                          key={id}
                          type="button"
                          onClick={() => onAtmosphereChange(id)}
                          className={`py-1 text-[11px] rounded-md transition-colors cursor-pointer ${
                            atmosphere === id
                              ? 'bg-white text-[#090c11] font-semibold'
                              : 'text-slate-400 hover:text-white'
                          }`}
                        >
                          {label}
                        </button>
                      ))}
                    </div>
                  </div>

                  <div>
                    <span className="block text-[11px] text-slate-400 mb-1">Cámara</span>
                    <div className="grid grid-cols-3 gap-1 p-0.5 bg-white/5 rounded-lg">
                      {(
                        [
                          ['hero', '3/4'],
                          ['closeup', 'Zoom'],
                          ['tactical', 'Cenital'],
                        ] as [CameraPreset, string][]
                      ).map(([id, label]) => (
                        <button
                          key={id}
                          type="button"
                          onClick={() => onCameraPreset(id)}
                          className="py-1 text-[11px] text-slate-300 hover:text-white hover:bg-white/10 rounded-md transition-colors cursor-pointer"
                        >
                          {label}
                        </button>
                      ))}
                    </div>
                  </div>
                </div>
              </div>
            </div>
          )}

          {tab === 'hero' && (
            <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
              {/* Column 1: Hero Presets & Armor Set */}
              <div className="space-y-3">
                <label className="block">
                  <span className="block text-xs text-slate-400 mb-1">Nombre del héroe</span>
                  <input
                    type="text"
                    value={hero.name}
                    onChange={(e) => patchHero({ name: e.target.value })}
                    className="w-full px-3 py-1.5 text-xs bg-[#141a24] border border-white/10 rounded-lg text-white focus:outline-none focus:border-[#2dd4bf]"
                  />
                </label>

                <div>
                  <span className="block text-xs text-slate-400 mb-1.5">Arquetipos rápidos</span>
                  <div className="grid grid-cols-2 gap-1 max-h-[112px] overflow-y-auto forge-scroll pr-0.5">
                    {HERO_PRESETS.map((preset) => (
                      <button
                        key={preset.id}
                        type="button"
                        onClick={() => onUpdateHero(structuredClone(preset))}
                        className={`px-2 py-1 text-[11px] text-left rounded-lg border transition-colors truncate cursor-pointer ${
                          hero.armorSet === preset.armorSet && hero.weapon === preset.weapon
                            ? 'bg-[#14b8a6]/16 border-[#2dd4bf] text-white font-medium'
                            : 'bg-[#121721] border-white/8 text-slate-400 hover:text-white hover:border-white/20'
                        }`}
                      >
                        {preset.name}
                      </button>
                    ))}
                  </div>
                </div>
              </div>

              {/* Column 2: Full Arsenal — Armor, Headgear, Weapons, Shields, Capes */}
              <div className="space-y-2.5">
                <label className="block">
                  <span className="block text-xs text-slate-400 mb-1">Armadura (9 sets)</span>
                  <select
                    value={hero.armorSet}
                    onChange={(e) => patchHero({ armorSet: e.target.value as HeroArmorSet })}
                    className="w-full px-2.5 py-1.5 text-xs bg-[#141a24] border border-white/10 rounded-lg text-white focus:outline-none focus:border-[#2dd4bf]"
                  >
                    {(Object.keys(HERO_ARMOR_META) as HeroArmorSet[]).map((id) => (
                      <option key={id} value={id}>
                        {HERO_ARMOR_META[id].label} (+{HERO_ARMOR_META[id].defense} DEF)
                      </option>
                    ))}
                  </select>
                </label>

                <div className="grid grid-cols-2 gap-2">
                  <label className="block">
                    <span className="block text-xs text-slate-400 mb-1">Arma (12 tipos)</span>
                    <select
                      value={hero.weapon}
                      onChange={(e) => patchHero({ weapon: e.target.value as HeroWeaponType })}
                      className="w-full px-2 py-1.5 text-xs bg-[#141a24] border border-white/10 rounded-lg text-white focus:outline-none focus:border-[#2dd4bf]"
                    >
                      {(Object.keys(HERO_WEAPON_META) as HeroWeaponType[]).map((w) => (
                        <option key={w} value={w}>
                          {HERO_WEAPON_META[w].label} ({HERO_WEAPON_META[w].damage})
                        </option>
                      ))}
                    </select>
                  </label>

                  <label className="block">
                    <span className="block text-xs text-slate-400 mb-1">Escudo (7 tipos)</span>
                    <select
                      value={hero.shield}
                      onChange={(e) => patchHero({ shield: e.target.value as HeroShieldType })}
                      className="w-full px-2 py-1.5 text-xs bg-[#141a24] border border-white/10 rounded-lg text-white focus:outline-none focus:border-[#2dd4bf]"
                    >
                      {(Object.keys(HERO_SHIELD_LABELS) as HeroShieldType[]).map((s) => (
                        <option key={s} value={s}>
                          {HERO_SHIELD_LABELS[s]}
                        </option>
                      ))}
                    </select>
                  </label>
                </div>

                <div className="grid grid-cols-2 gap-2">
                  <label className="block">
                    <span className="block text-xs text-slate-400 mb-1">Yelmo / Gorro</span>
                    <select
                      value={hero.headgear}
                      onChange={(e) => patchHero({ headgear: e.target.value as HeroHeadgearType })}
                      className="w-full px-2 py-1.5 text-xs bg-[#141a24] border border-white/10 rounded-lg text-white focus:outline-none focus:border-[#2dd4bf]"
                    >
                      {(Object.keys(HERO_HEADGEAR_LABELS) as HeroHeadgearType[]).map((h) => (
                        <option key={h} value={h}>
                          {HERO_HEADGEAR_LABELS[h]}
                        </option>
                      ))}
                    </select>
                  </label>

                  <label className="block">
                    <span className="block text-xs text-slate-400 mb-1">Capa / Espalda</span>
                    <select
                      value={hero.cape}
                      onChange={(e) => patchHero({ cape: e.target.value as HeroCapeStyle })}
                      className="w-full px-2 py-1.5 text-xs bg-[#141a24] border border-white/10 rounded-lg text-white focus:outline-none focus:border-[#2dd4bf]"
                    >
                      {(Object.keys(HERO_CAPE_LABELS) as HeroCapeStyle[]).map((c) => (
                        <option key={c} value={c}>
                          {HERO_CAPE_LABELS[c]}
                        </option>
                      ))}
                    </select>
                  </label>
                </div>
              </div>

              {/* Column 3: Hero Colors, Scale & Arena Quick Jump */}
              <div className="space-y-3">
                <div>
                  <span className="block text-xs text-slate-400 mb-1.5">Colores del equipo</span>
                  <div className="grid grid-cols-2 gap-2">
                    <label className="flex items-center gap-2 px-2 py-1.5 bg-[#121721] border border-white/10 rounded-lg cursor-pointer hover:border-white/20">
                      <input
                        type="color"
                        value={hero.tunicColor}
                        onChange={(e) => patchHero({ tunicColor: e.target.value })}
                        className="w-4 h-4 rounded bg-transparent border-0 cursor-pointer"
                      />
                      <span className="text-[11px] text-slate-300">Túnica</span>
                    </label>
                    <label className="flex items-center gap-2 px-2 py-1.5 bg-[#121721] border border-white/10 rounded-lg cursor-pointer hover:border-white/20">
                      <input
                        type="color"
                        value={hero.trimColor}
                        onChange={(e) => patchHero({ trimColor: e.target.value })}
                        className="w-4 h-4 rounded bg-transparent border-0 cursor-pointer"
                      />
                      <span className="text-[11px] text-slate-300">Metal</span>
                    </label>
                    <label className="flex items-center gap-2 px-2 py-1.5 bg-[#121721] border border-white/10 rounded-lg cursor-pointer hover:border-white/20">
                      <input
                        type="color"
                        value={hero.hairColor}
                        onChange={(e) => patchHero({ hairColor: e.target.value })}
                        className="w-4 h-4 rounded bg-transparent border-0 cursor-pointer"
                      />
                      <span className="text-[11px] text-slate-300">Cabello</span>
                    </label>
                    <label className="flex items-center gap-2 px-2 py-1.5 bg-[#121721] border border-white/10 rounded-lg cursor-pointer hover:border-white/20">
                      <input
                        type="color"
                        value={hero.capeColor}
                        onChange={(e) => patchHero({ capeColor: e.target.value })}
                        className="w-4 h-4 rounded bg-transparent border-0 cursor-pointer"
                      />
                      <span className="text-[11px] text-slate-300">Capa</span>
                    </label>
                  </div>
                </div>

                <RangeField
                  label="Estatura del héroe"
                  value={hero.scale}
                  display={`${hero.scale.toFixed(2)}×`}
                  min={0.8}
                  max={1.25}
                  step={0.05}
                  onChange={(v) => patchHero({ scale: v })}
                />

                <div className="pt-1 border-t border-white/8 flex items-center justify-between text-[11px] text-slate-400">
                  <span>
                    ATK <strong className="font-mono-num text-[#2dd4bf]">{heroCombat.attackDamage}</strong>
                  </span>
                  <span>
                    DEF <strong className="font-mono-num text-white">{heroCombat.totalDefense}</strong>
                  </span>
                  <button
                    type="button"
                    onClick={() => onModeChange(mode === 'arena' ? 'hero' : 'arena')}
                    className="px-2.5 py-1 text-[11px] font-semibold bg-white text-[#090c11] hover:bg-slate-200 rounded-md transition-colors whitespace-nowrap cursor-pointer"
                  >
                    {mode === 'arena' ? 'Inspeccionar' : 'Luchar en Arena'}
                  </button>
                </div>
              </div>
            </div>
          )}

          {tab === 'stats' && (
            <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
              <div className="space-y-3">
                <RangeField
                  label="Salud máxima (PV)"
                  value={enemy.stats.maxHp}
                  display={`${enemy.stats.maxHp}`}
                  min={20}
                  max={600}
                  step={10}
                  onChange={(v) => patchStats({ maxHp: v })}
                />
                <RangeField
                  label="Velocidad de movimiento"
                  value={enemy.stats.moveSpeed}
                  display={`${enemy.stats.moveSpeed.toFixed(1)} m/s`}
                  min={1.2}
                  max={7.5}
                  step={0.1}
                  onChange={(v) => patchStats({ moveSpeed: v })}
                />
                <RangeField
                  label="Defensa / Armadura"
                  value={enemy.stats.defense}
                  display={`${enemy.stats.defense}`}
                  min={0}
                  max={40}
                  step={1}
                  onChange={(v) => patchStats({ defense: v })}
                />
              </div>

              <div className="space-y-3">
                <RangeField
                  label="Aplomo (resist. aturdimiento)"
                  value={enemy.stats.poise}
                  display={`${enemy.stats.poise}%`}
                  min={0}
                  max={100}
                  step={5}
                  onChange={(v) => patchStats({ poise: v })}
                />
                <RangeField
                  label="Cadencia de ataque"
                  value={enemy.stats.attackCadence}
                  display={`${enemy.stats.attackCadence.toFixed(2)}×`}
                  min={0.6}
                  max={1.8}
                  step={0.05}
                  onChange={(v) => patchStats({ attackCadence: v })}
                />
                <label className="block">
                  <span className="block text-xs text-slate-400 mb-1">Botín al derrotarlo</span>
                  <select
                    value={enemy.stats.lootDrop}
                    onChange={(e) => patchStats({ lootDrop: e.target.value as LootDrop })}
                    className="w-full px-3 py-1.5 text-xs bg-[#141a24] border border-white/10 rounded-lg text-white focus:outline-none focus:border-[#2dd4bf]"
                  >
                    {(Object.keys(LOOT_LABELS) as LootDrop[]).map((drop) => (
                      <option key={drop} value={drop}>
                        {LOOT_LABELS[drop]}
                      </option>
                    ))}
                  </select>
                </label>
              </div>

              <div className="space-y-2">
                <span className="block text-xs text-slate-400">Debilidades elementales</span>
                <div className="space-y-1.5">
                  {ELEMENTS.map((el) => (
                    <div key={el} className="flex items-center justify-between gap-2 text-xs">
                      <span className="text-slate-300">{ELEMENT_META[el].label}</span>
                      <div className="flex items-center gap-0.5 p-0.5 bg-white/5 rounded-md">
                        {AFFINITIES.map((af) => (
                          <button
                            key={af}
                            type="button"
                            onClick={() =>
                              patchStats({
                                affinities: {
                                  ...enemy.stats.affinities,
                                  [el]: af,
                                },
                              })
                            }
                            className={`px-2 py-0.5 text-[11px] font-mono-num rounded transition-colors cursor-pointer ${
                              enemy.stats.affinities[el] === af
                                ? af === 'weak'
                                  ? 'bg-rose-500/80 text-white'
                                  : af === 'immune'
                                    ? 'bg-[#14b8a6] text-[#061312] font-semibold'
                                    : 'bg-white text-[#090c11] font-semibold'
                                : 'text-slate-400 hover:text-white'
                            }`}
                          >
                            {AFFINITY_LABELS[af].mult}
                          </button>
                        ))}
                      </div>
                    </div>
                  ))}
                </div>

                <div className="pt-2 mt-2 border-t border-white/8 flex items-center justify-between text-[11px] text-slate-400">
                  <span>
                    DPS <strong className="font-mono-num text-[#2dd4bf]">{metrics.dpsHearts}♥/s</strong>
                  </span>
                  <span>
                    PV efic. <strong className="font-mono-num text-white">{metrics.effectiveHp}</strong>
                  </span>
                  <span>
                    Nivel <strong className="text-white">{metrics.tier}</strong>
                  </span>
                </div>
              </div>
            </div>
          )}

          {tab === 'attacks' && (
            <div className="space-y-3">
              <div className="flex items-center justify-between gap-2 flex-wrap">
                <div className="flex items-center gap-1.5 flex-wrap">
                  {enemy.attacks.map((atk) => (
                    <button
                      key={atk.id}
                      type="button"
                      onClick={() => setSelectedAttackId(atk.id)}
                      className={`px-3 py-1.5 text-xs font-medium rounded-lg border transition-colors whitespace-nowrap cursor-pointer ${
                        activeAttack?.id === atk.id
                          ? 'bg-[#14b8a6]/16 border-[#2dd4bf] text-white'
                          : 'bg-[#121721] border-white/8 text-slate-400 hover:text-white'
                      }`}
                    >
                      {atk.name} · <span className="font-mono-num text-[#2dd4bf]">{atk.damageHearts}♥</span>
                    </button>
                  ))}
                  {enemy.attacks.length < 4 && (
                    <button
                      type="button"
                      onClick={addAttack}
                      className="inline-flex items-center gap-1 px-2.5 py-1.5 text-xs text-[#2dd4bf] hover:bg-white/5 border border-dashed border-[#2dd4bf]/40 rounded-lg transition-colors cursor-pointer whitespace-nowrap"
                    >
                      <Plus className="w-3.5 h-3.5" />
                      Añadir
                    </button>
                  )}
                </div>

                {activeAttack && enemy.attacks.length > 1 && (
                  <button
                    type="button"
                    onClick={() => removeAttack(activeAttack.id)}
                    className="inline-flex items-center gap-1 px-2.5 py-1 text-xs text-rose-400 hover:bg-rose-500/10 rounded-lg transition-colors cursor-pointer"
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                    Eliminar
                  </button>
                )}
              </div>

              {activeAttack && (
                <div className="grid grid-cols-1 md:grid-cols-3 gap-5 pt-1">
                  <div className="space-y-2.5">
                    <label className="block">
                      <span className="block text-xs text-slate-400 mb-1">Nombre del ataque</span>
                      <input
                        type="text"
                        value={activeAttack.name}
                        onChange={(e) => patchAttack(activeAttack.id, { name: e.target.value })}
                        className="w-full px-3 py-1.5 text-xs bg-[#141a24] border border-white/10 rounded-lg text-white focus:outline-none focus:border-[#2dd4bf]"
                      />
                    </label>
                    <label className="block">
                      <span className="block text-xs text-slate-400 mb-1">Patrón de impacto</span>
                      <select
                        value={activeAttack.pattern}
                        onChange={(e) =>
                          patchAttack(activeAttack.id, {
                            pattern: e.target.value as AttackPattern,
                          })
                        }
                        className="w-full px-3 py-1.5 text-xs bg-[#141a24] border border-white/10 rounded-lg text-white"
                      >
                        {(Object.keys(ATTACK_PATTERN_LABELS) as AttackPattern[]).map((p) => (
                          <option key={p} value={p}>
                            {ATTACK_PATTERN_LABELS[p]}
                          </option>
                        ))}
                      </select>
                    </label>
                  </div>

                  <div className="space-y-2.5">
                    <RangeField
                      label="Daño (corazones)"
                      value={activeAttack.damageHearts}
                      display={`${activeAttack.damageHearts.toFixed(1)}♥`}
                      min={0.5}
                      max={6.0}
                      step={0.5}
                      onChange={(v) => patchAttack(activeAttack.id, { damageHearts: v })}
                    />
                    <RangeField
                      label="Alcance / Radio"
                      value={activeAttack.range}
                      display={`${activeAttack.range.toFixed(1)} m`}
                      min={1.6}
                      max={11.0}
                      step={0.2}
                      onChange={(v) => patchAttack(activeAttack.id, { range: v })}
                    />
                    {activeAttack.pattern === 'melee_arc' && (
                      <RangeField
                        label="Ángulo del tajo"
                        value={activeAttack.arcDegrees}
                        display={`${activeAttack.arcDegrees}°`}
                        min={35}
                        max={300}
                        step={5}
                        onChange={(v) => patchAttack(activeAttack.id, { arcDegrees: v })}
                      />
                    )}
                  </div>

                  <div className="space-y-2.5">
                    <div className="grid grid-cols-2 gap-3">
                      <RangeField
                        label="Telegrafía"
                        value={activeAttack.windupSec}
                        display={`${activeAttack.windupSec.toFixed(2)}s`}
                        min={0.25}
                        max={2.0}
                        step={0.05}
                        onChange={(v) => patchAttack(activeAttack.id, { windupSec: v })}
                      />
                      <RangeField
                        label="Recarga"
                        value={activeAttack.cooldownSec}
                        display={`${activeAttack.cooldownSec.toFixed(1)}s`}
                        min={0.8}
                        max={7.5}
                        step={0.1}
                        onChange={(v) => patchAttack(activeAttack.id, { cooldownSec: v })}
                      />
                    </div>

                    <div className="grid grid-cols-2 gap-2">
                      <label className="block">
                        <span className="block text-xs text-slate-400 mb-1">Elemento</span>
                        <select
                          value={activeAttack.element}
                          onChange={(e) =>
                            patchAttack(activeAttack.id, {
                              element: e.target.value as ElementType,
                            })
                          }
                          className="w-full px-2.5 py-1.5 text-xs bg-[#141a24] border border-white/10 rounded-lg text-white"
                        >
                          {ELEMENTS.map((el) => (
                            <option key={el} value={el}>
                              {ELEMENT_META[el].label}
                            </option>
                          ))}
                        </select>
                      </label>

                      <label className="block">
                        <span className="block text-xs text-slate-400 mb-1">Efecto</span>
                        <select
                          value={activeAttack.statusEffect}
                          onChange={(e) =>
                            patchAttack(activeAttack.id, {
                              statusEffect: e.target.value as StatusEffect,
                            })
                          }
                          className="w-full px-2.5 py-1.5 text-xs bg-[#141a24] border border-white/10 rounded-lg text-white"
                        >
                          {(Object.keys(STATUS_EFFECT_LABELS) as StatusEffect[]).map((st) => (
                            <option key={st} value={st}>
                              {STATUS_EFFECT_LABELS[st]}
                            </option>
                          ))}
                        </select>
                      </label>
                    </div>
                  </div>
                </div>
              )}
            </div>
          )}

          {tab === 'ai' && (
            <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
              <div className="space-y-2.5">
                <label className="block">
                  <span className="block text-xs text-slate-400 mb-1">Patrón de patrulla</span>
                  <select
                    value={enemy.ai.patrolPattern}
                    onChange={(e) => patchAI({ patrolPattern: e.target.value as PatrolPattern })}
                    className="w-full px-3 py-1.5 text-xs bg-[#141a24] border border-white/10 rounded-lg text-white"
                  >
                    {(Object.keys(PATROL_LABELS) as PatrolPattern[]).map((p) => (
                      <option key={p} value={p}>
                        {PATROL_LABELS[p]}
                      </option>
                    ))}
                  </select>
                </label>

                <label className="block">
                  <span className="block text-xs text-slate-400 mb-1">Estilo de combate</span>
                  <select
                    value={enemy.ai.combatStyle}
                    onChange={(e) => patchAI({ combatStyle: e.target.value as CombatStyle })}
                    className="w-full px-3 py-1.5 text-xs bg-[#141a24] border border-white/10 rounded-lg text-white"
                  >
                    {(Object.keys(COMBAT_STYLE_LABELS) as CombatStyle[]).map((c) => (
                      <option key={c} value={c}>
                        {COMBAT_STYLE_LABELS[c]}
                      </option>
                    ))}
                  </select>
                </label>

                <label className="block">
                  <span className="block text-xs text-slate-400 mb-1">Reacción a parada (Parry)</span>
                  <select
                    value={enemy.ai.parryReaction}
                    onChange={(e) => patchAI({ parryReaction: e.target.value as ParryReaction })}
                    className="w-full px-3 py-1.5 text-xs bg-[#141a24] border border-white/10 rounded-lg text-white"
                  >
                    {(Object.keys(PARRY_REACTION_LABELS) as ParryReaction[]).map((r) => (
                      <option key={r} value={r}>
                        {PARRY_REACTION_LABELS[r]}
                      </option>
                    ))}
                  </select>
                </label>
              </div>

              <div className="space-y-3">
                <RangeField
                  label="Radio de detección"
                  value={enemy.ai.detectionRadius}
                  display={`${enemy.ai.detectionRadius.toFixed(1)} m`}
                  min={3.0}
                  max={14.0}
                  step={0.5}
                  onChange={(v) => patchAI({ detectionRadius: v })}
                />
                <RangeField
                  label="Cono de visión"
                  value={enemy.ai.visionAngle}
                  display={`${enemy.ai.visionAngle}°`}
                  min={45}
                  max={360}
                  step={15}
                  onChange={(v) => patchAI({ visionAngle: v })}
                />
                <RangeField
                  label="Distancia preferida"
                  value={enemy.ai.preferredRange}
                  display={`${enemy.ai.preferredRange.toFixed(1)} m`}
                  min={1.6}
                  max={9.0}
                  step={0.2}
                  onChange={(v) => patchAI({ preferredRange: v })}
                />
              </div>

              <div className="space-y-3">
                <RangeField
                  label="Umbral de Furia (Fase 2)"
                  value={enemy.ai.enrageThresholdPct}
                  display={
                    enemy.ai.enrageThresholdPct === 0
                      ? 'Inactivo'
                      : `< ${enemy.ai.enrageThresholdPct}% PV`
                  }
                  min={0}
                  max={60}
                  step={5}
                  onChange={(v) => patchAI({ enrageThresholdPct: v })}
                />
                <RangeField
                  label="Umbral de retirada"
                  value={enemy.ai.fleeThresholdPct}
                  display={
                    enemy.ai.fleeThresholdPct === 0
                      ? 'Nunca'
                      : `< ${enemy.ai.fleeThresholdPct}% PV`
                  }
                  min={0}
                  max={40}
                  step={5}
                  onChange={(v) => patchAI({ fleeThresholdPct: v })}
                />

                <div className="flex items-center justify-between gap-2 pt-1">
                  <ToggleSwitch
                    label="Cono de visión"
                    checked={enemy.ai.showOverlays}
                    onChange={(v) => patchAI({ showOverlays: v })}
                  />

                  <button
                    type="button"
                    onClick={() => onModeChange(mode === 'arena' ? 'studio' : 'arena')}
                    className="px-3.5 py-1.5 text-xs font-semibold bg-white text-[#090c11] hover:bg-slate-200 rounded-lg transition-colors whitespace-nowrap cursor-pointer"
                  >
                    {mode === 'arena' ? 'Volver al taller' : 'Abrir Arena IA'}
                  </button>
                </div>
              </div>
            </div>
          )}

          {tab === 'bestiary' && (
            <div className="space-y-3">
              <div className="flex items-center justify-between gap-2 flex-wrap">
                <div className="flex items-center gap-2 flex-wrap">
                  <div className="inline-flex items-center gap-1 p-0.5 bg-white/5 rounded-lg">
                    {(
                      [
                        ['all', `Todos (${bestiary.length})`],
                        ['infantil', `Infantil (${INFANTIL_ARCHETYPES.length})`],
                        ['juvenil', `Juvenil (${JUVENIL_ARCHETYPES.length})`],
                        ['oscuro', `Oscuro (${OSCURO_ARCHETYPES.length})`],
                      ] as const
                    ).map(([fId, fLabel]) => (
                      <button
                        key={fId}
                        type="button"
                        onClick={() => setBestiaryFilter(fId)}
                        className={`px-2.5 py-1 text-[11px] rounded-md transition-colors whitespace-nowrap cursor-pointer ${
                          bestiaryFilter === fId
                            ? 'bg-white text-[#090c11] font-semibold'
                            : 'text-slate-400 hover:text-white'
                        }`}
                      >
                        {fLabel}
                      </button>
                    ))}
                  </div>
                  <div className="relative w-44">
                    <Search className="w-3.5 h-3.5 text-slate-500 absolute left-2.5 top-1/2 -translate-y-1/2 pointer-events-none" />
                    <input
                      type="text"
                      value={bestiarySearch}
                      onChange={(e) => setBestiarySearch(e.target.value)}
                      placeholder="Buscar bicho..."
                      className="w-full pl-8 pr-2.5 py-1 text-xs bg-[#141a24] border border-white/10 rounded-lg text-white placeholder:text-slate-500 focus:outline-none focus:border-[#2dd4bf]"
                    />
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    onClick={onDuplicateEnemy}
                    className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs bg-white/8 hover:bg-white/14 text-white rounded-lg transition-colors cursor-pointer"
                  >
                    <Copy className="w-3.5 h-3.5" />
                    Duplicar
                  </button>
                  <button
                    type="button"
                    onClick={onResetDefault}
                    className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs bg-white/5 hover:bg-white/12 text-slate-300 rounded-lg transition-colors cursor-pointer"
                  >
                    <RotateCcw className="w-3.5 h-3.5" />
                    Restablecer
                  </button>
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-2">
                {filteredBestiary.map((item) => {
                  const isCurrent = item.id === enemy.id;
                  const isCustom = !item.id.startsWith('preset-');
                  return (
                    <div
                      key={item.id}
                      className={`flex items-center justify-between gap-2 px-3 py-2.5 rounded-xl border transition-colors ${
                        isCurrent
                          ? 'bg-[#14b8a6]/14 border-[#2dd4bf]'
                          : 'bg-[#121721] border-white/8 hover:border-white/20'
                      }`}
                    >
                      <button
                        type="button"
                        onClick={() => {
                          setStyleGroup(getCreatureCategory(item.appearance.archetype));
                          onSelectPreset(item);
                        }}
                        className="flex-1 text-left min-w-0 cursor-pointer"
                      >
                        <div className="text-xs font-semibold text-white truncate">
                          {item.name}
                        </div>
                        <div className="text-[11px] text-slate-400 truncate mt-0.5">
                          {ARCHETYPE_LABELS[item.appearance.archetype]} ·{' '}
                          <span className="font-mono-num">{item.stats.maxHp} PV</span> ·{' '}
                          {item.attacks.length} atq.
                        </div>
                      </button>
                      {isCustom && (
                        <button
                          type="button"
                          onClick={() => onDeleteFromBestiary(item.id)}
                          aria-label={`Eliminar ${item.name}`}
                          className="p-1.5 text-rose-400 hover:bg-rose-500/15 rounded-lg cursor-pointer"
                        >
                          <Trash2 className="w-3.5 h-3.5" />
                        </button>
                      )}
                    </div>
                  );
                })}
                {filteredBestiary.length === 0 && (
                  <div className="col-span-full py-6 text-center text-xs text-slate-500">
                    No se encontraron enemigos con ese filtro.
                  </div>
                )}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
