import { useI18n } from '../i18n';
import { displayLocation } from '../i18n/gameDisplay';

/** Location-keyed CSS atmosphere band — no stock art, no text baked into images. */
export function PlaySceneIllustration({
  location,
}: {
  location: string;
}) {
  const { locale } = useI18n();
  const place = displayLocation(location || 'The Whispering Cellar', locale);
  const key = (location || 'unknown').toLowerCase();

  return (
    <div
      className="play-scene-illustration"
      data-testid="play-scene-illustration"
      data-location={location}
      data-location-key={key}
      role="img"
      aria-label={place}
    >
      <div className="play-scene-illustration-wash" aria-hidden="true" />
      <svg
        className="play-scene-illustration-seal"
        viewBox="0 0 120 120"
        aria-hidden="true"
        focusable="false"
      >
        <circle cx="60" cy="60" r="46" fill="none" stroke="currentColor" strokeWidth="1.5" opacity="0.55" />
        <circle cx="60" cy="60" r="34" fill="none" stroke="currentColor" strokeWidth="1" opacity="0.35" />
        <path
          d="M60 28c8 10 18 16 26 18-10 4-18 14-22 26-4-12-12-22-22-26 8-2 18-8 18-18Zm0 64c-6-8-14-12-20-14 8-2 14-10 16-18 2 8 8 16 16 18-6 2-14 6-12 14Z"
          fill="currentColor"
          opacity="0.45"
        />
      </svg>
      <div className="play-scene-illustration-vignette" aria-hidden="true" />
    </div>
  );
}
