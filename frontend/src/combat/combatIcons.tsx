import { useI18n } from '../i18n';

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

/** Empty plate. Commissioned foe art is not in the game yet — say so instead of drawing a stand-in. */
export function EnemyPortraitArt(_props: {
  foeType: string;
  templateKey?: string | null;
}) {
  const { t } = useI18n();
  return (
    <p className="combat-enemy-portrait-pending" data-testid="combat-enemy-portrait-pending">
      {t('Final painted art pending')}
    </p>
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
    >
      <span className="combat-enemy-portrait-glow" />
      <EnemyPortraitArt foeType={foeType} templateKey={templateKey} />
    </div>
  );
}