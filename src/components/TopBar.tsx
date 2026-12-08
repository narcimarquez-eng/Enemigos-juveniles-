import { RotateCcw, Shield, Swords, Volume2, VolumeX } from 'lucide-react';
import {
  computeHeroCombatSummary,
  HERO_ARMOR_META,
  HERO_SHIELD_LABELS,
  HERO_WEAPON_META,
} from '../data/heroPresets';
import { ARCHETYPE_LABELS, ELEMENT_META } from '../data/presets';
import {
  CameraPreset,
  EnemyConfig,
  LiveArenaTelemetry,
  WorkspaceMode,
} from '../types/enemy';
import { HeroConfig } from '../types/hero';

interface TopBarProps {
  enemy: EnemyConfig;
  hero: HeroConfig;
  mode: WorkspaceMode;
  muted: boolean;
  telemetry: LiveArenaTelemetry;
  onModeChange: (mode: WorkspaceMode) => void;
  onToggleMute: () => void;
  onCameraPreset: (preset: CameraPreset) => void;
  onOpenExport: () => void;
  onHeroAttack: () => void;
  onTriggerParry: () => void;
  onResetArena: () => void;
}

export function TopBar({
  enemy,
  hero,
  mode,
  muted,
  telemetry,
  onModeChange,
  onToggleMute,
  onCameraPreset,
  onOpenExport,
  onHeroAttack,
  onTriggerParry,
  onResetArena,
}: TopBarProps) {
  const hpPct = Math.max(
    0,
    Math.min(100, (telemetry.enemyHp / Math.max(1, telemetry.enemyMaxHp)) * 100)
  );
  const heroCombat = computeHeroCombatSummary(hero);

  return (
    <div className="pointer-events-none fixed top-0 left-0 right-0 z-20 flex flex-col">
      {/* Strict 3-Zone Top Bar Contract — Ultra-clean Obsidian Carbon */}
      <header className="pointer-events-auto flex items-center justify-between gap-6 px-6 py-3 bg-[#0a0d13]/94 border-b border-white/8">
        {/* Zone 1: Single-line geometric brand wordmark */}
        <div className="font-display text-base font-semibold tracking-tight text-white whitespace-nowrap shrink-0">
          Forja de Bestias
        </div>

        {/* Zone 2: Clean single-line navigation links */}
        <nav className="flex items-center gap-6 text-sm font-medium">
          <button
            type="button"
            onClick={() => onModeChange('studio')}
            className={`whitespace-nowrap shrink-0 py-0.5 transition-colors border-b-2 cursor-pointer ${
              mode === 'studio'
                ? 'text-white border-[#14b8a6]'
                : 'text-slate-400 border-transparent hover:text-white'
            }`}
          >
            Taller 3D
          </button>
          <button
            type="button"
            onClick={() => onModeChange('hero')}
            className={`whitespace-nowrap shrink-0 py-0.5 transition-colors border-b-2 cursor-pointer ${
              mode === 'hero'
                ? 'text-white border-[#14b8a6]'
                : 'text-slate-400 border-transparent hover:text-white'
            }`}
          >
            Héroe
          </button>
          <button
            type="button"
            onClick={() => onModeChange('arena')}
            className={`whitespace-nowrap shrink-0 py-0.5 transition-colors border-b-2 cursor-pointer ${
              mode === 'arena'
                ? 'text-white border-[#14b8a6]'
                : 'text-slate-400 border-transparent hover:text-white'
            }`}
          >
            Arena IA
          </button>
          <button
            type="button"
            onClick={() => onCameraPreset(mode === 'arena' ? 'tactical' : 'hero')}
            className="hidden md:inline-block whitespace-nowrap shrink-0 py-0.5 text-slate-400 border-b-2 border-transparent hover:text-white transition-colors cursor-pointer"
          >
            Centrar vista
          </button>
          <button
            type="button"
            onClick={onToggleMute}
            aria-label={muted ? 'Activar audio' : 'Silenciar audio'}
            className="inline-flex items-center gap-1.5 whitespace-nowrap shrink-0 py-0.5 text-slate-400 border-b-2 border-transparent hover:text-white transition-colors cursor-pointer"
          >
            {muted ? <VolumeX className="w-4 h-4" /> : <Volume2 className="w-4 h-4" />}
            <span className="hidden sm:inline">{muted ? 'Silencio' : 'Audio'}</span>
          </button>
        </nav>

        {/* Zone 3: Single high-contrast primary CTA */}
        <div className="shrink-0">
          <button
            type="button"
            onClick={onOpenExport}
            className="px-4 py-2 text-xs font-semibold text-[#090c11] bg-white hover:bg-slate-200 rounded-lg transition-colors whitespace-nowrap shrink-0 cursor-pointer"
          >
            Exportar JSON
          </button>
        </div>
      </header>

      {/* Subtle Top-Left Subject Header & Conditional Hero/Arena HUD */}
      <div className="px-6 pt-4 flex items-start justify-between gap-4">
        <div className="pointer-events-auto bg-[#0c1017]/92 border border-white/10 rounded-2xl px-4 py-3 max-w-md shadow-[0_12px_32px_rgba(0,0,0,0.45)]">
          {mode === 'hero' ? (
            <>
              <div className="flex items-baseline justify-between gap-5">
                <h1 className="font-display text-base font-semibold tracking-tight text-white truncate">
                  {hero.name}
                </h1>
                <span className="text-xs font-mono-num text-[#2dd4bf] whitespace-nowrap shrink-0">
                  {HERO_ARMOR_META[hero.armorSet].styleTag}
                </span>
              </div>

              <div className="mt-0.5 flex items-center gap-2 text-xs text-slate-400 flex-wrap">
                <span>{HERO_WEAPON_META[hero.weapon].label}</span>
                <span aria-hidden="true">·</span>
                <span>{HERO_SHIELD_LABELS[hero.shield]}</span>
              </div>

              <div className="mt-2.5 pt-2.5 border-t border-white/8 flex items-center gap-4 text-[11px] font-mono-num text-slate-300">
                <span>ATK {heroCombat.attackDamage}</span>
                <span>DEF {heroCombat.totalDefense}</span>
                <span>VEL {heroCombat.moveSpeed} m/s</span>
              </div>

              <div className="mt-2.5 flex items-center gap-2">
                <button
                  type="button"
                  onClick={onHeroAttack}
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium bg-white/8 hover:bg-white/14 text-white rounded-lg transition-colors whitespace-nowrap cursor-pointer"
                >
                  <Swords className="w-3.5 h-3.5 text-[#2dd4bf]" />
                  Atacar (Espacio)
                </button>
                <button
                  type="button"
                  onClick={onTriggerParry}
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium bg-white/8 hover:bg-white/14 text-white rounded-lg transition-colors whitespace-nowrap cursor-pointer"
                >
                  <Shield className="w-3.5 h-3.5 text-sky-400" />
                  Parada (F)
                </button>
              </div>
            </>
          ) : (
            <>
              <div className="flex items-baseline justify-between gap-5">
                <h1 className="font-display text-base font-semibold tracking-tight text-white truncate">
                  {enemy.name}
                </h1>
                <span className="text-xs font-mono-num text-[#2dd4bf] whitespace-nowrap shrink-0">
                  {enemy.rank}
                </span>
              </div>

              <div className="mt-0.5 flex items-center gap-2 text-xs text-slate-400">
                <span>{ARCHETYPE_LABELS[enemy.appearance.archetype]}</span>
                <span aria-hidden="true">·</span>
                <span>{ELEMENT_META[enemy.appearance.element].label}</span>
                <span aria-hidden="true">·</span>
                <span className="font-mono-num text-slate-300">{enemy.stats.maxHp} PV</span>
              </div>

              {mode === 'arena' && (
                <div className="mt-3 pt-3 border-t border-white/8 space-y-2.5">
                  <div>
                    <div className="flex items-center justify-between text-xs mb-1.5">
                      <span className="text-slate-400">
                        IA:{' '}
                        <strong className="text-white font-semibold">
                          {telemetry.aiState}
                        </strong>
                        {telemetry.enraged ? ' · Fase Furia' : ''}
                      </span>
                      <span className="font-mono-num text-slate-200">
                        {telemetry.enemyHp}/{telemetry.enemyMaxHp} PV
                      </span>
                    </div>
                    <div className="w-full h-1.5 bg-white/10 rounded-full overflow-hidden">
                      <div
                        className={`h-full transition-all duration-150 rounded-full ${
                          telemetry.enraged ? 'bg-orange-500' : 'bg-rose-500'
                        }`}
                        style={{ width: `${hpPct}%` }}
                      />
                    </div>
                  </div>

                  <div className="flex items-center justify-between text-[11px] font-mono-num text-slate-400">
                    <span>Distancia: {telemetry.distanceToHero} m</span>
                    <span>
                      Impactos al héroe: {telemetry.heroHitsTaken}
                      {telemetry.lastDamageHearts ? ` (-${telemetry.lastDamageHearts}♥)` : ''}
                    </span>
                  </div>

                  <div className="flex items-center gap-2 pt-0.5">
                    <button
                      type="button"
                      onClick={onHeroAttack}
                      className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium bg-white/8 hover:bg-white/14 text-white rounded-lg transition-colors whitespace-nowrap cursor-pointer"
                    >
                      <Swords className="w-3.5 h-3.5 text-rose-400" />
                      Golpear (-{heroCombat.attackDamage})
                    </button>
                    <button
                      type="button"
                      onClick={onTriggerParry}
                      className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium bg-white/8 hover:bg-white/14 text-white rounded-lg transition-colors whitespace-nowrap cursor-pointer"
                    >
                      <Shield className="w-3.5 h-3.5 text-[#2dd4bf]" />
                      Parada
                    </button>
                    <button
                      type="button"
                      onClick={onResetArena}
                      className="inline-flex items-center gap-1.5 px-2.5 py-1.5 text-xs font-medium bg-white/5 hover:bg-white/12 text-slate-300 rounded-lg transition-colors whitespace-nowrap cursor-pointer"
                    >
                      <RotateCcw className="w-3.5 h-3.5" />
                      Reiniciar
                    </button>
                  </div>
                  <p className="text-[11px] text-slate-500">
                    WASD o clic para mover · Espacio atacar · F parada.
                  </p>
                </div>
              )}
            </>
          )}
        </div>
      </div>
    </div>
  );
}
