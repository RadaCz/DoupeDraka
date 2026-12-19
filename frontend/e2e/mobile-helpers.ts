import type { Locator, Page } from '@playwright/test';
import { expect } from '@playwright/test';

/** Approximate software keyboard shrinking the visual viewport on mobile WebViews. */
export const MOBILE_KEYBOARD_VIEWPORT_RATIO = 0.52;

export async function simulateMobileKeyboard(page: Page) {
  const size = page.viewportSize();
  if (!size) return;
  await page.setViewportSize({
    width: size.width,
    height: Math.max(320, Math.round(size.height * MOBILE_KEYBOARD_VIEWPORT_RATIO)),
  });
}

export async function assertLocatorInPageViewport(locator: Locator) {
  await expect(locator).toBeVisible();
  const box = await locator.boundingBox();
  const viewport = locator.page().viewportSize();
  expect(box).toBeTruthy();
  expect(viewport).toBeTruthy();
  expect(box!.y).toBeGreaterThanOrEqual(-1);
  expect(box!.x).toBeGreaterThanOrEqual(-1);
  expect(box!.y + box!.height).toBeLessThanOrEqual(viewport!.height + 2);
  expect(box!.x + box!.width).toBeLessThanOrEqual(viewport!.width + 2);
}

export async function assertComposerAboveBottomNav(page: Page) {
  await expect.poll(async () => page.evaluate(() => {
    const nav = document.querySelector('.bottom-nav');
    const composer = document.querySelector('.action-composer-text-first');
    const input = document.getElementById('adventure-action-input');
    const send = document.querySelector('.composer-send');
    if (!nav || !composer || !input || !send) return false;
    const navTop = nav.getBoundingClientRect().top;
    const composerBottom = composer.getBoundingClientRect().bottom;
    const inputBottom = input.getBoundingClientRect().bottom;
    const sendBottom = send.getBoundingClientRect().bottom;
    return input.getBoundingClientRect().top >= -1
      && send.getBoundingClientRect().top >= -1
      && composerBottom <= navTop + 2
      && inputBottom <= navTop + 2
      && sendBottom <= navTop + 2
      && Math.max(inputBottom, sendBottom) <= window.innerHeight + 1;
  })).toBe(true);
}

export async function assertNoHorizontalOverflow(page: Page) {
  const overflow = await page.evaluate(() => {
    const root = document.documentElement;
    return root.scrollWidth > root.clientWidth + 2;
  });
  expect(overflow).toBe(false);
}

export async function assertBottomNavVisible(page: Page) {
  const nav = page.getByRole('navigation', { name: /main navigation|hlavní navigace/i });
  await expect(nav).toBeVisible();
  const box = await nav.boundingBox();
  const viewport = page.viewportSize();
  expect(box).toBeTruthy();
  expect(viewport).toBeTruthy();
  expect(box!.height).toBeGreaterThanOrEqual(44);
  expect(box!.width).toBeLessThanOrEqual(viewport!.width + 2);
  expect(box!.x).toBeGreaterThanOrEqual(-1);
  // Fixed bottom nav: lower edge should align with the viewport, not the document scroll height.
  const bottomGap = viewport!.height - (box!.y + box!.height);
  expect(bottomGap, 'bottom nav must not start below the fold').toBeGreaterThanOrEqual(-1);
  expect(bottomGap, `bottom nav should stick to viewport bottom (gap=${bottomGap})`).toBeLessThanOrEqual(4);
  for (const button of await nav.getByRole('button').all()) {
    await expect(button).toBeInViewport({ ratio: 0.99 });
    expect(await button.evaluate(el => {
      const rect = el.getBoundingClientRect();
      return el.contains(document.elementFromPoint(rect.x + rect.width / 2, rect.y + rect.height / 2));
    })).toBe(true);
  }
}

/**
 * Mobile play (≤430px) scrolls in `.play-chapter-main`; latest beat may sit below illustration +
 * Earlier-story fold. Align the newest narration into the chapter scrollport before viewport asserts.
 */
