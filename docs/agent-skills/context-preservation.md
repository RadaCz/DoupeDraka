# Skill: Context preservation (session handoff)

**Mandatory** at end of every agent session (or before long idle), and when **single-writer** may hand off.

## Write / update

1. **`docs/NIGHTLY_DEVELOPMENT_STATE.md`** — snapshot table at minimum (truthful content):
   - **Branch tip** SHA (short) + what it contains
   - **CI** — last run # attempted, conclusion, failed job names if red
   - **Last verified green** — unchanged unless CI proved green on that SHA
   - **Next product work** — queue item + blocker (e.g. “exact-SHA green”)
2. **Landing on branch** — [`CI_AND_QUEUE_FOUNDATION.md`](../CI_AND_QUEUE_FOUNDATION.md) §11: daytime edits → **`.agent/docs-buffer/`** mirror; **no** commit solely for tip/CI line sync; flush or **`docs-rules:` second** after a code slice.
3. **Optional short block** at bottom of STATE or in chat:

```markdown
### Session handoff (YYYY-MM-DD)
**Decisions:** …
**Open threads:** …
**CI minutes (session):** N pushes, runs #…
**Next actions:** …
```

## Must capture

- Owner overrides (pause UI, do not amend SHA X)
- Diagnoses without log paste (job, phase, error class)
- Commits landed this session (SHA + one line)
- What was **not** done and why (blocked on auth, two repair limit)

## Cross-session continuity

New agents: **read STATE + `AGENTS.md` Operating contract + full [`README.md`](README.md) skill index** before coding. Do not rely on chat memory alone.