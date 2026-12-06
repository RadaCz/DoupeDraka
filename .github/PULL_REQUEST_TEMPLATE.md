## Summary

<!-- What player-facing or engineering problem does this change solve? -->

## Blast radius

Does this new thing break or interact with anything already shipping?

- [ ] Inventory / equip / sell paths
- [ ] Spells / casting / combat action deck
- [ ] Class identity / MVP four-class defaults
- [ ] Telemetry / onboarding funnel
- [ ] Rate limits / billing / Open Intent (if touching API, economy, or free-text actions)

Call out any unexpected coupling or “tests without API parity” risk.

## Rate-limit / API slice (if adding or changing HTTP routes)

- [ ] Same PR: SlowAPI `@limiter.limit` **and** entry in `app/rate_limit_policy.py`
- [ ] Same PR: contract coverage in `tests/test_api_rate_limits.py` (gate: `tests/test_rate_limit_route_gate.py`)
- [ ] Or: intentional narrow allowlist update with reason — not a silent ship

## Test plan

- [ ] Relevant pytest / Vitest / Playwright exercised for the slice
- [ ] CI green on this SHA before merge
