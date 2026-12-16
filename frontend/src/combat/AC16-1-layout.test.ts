import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { describe, expect, it } from 'vitest';

describe('AC16-1 compact combat layout', () => {
  it('keeps four main action columns and 44px touch targets in play.css', () => {
    const css = readFileSync(resolve(__dirname, '../styles/play.css'), 'utf8');
    expect(css).toContain('.combat-action-grid-main');
    expect(css).toMatch(/grid-template-columns:\s*repeat\(4/);
    expect(css).toMatch(/min-height:\s*44px/);
    // The full combat screen owns scrolling so the latest outcome can stay
    // visible above the pinned action deck without a nested story scroller.
    expect(css).toMatch(/\.combat-v2-story\s*\{[^}]*max-height:\s*none;[^}]*overflow:\s*visible;/s);
    expect(css).toMatch(/\.combat-screen\.combat-v2\s*\{[^}]*overflow-y:\s*auto;/s);
    expect(css).toMatch(/@media \(max-width: 430px\)/);
    expect(css).toMatch(/\.combat-hero-strip\s*\{[^}]*grid-template-areas:\s*'identity'\s*'primary'\s*'resources';/s);
    expect(css).toMatch(/\.combat-hero-name\s*\{[^}]*overflow-wrap:\s*anywhere;[^}]*white-space:\s*normal;/s);
    expect(css).toContain('.combat-deck-denial');
  });
});