export async function scrollLatestPlayNarrationIntoView(page: Page) {
  const prose = page.locator('.play-chapter-main')
    .locator('.journal-beat:last-child .journal-narration :scope > p, .journal-beat:last-child .journal-narration')
    .last();
  if (await prose.count()) {
    await scrollPlayFeedProseIntoViewport(prose, 0.97);
    return;
  }
  await page.locator('.play-chapter-main').evaluate((main) => {
    if (!(main instanceof HTMLElement)) return;
    const narration = main.querySelector('.journal-beat:last-child .journal-narration');
    if (!(narration instanceof HTMLElement)) return;
    const target = narration.querySelector(':scope > p') ?? narration;
    if (!(target instanceof HTMLElement)) return;
    const mainRect = main.getBoundingClientRect();
    const box = target.getBoundingClientRect();
    const targetMid = box.top + box.height / 2;
    const mainMid = mainRect.top + mainRect.height / 2;
    main.scrollTop += targetMid - mainMid;
    const maxScroll = main.scrollHeight - main.clientHeight;
    if (main.scrollTop > maxScroll) main.scrollTop = maxScroll;
    if (main.scrollTop < 0) main.scrollTop = 0;
  });
}

/**
 * Mobile chapter-one: scroll `.play-chapter-main` until prose meets Playwright viewport ratio
 * (Earlier-story fold + peek chrome clip the beat unless the chapter scroller moves).
 */
export async function scrollPlayFeedProseIntoViewport(locator: Locator, minRatio = 0.97) {
  await expect.poll(async () => {
    try {
      await expect(locator).toBeInViewport({ ratio: minRatio, timeout: 300 });
      return minRatio;
    } catch {
      // Fall through to chapter-main scroll nudge.
    }
    return locator.evaluate((el, min) => {
    const viewportRatio = (node: Element) => {
      const r = node.getBoundingClientRect();
      const vw = window.innerWidth;
      const vh = window.innerHeight;
      const ix = Math.max(0, Math.min(r.right, vw) - Math.max(r.left, 0));
      const iy = Math.max(0, Math.min(r.bottom, vh) - Math.max(r.top, 0));
      const area = r.width * r.height;
      return area > 0 ? (ix * iy) / area : 0;
    };
    const main = document.querySelector(
      '.adventure-screen.play-chapter-one-layout .play-chapter-main, .play-chapter-main',
    );
    const target = el instanceof HTMLElement ? el : null;
    if (!target) return 0;
    const margin = 12;
    for (let guard = 0; guard < 16; guard += 1) {
      const ratio = viewportRatio(target);
      if (ratio >= min) return ratio;
      if (main instanceof HTMLElement && main.scrollHeight > main.clientHeight + 2) {
        const r = target.getBoundingClientRect();
        if (r.top < margin) main.scrollTop += r.top - margin;
        else if (r.bottom > window.innerHeight - margin) main.scrollTop += r.bottom - (window.innerHeight - margin);
        else if (r.top > margin + 8) main.scrollTop += r.top - (margin + 8);
        const maxScroll = main.scrollHeight - main.clientHeight;
        if (main.scrollTop > maxScroll) main.scrollTop = maxScroll;
        if (main.scrollTop < 0) main.scrollTop = 0;
        continue;
      }
      target.scrollIntoView({ block: 'center', inline: 'nearest' });
    }
    return viewportRatio(target);
  }, minRatio);
  }, {
    message: `prose should reach viewport ratio ≥ ${minRatio} inside mobile play scrollport`,
    timeout: 15_000,
  }).toBeGreaterThanOrEqual(minRatio);
}

/** Chapter One layout: objective in top bar (FRONTEND_LAYOUT_SPEC §4.1) or legacy scene objective region. */
export async function expectPlayCurrentObjectiveVisible(page: Page) {
  const topQuest = page.getByTestId('play-top-quest');
  const sceneObjective = page
    .getByTestId('adventure-scene-context')
    .getByRole('region', { name: /CURRENT OBJECTIVE|AKTUÁLNÍ CÍL/i });
  await expect(topQuest.or(sceneObjective).first()).toBeVisible({ timeout: 20_000 });
}

