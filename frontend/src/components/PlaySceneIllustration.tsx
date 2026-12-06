import { useI18n } from '../i18n';
import { displayLocation } from '../i18n/gameDisplay';

type SceneKind =
  | 'cellar'
  | 'crypt'
  | 'market'
  | 'shrine'
  | 'bandit'
  | 'river'
  | 'default';

function sceneKindFromLocation(location: string): SceneKind {
  const key = location.toLowerCase();
  if (key.includes('cellar')) return 'cellar';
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

/** Dense place silhouette — reads as a dungeon/market/river even in a short band. */
function SceneSilhouette({ kind }: { kind: SceneKind }) {
  if (kind === 'cellar') {
    return (
      <svg className="play-scene-silhouette" viewBox="0 0 400 140" preserveAspectRatio="xMidYMax meet" aria-hidden="true" focusable="false">
        {/* Stone arches */}
        <path d="M8 132 V48 Q48 8 88 48 V132 Z" fill="currentColor" opacity="0.18" />
        <path d="M312 132 V48 Q352 8 392 48 V132 Z" fill="currentColor" opacity="0.18" />
        <path d="M78 132 V62 Q120 22 162 62 V132" fill="currentColor" opacity="0.12" />
        <path d="M238 132 V62 Q280 22 322 62 V132" fill="currentColor" opacity="0.12" />
        {/* Barrels */}
        <ellipse cx="54" cy="118" rx="22" ry="14" fill="currentColor" opacity="0.28" />
        <ellipse cx="54" cy="108" rx="22" ry="10" fill="currentColor" opacity="0.2" />
        <ellipse cx="86" cy="122" rx="16" ry="10" fill="currentColor" opacity="0.22" />
        {/* Sealed stone slab with crest */}
        <rect x="148" y="58" width="104" height="62" rx="4" fill="currentColor" opacity="0.42" />
        <rect x="156" y="66" width="88" height="46" rx="2" fill="none" stroke="currentColor" strokeWidth="2" opacity="0.55" />
        <circle cx="200" cy="88" r="12" fill="none" stroke="currentColor" strokeWidth="2.2" opacity="0.7" />
        <path d="M200 78c4 5 9 8 13 9-5 2-9 7-11 13-2-6-6-11-11-13 4-1 9-4 9-9Z" fill="currentColor" opacity="0.55" />
        <path d="M148 58 L200 34 L252 58" fill="none" stroke="currentColor" strokeWidth="3" opacity="0.45" />
        {/* Floor mist */}
        <path d="M20 132 C90 118 140 138 200 124 C260 110 320 136 380 122" fill="none" stroke="currentColor" strokeWidth="6" opacity="0.12" />
      </svg>
    );
  }
  if (kind === 'market') {
    return (
      <svg className="play-scene-silhouette" viewBox="0 0 400 140" preserveAspectRatio="xMidYMax meet" aria-hidden="true" focusable="false">
        <path d="M16 120 L54 52 H120 L158 120 Z" fill="currentColor" opacity="0.3" />
        <path d="M150 120 L196 40 H280 L326 120 Z" fill="currentColor" opacity="0.38" />
        <path d="M318 120 L348 62 H388 L398 120 Z" fill="currentColor" opacity="0.24" />
        <rect x="40" y="120" width="100" height="14" fill="currentColor" opacity="0.2" />
        <rect x="176" y="120" width="120" height="14" fill="currentColor" opacity="0.22" />
        <circle cx="230" cy="92" r="8" fill="currentColor" opacity="0.5" />
        <path d="M210 100 h40 M218 108 h24" stroke="currentColor" strokeWidth="2" opacity="0.35" />
      </svg>
    );
  }
  if (kind === 'shrine') {
    return (
      <svg className="play-scene-silhouette" viewBox="0 0 400 140" preserveAspectRatio="xMidYMax meet" aria-hidden="true" focusable="false">
        <path d="M28 132 V56 L90 20 L152 56 V132" fill="currentColor" opacity="0.16" />
        <path d="M248 132 V56 L310 20 L372 56 V132" fill="currentColor" opacity="0.16" />
        <rect x="164" y="78" width="72" height="46" rx="3" fill="currentColor" opacity="0.36" />
        <path d="M176 78 L200 44 L224 78" fill="currentColor" opacity="0.45" />
        <circle cx="200" cy="62" r="6" fill="currentColor" opacity="0.6" />
        <path d="M188 92 h24 M194 100 h12" stroke="currentColor" strokeWidth="2" opacity="0.4" />
      </svg>
    );
  }
  if (kind === 'crypt') {
    return (
      <svg className="play-scene-silhouette" viewBox="0 0 400 140" preserveAspectRatio="xMidYMax meet" aria-hidden="true" focusable="false">
        <rect x="24" y="24" width="26" height="108" fill="currentColor" opacity="0.22" />
        <rect x="350" y="24" width="26" height="108" fill="currentColor" opacity="0.22" />
        <path d="M78 132 V44 Q200 6 322 44 V132" fill="currentColor" opacity="0.18" />
        <rect x="162" y="62" width="76" height="70" rx="5" fill="currentColor" opacity="0.4" />
        <circle cx="200" cy="96" r="9" fill="none" stroke="currentColor" strokeWidth="2.4" opacity="0.6" />
        <path d="M200 72 v10 M190 88 h20" stroke="currentColor" strokeWidth="2" opacity="0.35" />
      </svg>
    );
  }
  if (kind === 'bandit') {
    return (
      <svg className="play-scene-silhouette" viewBox="0 0 400 140" preserveAspectRatio="xMidYMax meet" aria-hidden="true" focusable="false">
        <path d="M30 124 L96 36 L162 124 Z" fill="currentColor" opacity="0.32" />
        <path d="M230 124 L300 28 L370 124 Z" fill="currentColor" opacity="0.26" />
        <circle cx="200" cy="108" r="18" fill="currentColor" opacity="0.22" />
        <path d="M200 90 V68" stroke="currentColor" strokeWidth="4" opacity="0.5" />
        <path d="M184 76 H216" stroke="currentColor" strokeWidth="3" opacity="0.35" />
        <path d="M40 128 H360" stroke="currentColor" strokeWidth="4" opacity="0.12" />
      </svg>
    );
  }
  if (kind === 'river') {
    return (
      <svg className="play-scene-silhouette" viewBox="0 0 400 140" preserveAspectRatio="xMidYMax meet" aria-hidden="true" focusable="false">
        <path d="M10 78 C70 52 130 104 200 74 C270 44 330 98 390 70" fill="none" stroke="currentColor" strokeWidth="10" opacity="0.28" />
        <path d="M10 98 C80 74 140 118 210 90 C280 62 340 112 390 88" fill="none" stroke="currentColor" strokeWidth="6" opacity="0.18" />
        <path d="M60 132 L110 48 L160 132" fill="currentColor" opacity="0.16" />
        <path d="M260 132 L310 52 L360 132" fill="currentColor" opacity="0.14" />
      </svg>
    );
  }
  return (
    <svg className="play-scene-silhouette" viewBox="0 0 400 140" preserveAspectRatio="xMidYMax meet" aria-hidden="true" focusable="false">
      <path d="M20 132 V52 L90 18 L160 52 V132" fill="currentColor" opacity="0.18" />
      <path d="M240 132 V52 L310 18 L380 52 V132" fill="currentColor" opacity="0.18" />
      <rect x="160" y="70" width="80" height="52" rx="4" fill="currentColor" opacity="0.34" />
    </svg>
  );
}

/** Location-keyed atmosphere band — SVG place vignette + optional story beat. */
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

  return (
    <div
      className="play-scene-illustration"
      data-testid="play-scene-illustration"
      data-location={location}
      data-location-key={key}
      data-scene-kind={kind}
      role="img"
      aria-label={place}
    >
      <div className="play-scene-illustration-wash" aria-hidden="true" />
      <div className="play-scene-illustration-depth" aria-hidden="true" />
      <SceneSilhouette kind={kind} />
      <div className="play-scene-illustration-vignette" aria-hidden="true" />
      <div className="play-scene-illustration-copy">
        {/* Location already lives in the chrome badge — avoid triple place-name stacking. */}
        {atmosphere ? (
          <p className="play-scene-illustration-atmosphere" data-testid="play-scene-atmosphere">
            {atmosphere}
          </p>
        ) : (
          <p className="play-scene-illustration-caption">{place}</p>
        )}
      </div>
    </div>
  );
}
