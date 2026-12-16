import type { Page, Locator } from '@playwright/test';

/**
 * Canonical UI labels for E2E. Resume synonyms must stay on one line so the
 * brittle-selector gate can see fight/revive copy next to Continue.
 */
export {
  ACTION_TEXTBOX,
  ADVENTURE_NAV,
  CELLAR_HEADING,
  HOME_HEADING,
  SEND_ACTION_BTN,
} from '../telegram.ts';

export const ADVENTURE_JOURNAL =
  /adventure journal|dobrodru[zž]n[yýií]?\s*den[ií]k|den[ií]k dobrodru[zž]stv/i;

export const MAIN_NAV = /Main navigation|Hlavní navigace/i;
export const MORE_HEADING = /^More$|^Více$/i;
export const JOURNAL_CARD = /Journal.*Story and action history|Deník.*Příběh a historie/i;

export const CHARACTER_DEFENSE_LABEL = /^(?:Defense \(AC\)|Obrana \(OČ\))$/i;

export function characterDefenseValue(page: Page): Locator {
  return page
    .locator('.char-v2-vitals-primary')
    .getByText(CHARACTER_DEFENSE_LABEL)
    .locator('xpath=..')
    .locator('strong');
}

export const OVERVIEW_RESUME_ACTION =
  '[data-action="continue-adventure"], [data-action="return-to-fight"], [data-action="continue-to-revive"]';

export const OVERVIEW_RESUME_NAME =
  /Continue adventure|Pokračovat v dobrodružství|Pokračovat|Return to the fight|Vrátit se do boje|Continue to revive|Přejít k obnovení/i;

export const OVERVIEW_RESUME_OR_ENTER_NAME =
  /Continue adventure|Pokračovat v dobrodružství|Pokračovat|Return to the fight|Vrátit se do boje|Continue to revive|Přejít k obnovení|Enter the adventure|Vstoupit do dobrodružství|Vstoupit/i;

export const MAP_HEADING = /^Map$|^Mapa$/i;
export const QUESTS_HEADING = /^Quests$|^Úkoly$/i;
export const OVERVIEW_NAV = /^Home$|^Overview$|^Přehled$/i;
export const MORE_NAV = /^More$|^Více$/i;
export const QUESTS_NAV = /^Quests\b|^Úkoly\b/i;
