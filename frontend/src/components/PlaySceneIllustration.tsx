import { useState } from 'react';
import { useI18n } from '../i18n';
import { displayLocation } from '../i18n/gameDisplay';

type SceneKind =
  | 'cellar'
  | 'crypt'
  | 'market'
  | 'shrine'
  | 'bandit'
  | 'river'
  | 'landing'
  | 'ledger'
  | 'brass'
  | 'wharf'
  | 'default';

/**
 * Painted plates under frontend/public/locations.
 * Canonical Chapter One names get distinct art; sceneKind remains the SVG fallback.
 */
const LOCATION_NAME_PLATES: Record<string, string> = {
  'the whispering cellar': '/locations/whispering-cellar.webp',
  'the sunken corridor': '/locations/sunken-corridor.webp',
  'the underground river': '/locations/underground-river.webp',
  'the shrine of the forgotten': '/locations/shrine-forgotten.webp',
  'the goblin market': '/locations/goblin-market.webp',
  'the bandit camp': '/locations/bandit-camp.webp',
  'the vault of echoes': '/locations/vault-of-echoes.webp',
  'the forgotten crypt': '/locations/forgotten-crypt.webp',
  "the bell warden's pit": '/locations/bell-warden-pit.webp',
};

const SCENE_KIND_PLATES: Partial<Record<SceneKind, string>> = {
  cellar: '/locations/whispering-cellar.webp',
};

export function sceneKindFromLocation(location: string): SceneKind {
  const key = location.toLowerCase();
  if (key.includes('cellar') || key.includes('sklep')) return 'cellar';
  if (key.includes('wharf') || key.includes('nábřež') || key.includes('přístav rozbit')) return 'wharf';
  if (key.includes('moonbroken') || (key.includes('landing') && !key.includes('wharf'))) return 'landing';
  if (key.includes('ledger') || key.includes('výřez') || key.includes('účetní')) return 'ledger';
  if (key.includes('brass') || key.includes('mosaz')) return 'brass';
  if (
    key.includes('crypt') ||
    key.includes('vault') ||
    key.includes('pit') ||
    key.includes('warden')
  ) {
    return 'crypt';
  }
  if (key.includes('market')) return 'market';
  if (key.includes('shrine')) return 'shrine';
  if (key.includes('bandit') || key.includes('camp')) return 'bandit';
  if (key.includes('river') || key.includes('corridor')) return 'river';
  return 'default';
}

export function locationPlateSrc(location: string): string | null {
  const raw = (location || '').trim().toLowerCase();
  if (raw && LOCATION_NAME_PLATES[raw]) return LOCATION_NAME_PLATES[raw];
  const kind = sceneKindFromLocation(location || '');
  return SCENE_KIND_PLATES[kind] ?? null;
}

