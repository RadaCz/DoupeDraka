# Flush-ready — invite-gate machine prep on tip after push

**Prior tip:** `424e8368` — CI **50104785297**  
**New commits:** `76955913` (EN Market depth **25**), `6d442b17` (health `git_sha` + verify script + playtest doc contracts)

## On flush (STATE Snapshot only — pair with code)

- Last push tip → after push SHA
- Item **29** machine prep: `GET /health` exposes `git_sha` (`RAILWAY_GIT_COMMIT_SHA` / `DEPLOY_GIT_SHA`); owner runs `python tools/verify_railway_invite_sha.py --base-url … --expected <green main tip>`
- **27–30** remain **QUEUED** (human); **ne** Railway runtime SHA / WebView PASS
- EXECUTION_SEQUENCE §4 → see `.agent/docs-buffer/EXECUTION_SEQUENCE.md.row18-machine-merged6-7.md`