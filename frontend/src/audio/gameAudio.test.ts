import { afterEach, describe, expect, it, vi } from 'vitest';
import {
  GAME_AUDIO_STORAGE_KEY,
  __resetGameAudioForTests,
  playExploreDiceRoll,
  readGameAudioEnabled,
  writeGameAudioEnabled,
} from './gameAudio';

describe('gameAudio preferences', () => {
  afterEach(() => {
    localStorage.removeItem(GAME_AUDIO_STORAGE_KEY);
    __resetGameAudioForTests();
    vi.restoreAllMocks();
  });

  it('defaults to enabled when motion is not reduced', () => {
    vi.stubGlobal('matchMedia', vi.fn(() => ({ matches: false })));
    expect(readGameAudioEnabled()).toBe(true);
  });

  it('respects reduced motion and explicit off', () => {
    vi.stubGlobal('matchMedia', vi.fn(() => ({ matches: true })));
    expect(readGameAudioEnabled()).toBe(false);
    vi.stubGlobal('matchMedia', vi.fn(() => ({ matches: false })));
    writeGameAudioEnabled(false);
    expect(readGameAudioEnabled()).toBe(false);
  });

  it('does not throw when Web Audio is missing', () => {
    vi.stubGlobal('matchMedia', vi.fn(() => ({ matches: false })));
    const prev = window.AudioContext;
    // @ts-expect-error test stub
    delete window.AudioContext;
    expect(() => playExploreDiceRoll()).not.toThrow();
    window.AudioContext = prev;
  });
});