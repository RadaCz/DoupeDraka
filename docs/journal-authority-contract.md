# Journal authority contract (ARCH-1.1)

**Authority:** Persisted journal rows from the engine/API (`JournalEvent` in DB + `/character` payload).  
**Non-authority:** Optimistic client rows (`id < 0`), in-flight SSE fragments, and narrator-only text that is not yet persisted.

## Rules

1. **Source of truth** — After an action resolves, the server row (`id ≥ 0`) is canonical for `action`, `result`, and `resolution` (structured beats). The UI may **merge** optimistic state until the server row arrives; it must not **replace** server data with weaker copies.

2. **Structured beats** — When `resolution.beats` is non-empty, the event is player-visible even if `result` is still empty (streaming lag). Visibility: `isPlayerVisibleJournalEvent` in `frontend/src/journal/chronicle.ts`.

3. **Refresh merge** — On journal reload after SSE reconnect or character refresh, `mergeJournalAfterRefresh` in `frontend/src/journalFormat.ts`:
   - Dedupes by `id` and action+result fingerprint.
   - For the single optimistic pending row matching `action`, if the server row lacks `resolution.beats` but pending has beats, **keep pending’s `resolution`** on the server row.
   - Drops pending when the server already returned the same turn (matching `action` and non-empty `result`, or duplicate fingerprint).

4. **Forbidden** — Dropping `resolution` because `result` text arrived first; duplicating the same beat after refresh; mutating HP/XP/flags in the client based on journal text (engine only).

5. **Stream pending row** — `patchPendingJournalEvent` in `frontend/src/journalFormat.ts` updates optimistic `result` during SSE without clearing `resolution.beats`.

6. **Play UI read path (ARCH-1.3)** — Overview and combat fold summaries use `storySnippetFromJournalEvent`, `narrationProseFromJournalEvent`, and `chipsFromResolution` / `JournalResultBody` + `blocksFromResolution`. Combat moment chips do **not** regex-parse journal `result` for mechanical proof when structured beats are absent.

7. **Regression** — Vitest: `frontend/src/journal/chronicle.test.ts`, `frontend/src/journalFormat.test.ts`, `frontend/src/journal/journalPresentation.test.ts`, `frontend/src/combat/combatChronicle.test.ts`. E2E must not weaken assertions; Bell Chorus / Warden paths are covered under Assembly 1 after ARCH-1.3 + ARCH-1.2 parity land.

## Related

- [`GAMEPLAY_CONTRACTS_V1.md`](GAMEPLAY_CONTRACTS_V1.md) — sprint registry (add row when ARCH-1.2 closes engine parity).
- [`MERGED_WORK_QUEUE.md`](MERGED_WORK_QUEUE.md) — ARCH-1.2 / 1.3 sequencing.