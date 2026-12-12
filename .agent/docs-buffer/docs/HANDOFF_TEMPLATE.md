# Worker context handoff (mandatory)

Structured handoff between **parent coordinators**, **Task subagents** (`nightly-game-dev`, `explore`, `generalPurpose`, …), and **sequential / retained-context** runs on the agent host. Complements [`docs/NIGHTLY_DEVELOPMENT_STATE.md`](NIGHTLY_DEVELOPMENT_STATE.md) (tip, CI, queue snapshot) and skill [#7 Context preservation](agent-skills/context-preservation.md).

## Scope (who must emit)

| Actor | When | Surface |
|--------|------|---------|
| **Parent / coordinator / voice root session** | After each **completed task or handoff**; before ending any turn where **substantive** work ran or **context is at risk** (long idle, session switch, owner pause) | Final chat message in the **root** Grok Build / Cursor Agent conversation — not only when spawning `Task` |
| **Grok Build Player experience development coordinator** | Same as parent row — this is the default coordinator on voice for D-DoupeDraka (`agent/nightly-development`) | Seven-section block **demonstrates compliance**; next call/session inherits structured context, not chat tail alone |
| **Task subagents** (`nightly-game-dev`, `explore`, …) | Before finishing delegated work | Final message to parent; parent merges into coordinator handoff when needed |
| **Inline workers** (no Task) | End of slice / run | Final chat message |

**Hard requirement:** Every actor in the table **must** emit the block below **as the last substantive content** before ending that run or coordinator turn (after gates, before exit). Parent coordinators must **read** the prior worker’s block before spawning the next Task or continuing inline. When STATE or session notes need persistence, deposit a copy under **`.agent/docs-buffer/`** per [CI foundation §11](CI_AND_QUEUE_FOUNDATION.md) — handoff block still belongs in chat for the next session start.

---

## Copy-paste template (exact seven sections)

Use these **exact** `###` headings (wording fixed for grep and host tooling):

```markdown
### Assumptions made
- …

### What was tried and rejected
- …

### What was decided
- …

### Why
- For each decision above: reasoning, constraints considered (gates, GDD, stability/queue), alternatives rejected — so the next worker inherits **judgment**, not only outcomes.

### What is done (with commit SHAs)
- `abcdef1` — one-line summary (local proof: cmd exit 0, or CI run # + head_sha when claimed green)
- …

### What is open / blocked
- …

### Single next step recommended
One imperative sentence aligned with [`docs/EXECUTION_SEQUENCE.md`](EXECUTION_SEQUENCE.md) (not a list).
```

### Section rules

| Section | Content |
|--------|---------|
| **Assumptions made** | Facts the worker treated as settled without re-verifying (queue authority: EXECUTION_SEQUENCE vs STATE, buffer vs tip landing, single-writer, owner overrides on CI claims, stability-gate edit class, prior handoff claims). State `none` explicitly if everything was re-read from tip/CI. |
| **What was tried and rejected** | Dead-end fixes, abandoned forks, and approaches ruled out **with brief why** — so the next worker does not repeat the same loop. State `none` if no blind alleys this run. |
| **What was decided** | Product/process forks, repair strategy (revert vs fix-forward), owner overrides, deferrals — not implementation noise. |
| **Why** | **Judgment inheritance:** tie each material decision to *why* (evidence, HALT gate, queue order, blast radius, owner directive). Not a repeat of “done” — explain tradeoffs so the next agent does not re-litigate without new facts. |
| **What is done** | Landed commits (**short SHA**), local verification commands + exit codes; CI claims only with run # + `head_sha` + success. |
| **What is open / blocked** | Unfinished slice, HALT gates, auth/secrets, single-writer conflict, repair budget exhausted (max 2/class). |
| **Single next step recommended** | Exactly **one** next action for the next agent (queue row id or EXECUTION_SEQUENCE pointer). |

### Where to put the block

| Actor | Primary surface | Also |
|--------|-----------------|------|
| Task subagent | Final chat message to parent | — |
| `nightly-game-dev` (inline / Task) | Final chat message | Buffer STATE snapshot edits per [CI foundation §11](CI_AND_QUEUE_FOUNDATION.md) — do not tip-chase |
| Parent coordinator (root / voice session) | **Every** substantive turn end — not only orchestration pause | Paste into next Task `prompt` under `## Prior worker handoff`; buffer mirror when §11 applies |
| Sequential / same-thread worker | Final message each slice | Parent or daemon operator copies into the following turn |

Do **not** rely on chat memory alone; the next worker’s startup read remains STATE + GDD + this block from the parent prompt or latest sibling transcript.

---

## Host daemon (agent-host-daemon)

**Repo:** `D:\DoupeDraka`. **Session id (example):** `107415c0-4861-4449-bf39-af15d970e1fd` (Player experience / D-DoupeDraka).

| Item | Location |
|------|-----------|
| Per-conversation exec config | SQLite `C:\Users\Rada\.grok\agent-host-daemon\data.sqlite`, table `ItemTable`, key `agentHostDaemon:execConfig:{conversationId}` |
| Example fields | `workspacePaths`, `projectDir`, `interactionPolicy` (numeric), `requestContextCache` |
| Project pointer (handoff SOT) | `C:\Users\Rada\.grok\agent-host-daemon\projects\D-DoupeDraka\worker-handoff-pointer.json` |

**Sequential single-worker mode (owner intent):** There is **no** Doupě Draka repo key that disables Task spawning. Concurrency is controlled by:

1. **Cursor chat mode** — Agent vs Multitask in the UI (`glass-mode-agent` vs `glass-mode-multitask` in molten usage); parent should stay in **Agent** mode for one retained context when not delegating.
2. **Coordinator discipline** — avoid parallel `Task` on `agent/nightly-development` (STATE single-writer); prefer **inline** or **`resume`** on the same subagent when sequential context is required.
3. **`interactionPolicy`** in `agentHostDaemon:execConfig:*` — harness-owned enum; **do not** edit `data.sqlite` without owner/daemon docs. When values are documented, align with sequential policy and still require this handoff block on every worker completion.

**Daemon handoff pointer updated:** `worker-handoff-pointer.json` under the project folder references this file and the seven required headings (host-only, not game code).

**Parallel specialists:** Same seven-section block — one block per worker; parent merges conflicts (reconcile **Assumptions**, **What was tried and rejected**, and **Why**) into coordinator handoff before the next spawn.

---

## Related docs

- [`AGENT_CONTRACT.md`](../AGENT_CONTRACT.md) — startup prior handoff; skill #7  
- [`.cursor/rules/context-preservation.mdc`](../.cursor/rules/context-preservation.mdc)  
- [`.cursor/rules/coordinator-handoff.mdc`](../.cursor/rules/coordinator-handoff.mdc) — parent / voice root capstone  
- [`.cursor/rules/coordinator-workflow.mdc`](../.cursor/rules/coordinator-workflow.mdc) — spawn vs inline  
- [`.cursor/rules/task-spawn-require-prompt.mdc`](../.cursor/rules/task-spawn-require-prompt.mdc)  
- [`.cursor/agents/nightly-game-dev.md`](../.cursor/agents/nightly-game-dev.md)  