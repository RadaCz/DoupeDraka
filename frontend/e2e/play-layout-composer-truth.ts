import { expect } from '@playwright/test';

/** DOM metrics recorded from Playwright journey at Whispering Cellar (CS, fighter). */
export type ComposerGroundTruth = {
  chipCount: number;
  chipsWrap: boolean;
  rowFlexWrap: string;
  scrollerOverflowX: string;
  scrollerOverflowY: string;
  scrollerMaxHeight: string;
  scrollerClientHeight: number;
  scrollerScrollHeight: number;
  scrollerCanScrollVertically: boolean;
  distinctChipRows: number;
  chipWidths: number[];
  chipHeights: number[];
  chipRowTops: number[];
  composerWrapHeight: number;
  composerImmersiveHeight: number;
  illustrationHeight: number;
};

/** Runs in the browser — keep in sync with play-layout.spec.ts evaluate payload. */
export function collectComposerGroundTruthSource(): ComposerGroundTruth {
  const scroller = document.querySelector(
    '.action-composer-immersive .suggested-actions-scroll',
  ) as HTMLElement | null;
  const row = document.querySelector(
    '.action-composer-immersive .suggested-actions-row',
  ) as HTMLElement | null;
  const composerWrap = document.querySelector('.action-composer-wrap') as HTMLElement | null;
  const composerImmersive = document.querySelector('.action-composer-immersive') as HTMLElement | null;
  const buttons = Array.from(
    document.querySelectorAll('.action-composer-immersive .suggested-actions-row button.suggested-chip'),
  ) as HTMLButtonElement[];

  const scrollerStyle = scroller ? getComputedStyle(scroller) : null;
  const rowStyle = row ? getComputedStyle(row) : null;

  const chipRects = buttons.map(b => {
    const r = b.getBoundingClientRect();
    return {
      width: Math.round(r.width),
      height: Math.round(r.height),
      top: Math.round(r.top),
    };
  });

  const rowTops = [...new Set(chipRects.map(c => c.top))].sort((a, b) => a - b);

  return {
    chipCount: buttons.length,
    chipsWrap: rowStyle?.flexWrap === 'wrap' || rowStyle?.flexWrap === 'wrap-reverse',
    rowFlexWrap: rowStyle?.flexWrap ?? '',
    scrollerOverflowX: scrollerStyle?.overflowX ?? '',
    scrollerOverflowY: scrollerStyle?.overflowY ?? '',
    scrollerMaxHeight: scrollerStyle?.maxHeight ?? '',
    scrollerClientHeight: scroller ? Math.round(scroller.clientHeight) : 0,
    scrollerScrollHeight: scroller ? Math.round(scroller.scrollHeight) : 0,
    scrollerCanScrollVertically: scroller ? scroller.scrollHeight > scroller.clientHeight + 1 : false,
    distinctChipRows: rowTops.length,
    chipWidths: chipRects.map(c => c.width),
    chipHeights: chipRects.map(c => c.height),
    chipRowTops: rowTops,
    composerWrapHeight: composerWrap ? Math.round(composerWrap.getBoundingClientRect().height) : 0,
    composerImmersiveHeight: composerImmersive
      ? Math.round(composerImmersive.getBoundingClientRect().height)
      : 0,
    illustrationHeight: Math.round(
      (document.querySelector('[data-testid="play-scene-illustration"]') as HTMLElement | null)
        ?.getBoundingClientRect().height ?? 0,
    ),
  };
}

function expectTwoColumnChipWidths(widths: number[], viewportWidth: number) {
  const expectedHalf = Math.round(viewportWidth * 0.5 - 8);
  const tolerance = 24;
  for (const w of widths) {
    expect(w, `chip width should stay near 2-col flex-basis (~${expectedHalf}px)`).toBeGreaterThanOrEqual(
      expectedHalf - tolerance,
    );
    expect(w).toBeLessThanOrEqual(expectedHalf + tolerance);
  }
}

/**
 * Asserts layout SOT for suggested chips at canonical 320px / 430px widths.
 * Values captured 2026-12-12 via play-layout journey (Whispering Cellar, CS).
 */
export function assertComposerGroundTruth(truth: ComposerGroundTruth, viewportWidth: number) {
  if (viewportWidth !== 320 && viewportWidth !== 430) return;
  if (truth.chipCount <= 1) return;

  expect(truth.chipsWrap, 'multi-chip rows must flex-wrap (2-column)').toBe(true);
  expect(truth.rowFlexWrap).toBe('wrap');

  if (viewportWidth === 320) {
    expect(truth.scrollerOverflowX, 'short narrow: no horizontal chip scroll').toBe('hidden');
    expect(truth.scrollerOverflowY, 'short narrow: internal vertical chip scroll').toBe('auto');
    // ~84px contextual-only; ~52px when pinned explore d6 shares the bottom budget.
    expect(truth.scrollerMaxHeight, 'capped scroller (~2 rows)').toMatch(/^(52|76|84)px$/);
    expect(truth.scrollerClientHeight).toBeGreaterThanOrEqual(50);
    expect(truth.scrollerClientHeight).toBeLessThanOrEqual(84);
    expect(truth.scrollerScrollHeight, 'chip stack taller than scroller viewport').toBeGreaterThanOrEqual(140);
    expect(truth.scrollerCanScrollVertically).toBe(true);
    expectTwoColumnChipWidths(truth.chipWidths, viewportWidth);
    expect(Math.min(...truth.chipHeights), 'wrapped labels may grow chip height').toBeGreaterThanOrEqual(34);
    expect(truth.distinctChipRows).toBeGreaterThanOrEqual(2);
    expect(truth.illustrationHeight, 'short-phone plate floor').toBeGreaterThanOrEqual(100);
    expect(truth.illustrationHeight).toBeLessThanOrEqual(112);
    expect(truth.composerWrapHeight).toBeGreaterThanOrEqual(175);
    expect(truth.composerWrapHeight).toBeLessThanOrEqual(235);
    expect(truth.composerImmersiveHeight).toBe(truth.composerWrapHeight);
  }

  if (viewportWidth === 430) {
    expect(truth.scrollerOverflowX, 'tall narrow: chips grow downward, no side scroll').toBe('visible');
    expect(truth.scrollerOverflowY).toBe('visible');
    expect(truth.scrollerMaxHeight).toBe('none');
    expect(truth.scrollerCanScrollVertically).toBe(false);
    expect(truth.scrollerClientHeight).toBeGreaterThanOrEqual(155);
    expect(truth.scrollerClientHeight).toBeLessThanOrEqual(170);
    expectTwoColumnChipWidths(truth.chipWidths, viewportWidth);
    expect(Math.min(...truth.chipHeights)).toBeGreaterThanOrEqual(44);
    expect(truth.distinctChipRows, '5 chips → 3 wrapped rows at ~50% width').toBe(3);
    expect(truth.illustrationHeight, 'typical ≤430px plate band').toBeGreaterThanOrEqual(175);
    expect(truth.illustrationHeight).toBeLessThanOrEqual(190);
    expect(truth.composerWrapHeight).toBeGreaterThanOrEqual(255);
    expect(truth.composerWrapHeight).toBeLessThanOrEqual(340);
  }
}