/** Dense place silhouette — reads as a dungeon/market/river even in a short band. */
function SceneSilhouette({ kind }: { kind: SceneKind }) {
  if (kind === 'cellar') {
    // Scenic plate (not a tiny icon band): arches, torch glow, sealed slab, barrels, chains.
    return (
      <svg className="play-scene-silhouette play-scene-plate" viewBox="0 0 400 200" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">
        <defs>
          <radialGradient id="cellar-torch" cx="18%" cy="42%" r="35%">
            <stop offset="0%" stopColor="#d4a574" stopOpacity="0.55" />
            <stop offset="55%" stopColor="#6a4a28" stopOpacity="0.12" />
            <stop offset="100%" stopColor="#000" stopOpacity="0" />
          </radialGradient>
          <linearGradient id="cellar-floor" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="currentColor" stopOpacity="0" />
            <stop offset="100%" stopColor="currentColor" stopOpacity="0.35" />
          </linearGradient>
        </defs>
        <rect x="0" y="0" width="400" height="200" fill="url(#cellar-torch)" />
        <path d="M0 168 H400" stroke="currentColor" strokeWidth="2" opacity="0.08" />
        <path d="M0 148 H400" stroke="currentColor" strokeWidth="1.5" opacity="0.06" />
        <path d="M4 188 V62 Q52 10 100 62 V188 Z" fill="currentColor" opacity="0.2" />
        <path d="M300 188 V62 Q348 10 396 62 V188 Z" fill="currentColor" opacity="0.2" />
        <path d="M88 188 V78 Q140 28 190 78 V188" fill="currentColor" opacity="0.1" />
        <path d="M210 188 V78 Q260 28 312 78 V188" fill="currentColor" opacity="0.1" />
        <path d="M118 28 v52 M122 28 v48" stroke="currentColor" strokeWidth="1.6" opacity="0.35" />
        <path d="M278 22 v58 M282 22 v54" stroke="currentColor" strokeWidth="1.6" opacity="0.32" />
        <circle cx="120" cy="84" r="3" fill="currentColor" opacity="0.4" />
        <circle cx="280" cy="84" r="3" fill="currentColor" opacity="0.38" />
        <ellipse cx="58" cy="168" rx="26" ry="16" fill="currentColor" opacity="0.32" />
        <ellipse cx="58" cy="154" rx="26" ry="12" fill="currentColor" opacity="0.22" />
        <ellipse cx="92" cy="174" rx="18" ry="11" fill="currentColor" opacity="0.26" />
        <rect x="132" y="72" width="136" height="88" rx="5" fill="currentColor" opacity="0.48" />
        <rect x="142" y="82" width="116" height="68" rx="3" fill="none" stroke="currentColor" strokeWidth="2.4" opacity="0.65" />
        <path d="M132 72 L200 42 L268 72" fill="none" stroke="currentColor" strokeWidth="3.2" opacity="0.5" />
        <circle cx="200" cy="112" r="18" fill="none" stroke="currentColor" strokeWidth="2.6" opacity="0.78" />
        <path d="M200 96c6 7 14 12 20 14-8 3-14 10-17 20-3-10-9-17-17-20 6-2 14-7 14-14Z" fill="currentColor" opacity="0.62" />
        <path d="M188 128 h24 M194 136 h12" stroke="currentColor" strokeWidth="2" opacity="0.45" />
        <path d="M156 150 l18 -8 M162 156 l22 -6" stroke="currentColor" strokeWidth="1.4" opacity="0.55" />
        <rect x="0" y="160" width="400" height="40" fill="url(#cellar-floor)" />
        <path d="M16 178 C90 162 150 188 210 170 C270 152 330 186 392 168" fill="none" stroke="currentColor" strokeWidth="7" opacity="0.14" />
      </svg>
    );
  }
  if (kind === 'market') {
    // Stall aisle: awnings, hanging bells, warm stall glow — Nib's counter center.
    return (
      <svg className="play-scene-silhouette play-scene-plate" viewBox="0 0 400 200" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">
        <defs>
          <radialGradient id="market-brazier" cx="32%" cy="48%" r="40%">
            <stop offset="0%" stopColor="#e0a050" stopOpacity="0.5" />
            <stop offset="60%" stopColor="#6a4020" stopOpacity="0.12" />
            <stop offset="100%" stopColor="#000" stopOpacity="0" />
          </radialGradient>
        </defs>
        <rect x="0" y="0" width="400" height="200" fill="url(#market-brazier)" />
        <path d="M8 188 V70 L70 28 L132 70 V188 Z" fill="currentColor" opacity="0.22" />
        <path d="M148 188 V58 L220 18 L292 58 V188 Z" fill="currentColor" opacity="0.34" />
        <path d="M308 188 V74 L350 36 L392 74 V188 Z" fill="currentColor" opacity="0.2" />
        <path d="M148 58 H292" stroke="currentColor" strokeWidth="6" opacity="0.28" />
        <path d="M170 58 v28 M210 58 v34 M250 58 v26" stroke="currentColor" strokeWidth="1.6" opacity="0.45" />
        <circle cx="170" cy="92" r="5" fill="currentColor" opacity="0.55" />
        <circle cx="210" cy="98" r="5" fill="currentColor" opacity="0.5" />
        <circle cx="250" cy="90" r="5" fill="currentColor" opacity="0.48" />
        <rect x="168" y="118" width="104" height="42" rx="3" fill="currentColor" opacity="0.42" />
        <path d="M188 132 h64 M198 142 h44" stroke="currentColor" strokeWidth="2" opacity="0.4" />
        <ellipse cx="78" cy="168" rx="22" ry="10" fill="currentColor" opacity="0.2" />
        <path d="M12 176 H388" stroke="currentColor" strokeWidth="3" opacity="0.12" />
      </svg>
    );
  }
  if (kind === 'shrine') {
    // Intimate chapel: cracked altar, empty bell mount, caretaker silhouette right.
    return (
      <svg className="play-scene-silhouette play-scene-plate" viewBox="0 0 400 200" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">
        <defs>
          <radialGradient id="shrine-candle" cx="50%" cy="58%" r="32%">
            <stop offset="0%" stopColor="#e8d5a3" stopOpacity="0.45" />
            <stop offset="55%" stopColor="#8a7040" stopOpacity="0.1" />
            <stop offset="100%" stopColor="#000" stopOpacity="0" />
          </radialGradient>
        </defs>
        <rect x="0" y="0" width="400" height="200" fill="url(#shrine-candle)" />
        <path d="M24 188 V70 L90 28 L156 70 V188" fill="currentColor" opacity="0.16" />
        <path d="M244 188 V70 L310 28 L376 70 V188" fill="currentColor" opacity="0.16" />
        <rect x="156" y="108" width="88" height="52" rx="4" fill="currentColor" opacity="0.4" />
        <path d="M168 108 L200 62 L232 108" fill="currentColor" opacity="0.48" />
        <circle cx="200" cy="84" r="7" fill="none" stroke="currentColor" strokeWidth="2.4" opacity="0.7" />
        <path d="M200 74 v6" stroke="currentColor" strokeWidth="2" opacity="0.55" />
        <circle cx="200" cy="118" r="4" fill="currentColor" opacity="0.65" />
        <path d="M318 188 V96 c0-18 14-32 28-32 s28 14 28 32 V188" fill="currentColor" opacity="0.28" />
        <path d="M12 176 H388" stroke="currentColor" strokeWidth="2" opacity="0.1" />
      </svg>
    );
  }
  if (kind === 'crypt') {
    // Echo chamber / pit: hanging bells, spiral descent, cold vault light.
    return (
      <svg className="play-scene-silhouette play-scene-plate" viewBox="0 0 400 200" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">
        <defs>
          <radialGradient id="crypt-cold" cx="72%" cy="28%" r="38%">
            <stop offset="0%" stopColor="#7aa0b8" stopOpacity="0.35" />
            <stop offset="100%" stopColor="#000" stopOpacity="0" />
          </radialGradient>
        </defs>
        <rect x="0" y="0" width="400" height="200" fill="url(#crypt-cold)" />
        <rect x="18" y="20" width="28" height="150" fill="currentColor" opacity="0.2" />
        <rect x="354" y="20" width="28" height="150" fill="currentColor" opacity="0.2" />
        <path d="M70 188 V52 Q200 8 330 52 V188" fill="currentColor" opacity="0.16" />
        <path d="M118 18 v54 M122 18 v50" stroke="currentColor" strokeWidth="1.8" opacity="0.4" />
        <path d="M278 14 v58 M282 14 v54" stroke="currentColor" strokeWidth="1.8" opacity="0.38" />
        <ellipse cx="120" cy="78" rx="14" ry="10" fill="none" stroke="currentColor" strokeWidth="2.2" opacity="0.55" />
        <ellipse cx="280" cy="74" rx="14" ry="10" fill="none" stroke="currentColor" strokeWidth="2.2" opacity="0.5" />
        <ellipse cx="200" cy="168" rx="54" ry="18" fill="currentColor" opacity="0.28" />
        <ellipse cx="200" cy="168" rx="28" ry="10" fill="currentColor" opacity="0.45" />
        <rect x="168" y="88" width="64" height="58" rx="5" fill="currentColor" opacity="0.38" />
        <circle cx="200" cy="116" r="10" fill="none" stroke="currentColor" strokeWidth="2.4" opacity="0.65" />
        <path d="M12 178 H388" stroke="currentColor" strokeWidth="2" opacity="0.1" />
      </svg>
    );
  }
  if (kind === 'bandit') {
    // Cave drill yard: cookfire, tent silhouette, crate foreground.
    return (
      <svg className="play-scene-silhouette play-scene-plate" viewBox="0 0 400 200" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">
        <defs>
          <radialGradient id="bandit-fire" cx="42%" cy="72%" r="34%">
            <stop offset="0%" stopColor="#e09040" stopOpacity="0.55" />
            <stop offset="50%" stopColor="#6a3a18" stopOpacity="0.14" />
            <stop offset="100%" stopColor="#000" stopOpacity="0" />
          </radialGradient>
        </defs>
        <rect x="0" y="0" width="400" height="200" fill="url(#bandit-fire)" />
        <path d="M28 188 L110 48 L192 188 Z" fill="currentColor" opacity="0.3" />
        <path d="M236 188 L310 40 L384 188 Z" fill="currentColor" opacity="0.24" />
        <circle cx="168" cy="152" r="22" fill="currentColor" opacity="0.22" />
        <path d="M168 130 V98" stroke="currentColor" strokeWidth="4" opacity="0.55" />
        <path d="M152 112 H184" stroke="currentColor" strokeWidth="3" opacity="0.4" />
        <rect x="48" y="148" width="52" height="28" rx="2" fill="currentColor" opacity="0.36" />
        <rect x="62" y="138" width="40" height="14" rx="2" fill="currentColor" opacity="0.28" />
        <path d="M16 176 H384" stroke="currentColor" strokeWidth="3" opacity="0.12" />
      </svg>
    );
  }
  if (kind === 'river') {
    // Flooded corridor / river: lantern left, pale shrine-light right, water channel.
    return (
      <svg className="play-scene-silhouette play-scene-plate" viewBox="0 0 400 200" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">
        <defs>
          <radialGradient id="river-lantern" cx="18%" cy="46%" r="28%">
            <stop offset="0%" stopColor="#e0b060" stopOpacity="0.55" />
            <stop offset="100%" stopColor="#000" stopOpacity="0" />
          </radialGradient>
          <radialGradient id="river-door" cx="82%" cy="42%" r="30%">
            <stop offset="0%" stopColor="#7aa0b8" stopOpacity="0.45" />
            <stop offset="100%" stopColor="#000" stopOpacity="0" />
          </radialGradient>
        </defs>
        <rect x="0" y="0" width="400" height="200" fill="url(#river-door)" />
        <rect x="0" y="0" width="400" height="200" fill="url(#river-lantern)" />
        <path d="M0 188 V70 Q70 28 140 70 V188" fill="currentColor" opacity="0.28" />
        <path d="M260 188 V70 Q330 28 400 70 V188" fill="currentColor" opacity="0.28" />
        <path d="M120 188 V96 Q200 48 280 96 V188" fill="currentColor" opacity="0.14" />
        <path d="M48 52 v46" stroke="currentColor" strokeWidth="2.4" opacity="0.55" />
        <circle cx="48" cy="104" r="9" fill="currentColor" opacity="0.62" />
        <path d="M34 120 L48 104 L62 120" fill="currentColor" opacity="0.32" />
        <rect x="328" y="58" width="22" height="54" rx="2" fill="currentColor" opacity="0.42" />
        <path d="M332 58 h14 M335 70 h8" stroke="currentColor" strokeWidth="2" opacity="0.35" />
        <path d="M8 138 C80 114 140 164 210 134 C280 104 340 156 392 128" fill="none" stroke="currentColor" strokeWidth="14" opacity="0.3" />
        <path d="M8 156 C90 134 150 178 220 150 C290 122 350 168 392 146" fill="none" stroke="currentColor" strokeWidth="8" opacity="0.2" />
        <ellipse cx="190" cy="168" rx="12" ry="5" fill="currentColor" opacity="0.4" />
        <ellipse cx="248" cy="172" rx="8" ry="3" fill="currentColor" opacity="0.28" />
        <path d="M12 178 H388" stroke="currentColor" strokeWidth="2" opacity="0.12" />
      </svg>
    );
  }
  if (kind === 'landing') {
    return (
      <svg className="play-scene-silhouette play-scene-plate" viewBox="0 0 400 200" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">
        <defs>
          <radialGradient id="landing-moon" cx="78%" cy="22%" r="28%">
            <stop offset="0%" stopColor="#b8c8e0" stopOpacity="0.45" />
            <stop offset="100%" stopColor="#000" stopOpacity="0" />
          </radialGradient>
          <linearGradient id="landing-silt" x1="0" y1="0.7" x2="0" y2="1">
            <stop offset="0%" stopColor="currentColor" stopOpacity="0.06" />
            <stop offset="100%" stopColor="currentColor" stopOpacity="0.28" />
          </linearGradient>
        </defs>
        <rect x="0" y="0" width="400" height="200" fill="url(#landing-moon)" />
        <path d="M0 138 C80 118 140 152 220 132 C300 112 340 148 400 128 L400 200 L0 200 Z" fill="url(#landing-silt)" />
        <path d="M32 188 V88 Q88 52 148 88 V188" fill="currentColor" opacity="0.24" />
        <path d="M252 188 V78 Q308 42 368 78 V188" fill="currentColor" opacity="0.2" />
        <rect x="168" y="102" width="72" height="78" rx="3" fill="currentColor" opacity="0.36" />
        <path d="M180 102 V72 h48 v30" fill="currentColor" opacity="0.28" />
        <path d="M118 118 H282" stroke="currentColor" strokeWidth="2.4" opacity="0.42" />
        <circle cx="142" cy="118" r="6" fill="none" stroke="currentColor" strokeWidth="2" opacity="0.55" />
        <circle cx="178" cy="118" r="6" fill="none" stroke="currentColor" strokeWidth="2" opacity="0.5" />
        <circle cx="214" cy="118" r="6" fill="none" stroke="currentColor" strokeWidth="2" opacity="0.48" />
        <circle cx="250" cy="118" r="6" fill="none" stroke="currentColor" strokeWidth="2" opacity="0.45" />
        <path d="M188 78 V48" stroke="currentColor" strokeWidth="3" opacity="0.5" />
        <path d="M176 48 h24" stroke="currentColor" strokeWidth="2.6" opacity="0.45" />
        <ellipse cx="88" cy="162" rx="14" ry="5" fill="currentColor" opacity="0.35" />
        <ellipse cx="310" cy="168" rx="18" ry="6" fill="currentColor" opacity="0.3" />
        <path d="M16 176 H384" stroke="currentColor" strokeWidth="3" opacity="0.12" />
      </svg>
    );
  }
  if (kind === 'ledger') {
    return (
      <svg className="play-scene-silhouette play-scene-plate" viewBox="0 0 400 200" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">
        <defs>
          <radialGradient id="ledger-lamp" cx="28%" cy="40%" r="32%">
            <stop offset="0%" stopColor="#e8d090" stopOpacity="0.42" />
            <stop offset="100%" stopColor="#000" stopOpacity="0" />
          </radialGradient>
        </defs>
        <rect x="0" y="0" width="400" height="200" fill="url(#ledger-lamp)" />
        <path d="M48 188 V68 Q120 28 200 68 V188" fill="currentColor" opacity="0.14" />
        <path d="M200 188 V68 Q280 28 352 68 V188" fill="currentColor" opacity="0.14" />
        <rect x="98" y="54" width="204" height="118" rx="4" fill="currentColor" opacity="0.32" />
        <path d="M118 78 H282 M118 98 H262 M118 118 H240 M118 138 H268" stroke="currentColor" strokeWidth="2" opacity="0.38" />
        <rect x="128" y="148" width="48" height="14" rx="2" fill="currentColor" opacity="0.45" />
        <path d="M62 42 L78 88 L94 42" fill="none" stroke="currentColor" strokeWidth="2" opacity="0.35" />
        <circle cx="78" cy="88" r="10" fill="currentColor" opacity="0.32" />
        <path d="M288 92 L312 72 L336 96" stroke="currentColor" strokeWidth="2.4" opacity="0.4" />
        <path d="M12 176 H388" stroke="currentColor" strokeWidth="2" opacity="0.1" />
      </svg>
    );
  }
  if (kind === 'brass') {
    return (
      <svg className="play-scene-silhouette play-scene-plate" viewBox="0 0 400 200" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">
        <defs>
          <radialGradient id="brass-forge" cx="55%" cy="62%" r="36%">
            <stop offset="0%" stopColor="#d4a060" stopOpacity="0.5" />
            <stop offset="100%" stopColor="#000" stopOpacity="0" />
          </radialGradient>
        </defs>
        <rect x="0" y="0" width="400" height="200" fill="url(#brass-forge)" />
        <rect x="24" y="48" width="48" height="120" fill="currentColor" opacity="0.22" />
        <rect x="328" y="48" width="48" height="120" fill="currentColor" opacity="0.22" />
        <path d="M140 188 V68 h120 v120" fill="currentColor" opacity="0.3" />
        <circle cx="200" cy="118" r="28" fill="none" stroke="currentColor" strokeWidth="3" opacity="0.55" />
        <ellipse cx="158" cy="152" rx="22" ry="12" fill="currentColor" opacity="0.28" />
        <ellipse cx="242" cy="148" rx="18" ry="10" fill="currentColor" opacity="0.26" />
        <path d="M168 156 h64" stroke="currentColor" strokeWidth="4" opacity="0.4" />
        <rect x="288" y="132" width="56" height="40" rx="2" fill="currentColor" opacity="0.36" />
        <path d="M48 88 h24 M360 96 h20" stroke="currentColor" strokeWidth="2.4" opacity="0.38" />
        <path d="M116 56 L128 72 M284 52 L296 68" stroke="currentColor" strokeWidth="2" opacity="0.42" />
        <path d="M16 176 H384" stroke="currentColor" strokeWidth="3" opacity="0.12" />
      </svg>
    );
  }
  if (kind === 'wharf') {
    return (
      <svg className="play-scene-silhouette play-scene-plate" viewBox="0 0 400 200" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">
        <defs>
          <linearGradient id="wharf-water" x1="0" y1="0.6" x2="0" y2="1">
            <stop offset="0%" stopColor="currentColor" stopOpacity="0.08" />
            <stop offset="100%" stopColor="currentColor" stopOpacity="0.32" />
          </linearGradient>
          <radialGradient id="wharf-moon-mark" cx="50%" cy="38%" r="22%">
            <stop offset="0%" stopColor="#c0d0e8" stopOpacity="0.35" />
            <stop offset="100%" stopColor="#000" stopOpacity="0" />
          </radialGradient>
        </defs>
        <rect x="0" y="0" width="400" height="200" fill="url(#wharf-moon-mark)" />
        <rect x="0" y="118" width="400" height="82" fill="url(#wharf-water)" />
        <path d="M28 188 V92 h52 v96 M318 188 V82 h62 v106" fill="currentColor" opacity="0.28" />
        <path d="M88 188 H312" stroke="currentColor" strokeWidth="16" opacity="0.38" />
        <rect x="128" y="72" width="144" height="96" rx="4" fill="currentColor" opacity="0.34" />
        <path d="M144 72 V48 h112 v24" fill="currentColor" opacity="0.42" />
        <path d="M168 112 h64 M178 128 h44" stroke="currentColor" strokeWidth="2.2" opacity="0.4" />
        <rect x="152" y="148" width="96" height="32" rx="2" fill="currentColor" opacity="0.45" />
        <circle cx="200" cy="52" r="18" fill="none" stroke="currentColor" strokeWidth="2.8" opacity="0.55" />
        <path d="M200 34 v8 M188 52 h24" stroke="currentColor" strokeWidth="2" opacity="0.4" />
        <path d="M8 132 C88 108 152 152 212 124 C272 96 338 144 392 120" fill="none" stroke="currentColor" strokeWidth="7" opacity="0.16" />
        <path d="M16 176 H384" stroke="currentColor" strokeWidth="2" opacity="0.1" />
      </svg>
    );
  }
  return (
    <svg className="play-scene-silhouette play-scene-plate" viewBox="0 0 400 200" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">
      <path d="M20 188 V60 L100 22 L180 60 V188" fill="currentColor" opacity="0.18" />
      <path d="M220 188 V60 L300 22 L380 60 V188" fill="currentColor" opacity="0.18" />
      <rect x="160" y="88" width="80" height="56" rx="4" fill="currentColor" opacity="0.34" />
      <path d="M12 176 H388" stroke="currentColor" strokeWidth="2" opacity="0.1" />
    </svg>
  );
}