export async function assertPlayStoryFillsMiddle(page: Page) {
  await expect.poll(async () => page.evaluate(() => {
    const chapterOne = document.querySelector('.play-chapter-one-layout');
    const illustration = document.querySelector('[data-testid="play-scene-illustration"]');
    const story = document.querySelector('.game-play-story');
    const bar = document.querySelector('.play-adventure-top-bar')
      || document.querySelector('.play-immersive-bar');
    const scene = document.querySelector('[data-testid="adventure-scene-context"]');
    const composer = document.querySelector('.action-composer-wrap');
    const nav = document.querySelector('.bottom-nav');
    if (!composer || !nav) return false;
    const composerBox = composer.getBoundingClientRect();
    if (chapterOne && illustration) {
      const art = illustration.getBoundingClientRect();
      return art.height >= 100 && art.bottom <= composerBox.top + 8;
    }
    // Scene-dominant composition: illustration owns the middle beat (not a starved journal floor).
    if (illustration) {
      const art = illustration.getBoundingClientRect();
      const peek = story?.getBoundingClientRect();
      const artDominant = art.height >= 100;
      const peekModest = !peek
        || peek.height <= 4
        || peek.height <= Math.max(120, art.height * 0.95);
      const artAboveComposer = art.bottom <= composerBox.top + 4;
      const peekAboveComposer = !peek || peek.bottom <= composerBox.top + 4;
      return artDominant && peekModest && artAboveComposer && peekAboveComposer;
    }
    if (!story) return false;
    const upper = scene || bar || document.querySelector('.play-adventure-top-bar');
    if (!upper) return false;
    const upperBox = upper.getBoundingClientRect();
    const storyBox = story.getBoundingClientRect();
    const gapAbove = storyBox.top - upperBox.bottom;
    const gapBelow = composerBox.top - storyBox.bottom;
    return storyBox.height >= 80 && gapAbove >= -2 && gapBelow >= -4 && storyBox.bottom <= composerBox.top + 2;
  })).toBe(true);
}

const MOBILE_PLAY_WIDTHS = [320, 375, 430] as const;

/**
 * Pending-turn retry must not be covered by the decorative scene illustration hit-box (320–430px).
 * Passes when the plate uses pointer-events: none and is not above the control in the hit stack.
 */
export async function assertRetryControlReceivesPointer(page: Page, control: Locator) {
  const width = page.viewportSize()?.width ?? 390;
  expect(
    width,
    'assertRetryControlReceivesPointer expects a mobile play viewport (320–430px)',
  ).toBeGreaterThanOrEqual(320);
  expect(width).toBeLessThanOrEqual(430);

  await expect(control).toBeVisible();
  await expect.poll(async () => control.evaluate((btn) => {
    const rect = btn.getBoundingClientRect();
    if (rect.width < 4 || rect.height < 4) {
      return 'control has no hit area';
    }
    const illustration = document.querySelector('[data-testid="play-scene-illustration"]') as HTMLElement | null;
    if (illustration) {
      const pe = getComputedStyle(illustration).pointerEvents;
      if (pe !== 'none') {
        return `play-scene-illustration pointer-events=${pe} (expected none)`;
      }
    }
    const x = rect.left + rect.width / 2;
    const y = rect.top + rect.height / 2;
    const stack = document.elementsFromPoint(x, y);
    if (stack.length === 0) return 'elementsFromPoint returned empty stack';
    let btnIndex = -1;
    let illIndex = -1;
    stack.forEach((el, index) => {
      if (btn.contains(el)) btnIndex = index;
      if (illustration && (el === illustration || illustration.contains(el))) illIndex = index;
    });
    if (illIndex >= 0 && btnIndex >= 0 && illIndex < btnIndex) {
      return 'play-scene-illustration intercepts pointer events';
    }
    return 'ok';
  }), {
    message: 'retry control must not sit under the scene illustration hit-box',
    timeout: 15_000,
  }).toBe('ok');
}

/** Assert retry hit-test on standard Chapter One mobile widths (320, 375, 430). */
export async function assertRetryControlReceivesPointerOnMobileWidths(
  page: Page,
  control: Locator,
) {
  const height = page.viewportSize()?.height ?? 760;
  for (const w of MOBILE_PLAY_WIDTHS) {
    await page.setViewportSize({ width: w, height });
    await assertRetryControlReceivesPointer(page, control);
  }
}

export async function assertJournalScrolledToLatest(page: Page) {
  await expect.poll(async () => page.evaluate(() => {
    const journal = document.querySelector('.journal-scene');
    const beats = journal?.querySelectorAll('.journal-beat');
    const last = beats?.[beats.length - 1] as HTMLElement | undefined;
    if (!journal || !last || beats!.length === 0) return false;
    const journalRect = journal.getBoundingClientRect();
    const lastRect = last.getBoundingClientRect();
    const pinnedToBottom = journal.scrollTop + journal.clientHeight >= journal.scrollHeight - 24;
    const lastVisible = lastRect.bottom <= journalRect.bottom + 8
      && lastRect.top >= journalRect.top - 24;
    return pinnedToBottom || lastVisible;
  })).toBe(true);
}
