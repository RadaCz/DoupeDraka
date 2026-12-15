import { expect } from '@playwright/test';

/** DOM metrics recorded from Playwright journey at Whispering Cellar (CS, fighter). */
export type ComposerGroundTruth = {
  chipCount: number;
  prominent: string[];
  labelsFit: boolean;
  canTapAll: boolean;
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
    prominent: buttons.filter(b => !b.classList.contains('suggested-chip-secondary'))
      .map(b => b.dataset.interactionId ?? ''),
    labelsFit: buttons.every(b => b.scrollWidth <= b.clientWidth + 1 && b.scrollHeight <= b.clientHeight + 1),
    canTapAll: buttons.every(button => {
      const rect = button.getBoundingClientRect();
      return button.contains(document.elementFromPoint(rect.x + rect.width / 2, rect.y + rect.height / 2));
    }),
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

/** Fighter's opening scene. Three decisions, both routes and no masked controls. */
export function assertComposerGroundTruth(truth: ComposerGroundTruth, viewportWidth: number) {
  expect(truth.chipCount).toBe(5);
  expect(truth.prominent.sort()).toEqual(['cellar.inspect_panel', 'cellar.panel_dex', 'cellar.panel_force']);
  expect(truth.chipsWrap).toBe(true);
  expect(truth.distinctChipRows).toBe(2);
  expect(truth.scrollerOverflowX).toBe('hidden');
  expect(truth.scrollerOverflowY).toBe('auto');
  expect(truth.scrollerCanScrollVertically).toBe(false);
  expect(truth.labelsFit).toBe(true);
  expect(truth.canTapAll).toBe(true);
  expect(Math.min(...truth.chipHeights)).toBeGreaterThanOrEqual(44);
  expect(truth.composerImmersiveHeight).toBe(truth.composerWrapHeight);
  expect(truth.composerWrapHeight).toBeLessThanOrEqual(185);
  for (const [index, width] of truth.chipWidths.entries()) {
    const columns = index < 3 ? 3 : 2;
    expect(Math.abs(width - (viewportWidth - 16 - (columns - 1) * 4) / columns)).toBeLessThanOrEqual(3);
  }
  if (viewportWidth === 320) {
    expect(truth.illustrationHeight).toBeGreaterThanOrEqual(100);
    expect(truth.illustrationHeight).toBeLessThanOrEqual(112);
  }
  if (viewportWidth === 430) {
    expect(truth.illustrationHeight).toBeGreaterThanOrEqual(250);
    expect(truth.illustrationHeight).toBeLessThanOrEqual(280);
  }
}
