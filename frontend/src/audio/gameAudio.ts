import type { CombatStrikeCue } from './combatStrikeCue';

export const GAME_AUDIO_STORAGE_KEY = 'dd_game_audio_enabled';

type AudioCtx = AudioContext;

let audioContext: AudioCtx | null = null;

function getContext(): AudioCtx | null {
  if (typeof window === 'undefined') return null;
  const Ctor = window.AudioContext
    || (window as typeof window & { webkitAudioContext?: typeof AudioContext }).webkitAudioContext;
  if (!Ctor) return null;
  if (!audioContext) audioContext = new Ctor();
  return audioContext;
}

/** Call from a user gesture (chip click, combat button) so mobile WebViews allow playback. */
export function unlockGameAudio(): void {
  const ctx = getContext();
  if (!ctx) return;
  if (ctx.state === 'suspended') void ctx.resume();
}

export function readGameAudioEnabled(): boolean {
  if (typeof window === 'undefined') return false;
  if (window.matchMedia?.('(prefers-reduced-motion: reduce)').matches) return false;
  try {
    const stored = localStorage.getItem(GAME_AUDIO_STORAGE_KEY);
    if (stored === 'off') return false;
    if (stored === 'on') return true;
  } catch {
    return false;
  }
  return true;
}

export function writeGameAudioEnabled(enabled: boolean): void {
  if (typeof window === 'undefined') return;
  try {
    localStorage.setItem(GAME_AUDIO_STORAGE_KEY, enabled ? 'on' : 'off');
  } catch {
    /* ignore quota / private mode */
  }
}

function playIfEnabled(fn: (ctx: AudioCtx, t0: number) => void): void {
  if (!readGameAudioEnabled()) return;
  const ctx = getContext();
  if (!ctx) return;
  if (ctx.state === 'suspended') return;
  const t0 = ctx.currentTime;
  try {
    fn(ctx, t0);
  } catch {
    /* synthesis unsupported or interrupted */
  }
}

function noiseBurst(ctx: AudioCtx, t0: number, duration: number, gainPeak: number) {
  const bufferSize = Math.max(1, Math.floor(ctx.sampleRate * duration));
  const buffer = ctx.createBuffer(1, bufferSize, ctx.sampleRate);
  const data = buffer.getChannelData(0);
  for (let i = 0; i < bufferSize; i += 1) {
    data[i] = (Math.random() * 2 - 1) * (1 - i / bufferSize);
  }
  const source = ctx.createBufferSource();
  source.buffer = buffer;
  const filter = ctx.createBiquadFilter();
  filter.type = 'bandpass';
  filter.frequency.value = 900;
  const gain = ctx.createGain();
  gain.gain.setValueAtTime(gainPeak, t0);
  gain.gain.exponentialRampToValueAtTime(0.001, t0 + duration);
  source.connect(filter);
  filter.connect(gain);
  gain.connect(ctx.destination);
  source.start(t0);
  source.stop(t0 + duration + 0.02);
}

function tone(
  ctx: AudioCtx,
  t0: number,
  freq: number,
  duration: number,
  gainPeak: number,
  type: OscillatorType = 'sine',
) {
  const osc = ctx.createOscillator();
  osc.type = type;
  osc.frequency.setValueAtTime(freq, t0);
  const gain = ctx.createGain();
  gain.gain.setValueAtTime(gainPeak, t0);
  gain.gain.exponentialRampToValueAtTime(0.001, t0 + duration);
  osc.connect(gain);
  gain.connect(ctx.destination);
  osc.start(t0);
  osc.stop(t0 + duration + 0.02);
}

export function playExploreDiceRoll(): void {
  unlockGameAudio();
  playIfEnabled((ctx, t0) => {
    noiseBurst(ctx, t0, 0.07, 0.045);
    noiseBurst(ctx, t0 + 0.05, 0.06, 0.035);
  });
}

export function playExploreDiceLand(): void {
  playIfEnabled((ctx, t0) => {
    tone(ctx, t0, 220, 0.09, 0.07, 'triangle');
    tone(ctx, t0 + 0.02, 440, 0.06, 0.04, 'sine');
  });
}

export function playCombatAttackSwing(): void {
  unlockGameAudio();
  playIfEnabled((ctx, t0) => {
    const osc = ctx.createOscillator();
    osc.type = 'sawtooth';
    osc.frequency.setValueAtTime(180, t0);
    osc.frequency.exponentialRampToValueAtTime(90, t0 + 0.12);
    const gain = ctx.createGain();
    gain.gain.setValueAtTime(0.0001, t0);
    gain.gain.linearRampToValueAtTime(0.035, t0 + 0.02);
    gain.gain.exponentialRampToValueAtTime(0.001, t0 + 0.14);
    const filter = ctx.createBiquadFilter();
    filter.type = 'lowpass';
    filter.frequency.value = 1200;
    osc.connect(filter);
    filter.connect(gain);
    gain.connect(ctx.destination);
    osc.start(t0);
    osc.stop(t0 + 0.16);
  });
}

export function playCombatStrikeCue(cue: CombatStrikeCue): void {
  playIfEnabled((ctx, t0) => {
    if (cue === 'miss') {
      noiseBurst(ctx, t0, 0.08, 0.025);
      return;
    }
    tone(ctx, t0, cue === 'crit' ? 520 : 380, 0.07, 0.06, 'square');
    tone(ctx, t0 + 0.04, cue === 'crit' ? 780 : 520, 0.08, 0.045, 'triangle');
    if (cue === 'crit') tone(ctx, t0 + 0.08, 1040, 0.1, 0.035, 'sine');
  });
}

/** Test hook — release suspended context between Vitest cases. */
export function __resetGameAudioForTests(): void {
  if (audioContext) {
    void audioContext.close();
    audioContext = null;
  }
}