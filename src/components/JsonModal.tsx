import { useState } from 'react';
import { Check, Copy, Download, Upload, X } from 'lucide-react';
import { normalizeEnemyConfig } from '../data/presets';
import { JUVENILE_SKILLS } from '../data/juvenileSkills';
import { EnemyConfig } from '../types/enemy';
import { GameExportPanel } from './GameExportPanel';

interface JsonModalProps {
  enemy: EnemyConfig;
  onImport: (config: EnemyConfig) => void;
  onClose: () => void;
}

export function JsonModal({ enemy, onImport, onClose }: JsonModalProps) {
  const [text, setText] = useState(() => JSON.stringify(enemy, null, 2));
  const [copied, setCopied] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(text);
      setCopied(true);
      setTimeout(() => setCopied(false), 1800);
    } catch {
      setError('No se pudo copiar al portapapeles.');
    }
  };

  const handleDownload = () => {
    const slug = enemy.name
      .toLowerCase()
      .replace(/[^a-z0-9]+/gi, '_')
      .replace(/^_|_$/g, '');
    const blob = new Blob([text], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${slug || 'enemigo'}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleImport = () => {
    try {
      const parsed = JSON.parse(text) as EnemyConfig;
      if (
        !parsed ||
        typeof parsed.name !== 'string' ||
        !parsed.appearance ||
        !parsed.stats ||
        !Array.isArray(parsed.attacks) ||
        !parsed.ai
      ) {
        setError('El JSON no contiene una estructura válida de enemigo.');
        return;
      }
      onImport(
        normalizeEnemyConfig({
          ...parsed,
          id: parsed.id || `import-${Date.now()}`,
        })
      );
      onClose();
    } catch {
      setError('JSON inválido. Revisa la sintaxis antes de importar.');
    }
  };

  return (
    <div
      className="fixed inset-0 z-40 flex items-center justify-center bg-[#06080d]/85 p-4"
      role="dialog"
      aria-modal="true"
      aria-labelledby="json-modal-title"
    >
      <div className="w-full max-w-2xl bg-[#0c1017] border border-white/12 rounded-2xl overflow-hidden shadow-[0_28px_80px_rgba(0,0,0,0.75)]">
        <div className="flex items-center justify-between px-5 py-4 border-b border-white/8">
          <div>
            <h2 id="json-modal-title" className="font-display text-base font-semibold text-white">
              Exportar enemigo
            </h2>
            <p className="text-xs text-slate-400 mt-0.5">
              Modelo 3D para juegos y ficha JSON para Godot, Unity, Unreal o JavaScript/TypeScript.
            </p>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Cerrar ventana"
            className="p-1.5 text-slate-400 hover:text-white rounded-lg cursor-pointer"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        <div className="p-5 space-y-3 max-h-[75vh] overflow-y-auto forge-scroll">
          {enemy.appearance.archetype in JUVENILE_SKILLS && <GameExportPanel config={enemy} />}
          <textarea
            value={text}
            onChange={(e) => {
              setText(e.target.value);
              setError(null);
            }}
            spellCheck={false}
            rows={14}
            className="w-full p-3.5 text-xs font-mono-num bg-[#070a0f] border border-white/10 rounded-xl text-slate-200 focus:outline-none focus:border-[#2dd4bf] forge-scroll"
          />

          {error && <p className="text-xs text-rose-400">{error}</p>}

          <div className="flex items-center justify-between gap-2 flex-wrap pt-1">
            <button
              type="button"
              onClick={handleImport}
              className="inline-flex items-center gap-1.5 px-3.5 py-2 text-xs font-medium bg-white/8 hover:bg-white/14 text-white rounded-lg transition-colors cursor-pointer"
            >
              <Upload className="w-3.5 h-3.5" />
              Cargar JSON editado
            </button>

            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={handleCopy}
                className="inline-flex items-center gap-1.5 px-3.5 py-2 text-xs font-medium bg-white/8 hover:bg-white/14 text-white rounded-lg transition-colors cursor-pointer"
              >
                {copied ? <Check className="w-3.5 h-3.5 text-[#2dd4bf]" /> : <Copy className="w-3.5 h-3.5" />}
                {copied ? 'Copiado' : 'Copiar'}
              </button>
              <button
                type="button"
                onClick={handleDownload}
                className="inline-flex items-center gap-1.5 px-4 py-2 text-xs font-semibold bg-[#2dd4bf] hover:bg-[#5eead4] text-[#061312] rounded-lg transition-colors cursor-pointer"
              >
                <Download className="w-3.5 h-3.5" />
                Descargar .json
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
