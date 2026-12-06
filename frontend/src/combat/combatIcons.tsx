import { useId } from 'react';

export type CombatIconName =
  | 'attack'
  | 'defend'
  | 'abilities'
  | 'items'
  | 'advance'
  | 'sprint'
  | 'retreat'
  | 'disengage'
  | 'flee'
  | 'spell'
  | 'potion'
  | 'end-turn'
  | 'shield'
  | 'decline'
  | 'feature';

const STROKE = 1.75;

export function CombatIcon({ name, className }: { name: CombatIconName; className?: string }) {
  const common = {
    className,
    width: 22,
    height: 22,
    viewBox: '0 0 24 24',
    fill: 'none',
    stroke: 'currentColor',
    strokeWidth: STROKE,
    strokeLinecap: 'round' as const,
    strokeLinejoin: 'round' as const,
    'aria-hidden': true,
  };

  switch (name) {
    case 'attack':
      return (
        <svg {...common}>
          <path d="M4 20 L14 4" />
          <path d="M14 4 L20 8 L16 14 L10 10 Z" />
          <path d="M6 18 L10 14" />
        </svg>
      );
    case 'defend':
      return (
        <svg {...common}>
          <path d="M12 3 L19 6 V12 C19 17 16 20 12 21 C8 20 5 17 5 12 V6 Z" />
        </svg>
      );
    case 'abilities':
      return (
        <svg {...common}>
          <path d="M12 3 L14 9 L20 9 L15 13 L17 19 L12 15 L7 19 L9 13 L4 9 L10 9 Z" />
        </svg>
      );
    case 'items':
      return (
        <svg {...common}>
          <rect x="5" y="8" width="14" height="12" rx="2" />
          <path d="M9 8 V6 C9 4.5 10 3 12 3 C14 3 15 4.5 15 6 V8" />
        </svg>
      );
    case 'advance':
      return (
        <svg {...common}>
          <path d="M5 12 H17" />
          <path d="M13 8 L17 12 L13 16" />
        </svg>
      );
    case 'sprint':
      return (
        <svg {...common}>
          <path d="M6 17 L8 11 L11 14 L14 8 L17 11 L19 17" />
          <path d="M6 17 H19" />
        </svg>
      );
    case 'retreat':
      return (
        <svg {...common}>
          <path d="M19 12 H7" />
          <path d="M11 8 L7 12 L11 16" />
        </svg>
      );
    case 'disengage':
      return (
        <svg {...common}>
          <path d="M8 12 H16" />
          <path d="M10 9 L8 12 L10 15" />
          <path d="M14 9 L16 12 L14 15" />
        </svg>
      );
    case 'flee':
      return (
        <svg {...common}>
          <path d="M6 17 C8 14 10 13 12 13 C14 13 16 14 18 17" />
          <path d="M12 13 V6" />
          <path d="M9 9 L12 6 L15 9" />
        </svg>
      );
    case 'spell':
      return (
        <svg {...common}>
          <path d="M12 2 L13.5 8.5 L20 10 L13.5 11.5 L12 18 L10.5 11.5 L4 10 L10.5 8.5 Z" />
        </svg>
      );
    case 'potion':
      return (
        <svg {...common}>
          <path d="M9 3 H15 V7 L18 20 H6 L9 7 Z" />
          <path d="M9 11 H15" />
        </svg>
      );
    case 'end-turn':
      return (
        <svg {...common}>
          <path d="M5 12 H17" />
          <path d="M13 8 L17 12 L13 16" />
        </svg>
      );
    case 'shield':
      return (
        <svg {...common}>
          <path d="M12 3 L19 6 V12 C19 16 16 19 12 20 C8 19 5 16 5 12 V6 Z" />
          <path d="M9 12 L11 14 L15 10" />
        </svg>
      );
    case 'decline':
      return (
        <svg {...common}>
          <path d="M6 6 L18 18" />
          <path d="M18 6 L6 18" />
        </svg>
      );
    case 'feature':
      return (
        <svg {...common}>
          <circle cx="12" cy="12" r="3" />
          <path d="M12 2 V5 M12 19 V22 M2 12 H5 M19 12 H22" />
        </svg>
      );
    default:
      return <svg {...common}><circle cx="12" cy="12" r="4" /></svg>;
  }
}