/** Location-keyed atmosphere band — painted plate for Chapter One, else SVG fallback. */
export function PlaySceneIllustration({
  location,
  atmosphere,
}: {
  location: string;
  atmosphere?: string | null;
}) {
  const { locale } = useI18n();
  const place = displayLocation(location || 'The Whispering Cellar', locale);
  const key = (location || 'unknown').toLowerCase();
  const kind = sceneKindFromLocation(location || '');
  const plateSrc = locationPlateSrc(location || '');
  const [photoFailed, setPhotoFailed] = useState(false);
  const hasPhoto = Boolean(plateSrc) && !photoFailed;

  return (
    <div
      className={`play-scene-illustration${hasPhoto ? ' has-photo' : ''}`}
      data-testid="play-scene-illustration"
      data-location={location}
      data-location-key={key}
      data-scene-kind={kind}
      data-has-photo={hasPhoto ? 'true' : 'false'}
      role="img"
      aria-label={place}
    >
      {hasPhoto && plateSrc ? (
        <img
          className="play-scene-illustration-photo"
          data-testid="play-scene-photo"
          src={plateSrc}
          alt=""
          draggable={false}
          onError={() => setPhotoFailed(true)}
        />
      ) : (
        <>
          <div className="play-scene-illustration-wash" aria-hidden="true" />
          <div className="play-scene-illustration-depth" aria-hidden="true" />
          <SceneSilhouette kind={kind} />
        </>
      )}
      <div className="play-scene-illustration-vignette" aria-hidden="true" />
      {atmosphere ? (
        <div className="play-scene-illustration-copy">
          <p className="play-scene-illustration-atmosphere" data-testid="play-scene-atmosphere">
            {atmosphere}
          </p>
        </div>
      ) : null}
    </div>
  );
}
