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
  | 'default';

/** Painted plates under frontend/public/locations — SVG remains fallback. */
const LOCATION_PLATES: Partial<Record<SceneKind, string>> = {
  cellar: '/locations/whispering-cellar.webp',
};

export function sceneKindFromLocation(location: string): SceneKind {
  const key = location.toLowerCase();
  if (key.includes('cellar') || key.includes('sklep')) return 'cellar';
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
  const kind = sceneKindFromLocation(location || '');
  return LOCATION_PLATES[kind] ?? null;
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

/** Location-keyed atmosphere band — painted plate when shipped, else SVG vignette. */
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
      <div className="play-scene-illustration-copy">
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