export type EnemyPortraitKind = 'goblin' | 'kobold' | 'wolf' | 'ghoul' | 'bandit' | 'boss' | 'humanoid';

export function resolveEnemyPortraitKind(foeType: string, templateKey?: string | null): EnemyPortraitKind {
  const blob = `${foeType} ${templateKey ?? ''}`.toLowerCase();
  if (blob.includes('goblin')) return 'goblin';
  if (blob.includes('kobold')) return 'kobold';
  if (blob.includes('wolf')) return 'wolf';
  if (blob.includes('ghoul') || blob.includes('skeleton') || blob.includes('undead')) return 'ghoul';
  if (blob.includes('bandit')) return 'bandit';
  if (blob.includes('warden') || blob.includes('boss') || blob.includes('bell')) return 'boss';
  return 'humanoid';
}

/** Painted portrait-plate art (SVG wash). No commissioned foe WebP assets yet — plate upgrade until art lands. */
export function EnemyPortraitArt({
  foeType,
  templateKey,
}: {
  foeType: string;
  templateKey?: string | null;
}) {
  const kind = resolveEnemyPortraitKind(foeType, templateKey);
  const washId = `enemy-wash-${useId().replace(/:/g, '')}`;
  return (
    <svg
      className="combat-enemy-portrait-art"
      viewBox="0 0 96 112"
      preserveAspectRatio="xMidYMid meet"
      aria-hidden
      data-foe-kind={kind}
    >
      <defs>
        <radialGradient id={washId} cx="42%" cy="32%" r="68%">
          <stop offset="0%" stopColor="rgba(255,236,200,0.28)" />
          <stop offset="55%" stopColor="rgba(0,0,0,0)" />
          <stop offset="100%" stopColor="rgba(0,0,0,0.45)" />
        </radialGradient>
      </defs>
      <rect width="96" height="112" fill={`url(#${washId})`} />
      {kind === 'wolf' && (
        <>
          <ellipse cx="48" cy="68" rx="30" ry="22" fill="#6b5a4e" />
          <ellipse cx="48" cy="62" rx="26" ry="16" fill="#8a7362" />
          <path d="M18 54 L30 28 L44 50 Z" fill="#5a4a40" />
          <path d="M78 54 L66 28 L52 50 Z" fill="#5a4a40" />
          <ellipse cx="48" cy="58" rx="16" ry="12" fill="#9a8170" />
          <circle cx="40" cy="56" r="2.4" fill="#1a120e" />
          <circle cx="56" cy="56" r="2.4" fill="#1a120e" />
          <path d="M44 64 H52" stroke="#2a1c14" strokeWidth="1.5" />
        </>
      )}
      {kind === 'goblin' && (
        <>
          <ellipse cx="48" cy="34" rx="22" ry="24" fill="#4f7a3a" />
          <ellipse cx="48" cy="36" rx="16" ry="17" fill="#6a9a4e" />
          <path d="M26 58 L48 54 L70 58 L66 102 L30 102 Z" fill="#3f6230" />
          <path d="M32 62 L48 58 L64 62 L60 96 L36 96 Z" fill="#557a3f" />
          <path d="M24 40 L12 22" stroke="#2f4a22" strokeWidth="3.2" strokeLinecap="round" />
          <path d="M72 40 L84 22" stroke="#2f4a22" strokeWidth="3.2" strokeLinecap="round" />
          <circle cx="40" cy="34" r="3.2" fill="#1a120e" />
          <circle cx="56" cy="34" r="3.2" fill="#1a120e" />
          <path d="M42 46 Q48 50 54 46" stroke="#2a1c14" strokeWidth="2" fill="none" />
          <ellipse cx="48" cy="28" rx="7" ry="3" fill="#c9a45c" opacity="0.55" />
        </>
      )}
      {kind === 'kobold' && (
        <>
          <ellipse cx="48" cy="36" rx="18" ry="20" fill="#8a4a2e" />
          <ellipse cx="48" cy="38" rx="13" ry="14" fill="#b56a3e" />
          <path d="M30 58 L48 54 L66 58 L62 100 L34 100 Z" fill="#6e3822" />
          <path d="M36 62 L48 58 L60 62 L56 94 L40 94 Z" fill="#8f4f30" />
          <path d="M34 24 L42 12 L48 26" fill="#6e3822" />
          <path d="M62 24 L54 12 L48 26" fill="#6e3822" />
          <circle cx="42" cy="36" r="2.6" fill="#1a120e" />
          <circle cx="54" cy="36" r="2.6" fill="#1a120e" />
          <path d="M44 46 H52" stroke="#2a1c14" strokeWidth="1.8" />
        </>
      )}
      {kind === 'ghoul' && (
        <>
          <circle cx="48" cy="30" r="20" fill="#8a9a7a" />
          <circle cx="48" cy="32" r="14" fill="#b8c4a8" />
          <path d="M30 52 L48 48 L66 52 L62 104 L34 104 Z" fill="#6f7d62" />
          <path d="M36 56 L48 52 L60 56 L56 98 L40 98 Z" fill="#95a484" />
          <circle cx="40" cy="30" r="2.8" fill="#1a120e" />
          <circle cx="56" cy="30" r="2.8" fill="#1a120e" />
          <path d="M40 42 L48 46 L56 42" stroke="#2a1c14" strokeWidth="2" fill="none" />
          <path d="M28 22 L34 12 M68 22 L62 12" stroke="#c9a45c" strokeWidth="2" opacity="0.7" />
        </>
      )}
      {kind === 'boss' && (
        <>
          <circle cx="48" cy="28" r="18" fill="#3a3038" />
          <path d="M28 48 L48 44 L68 48 L64 108 L32 108 Z" fill="#2a242c" />
          <path d="M34 52 L48 48 L62 52 L58 100 L38 100 Z" fill="#4a4048" />
          <path d="M30 16 L48 6 L66 16" stroke="#c9a45c" strokeWidth="3" fill="none" />
          <circle cx="48" cy="56" r="7" fill="#c9a45c" opacity="0.75" />
          <circle cx="40" cy="28" r="2.4" fill="#e8d5a3" />
          <circle cx="56" cy="28" r="2.4" fill="#e8d5a3" />
          <path d="M36 70 Q48 78 60 70" stroke="#c9a45c" strokeWidth="2" fill="none" opacity="0.7" />
        </>
      )}
      {(kind === 'humanoid' || kind === 'bandit') && (
        <>
          <circle cx="48" cy="28" r="18" fill="#6a5040" />
          <circle cx="48" cy="30" r="13" fill="#8a6a52" />
          <path d="M30 50 L48 46 L66 50 L62 104 L34 104 Z" fill="#4a3830" />
          <path d="M36 54 L48 50 L60 54 L56 98 L40 98 Z" fill="#6a5040" />
          {kind === 'bandit' && (
            <path d="M32 24 H64" stroke="#1a120e" strokeWidth="5" strokeLinecap="round" opacity="0.85" />
          )}
          <circle cx="42" cy="28" r="2.4" fill="#1a120e" />
          <circle cx="54" cy="28" r="2.4" fill="#1a120e" />
          <path d="M42 40 Q48 44 54 40" stroke="#2a1c14" strokeWidth="1.8" fill="none" />
        </>
      )}
    </svg>
  );
}

/** @deprecated Prefer EnemyPortraitArt inside the portrait plate. */
export function EnemySilhouette({ foeType, templateKey }: { foeType: string; templateKey?: string | null }) {
  return <EnemyPortraitArt foeType={foeType} templateKey={templateKey} />;
}

export function EnemyPortraitPlate({
  foeType,
  templateKey,
}: {
  foeType: string;
  templateKey?: string | null;
}) {
  const kind = resolveEnemyPortraitKind(foeType, templateKey);
  return (
    <div
      className={`combat-enemy-portrait-plate combat-enemy-portrait-${kind}`}
      data-testid="combat-enemy-portrait"
      aria-hidden="true"
    >
      <span className="combat-enemy-portrait-glow" />
      <EnemyPortraitArt foeType={foeType} templateKey={templateKey} />
    </div>
  );
}