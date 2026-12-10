# 05 — Quality, documentation and submission

## 1. Quality gates (all must pass)
- [x] Backend: run each of these and get them all passing:
  - `uv lock --check`
  - `uv run ruff check`
  - `uv run ruff format --check`
  - `uv run mypy`
  - `uv run pytest --cov` (90% or more, branch coverage)
- [x] Frontend: `npm run lint && npm run typecheck && npm run test:coverage && npm run build` all pass.
- [x] Security: `uv run pip-audit`, `npm audit --audit-level=high` and gitleaks all come back clean. `.env` must not be tracked.
- [x] Run `/code-review` on the full diff and fix the real findings.

## 2. Run and screenshot
- [x] Start everything:
  - `cd backend && uv run alembic upgrade head`
  - `uv run python -m booking.cli seed`
  - `uv run uvicorn booking.main:app --reload`
  - `cd frontend && npm run dev`
- [x] Take screenshots with Claude in Chrome and save them to `docs/screenshots/`:
  - login and register
  - dashboard
  - search with filters
  - book dialog
  - sold-out card
  - My Bookings
  - admin table
  - event form
  - add seats
  - mobile view

## 3. Test report
- [x] Generate `docs/test-report.md`, containing:
  - pytest summary (passed/failed counts and duration)
  - coverage table
  - Vitest summary and coverage
  - the date and the commands used
- [x] CI also uploads the JUnit and coverage HTML as artifacts. Link to them.

## 4. README.md
- [x] Sections:
  1. Project overview and feature list
  2. Architecture: a diagram of the layers, and the reasons behind key decisions:
     - atomic seat updates
     - price snapshot
     - 404 for another user's booking
     - blocking delete when an event has bookings
  3. Tech stack
  4. Local setup for the backend and frontend, step by step. Prerequisites: uv, Node 22.
  5. Environment variables table, matching `.env.example`
  6. API reference table: every endpoint, who can call it, and its error codes
  7. Business rules, each mapped to the test that covers it
  8. Testing: how to run the tests, and a link to the test report
  9. Screenshots
  10. **My AI Usage**:
      - Tools: Claude Code (Claude Opus 5.5).
      - How: planning, TDD test drafting, boilerplate, debugging, review.
      - What I verified or changed by hand.
      - Reflection on how AI affected the workflow.
  11. Known limitations and next steps
- [x] Optionally, a live demo link at the top.

## 5. prompts/
- [ ] Copy the raw Claude Code session transcripts (`~/.claude/projects/-Users-prince-Shrink/*.jsonl`) into `prompts/` without editing them.
- [ ] Redact only credentials, the email address and local absolute paths. The PDF allows this. Write a note in `prompts/README.md` saying which tool produced them and what was redacted.
- [ ] Re-copy the transcripts right before the final commit so the latest session is included.

## 6. Commit hygiene
- [ ] History shows test → feat → refactor for the backend logic.
- [ ] Commit messages have a short prefixed subject, a body explaining why, then two blank lines and `Co-authored-by: Claude Opus 5.5 <noreply@anthropic.com>`.
- [ ] Check every commit has the trailer: `git log --format='%h %s%n%(trailers)' | less`.
- [ ] Check the first commit is dated after the assessment was received (2026-12-10 or later).

## 7. Publish
- [ ] Run `gh auth status` and confirm the active account is `shrinkhalachauhan1111-create`.
- [ ] Create and push the repo: `gh repo create shrinkhalachauhan1111-create/event-ticket-booking --public --source . --remote origin --push`.
- [ ] Confirm the CI run is green: `gh run watch`.
- [ ] Optional deployment:
  - backend to Render, with a free Postgres instance via `DATABASE_URL`
  - frontend to Vercel, with `VITE_API_URL` set

## 8. Final checklist against the PDF
- [ ] Backend in FastAPI with a persistent database, JWT auth, and every listed endpoint.
- [ ] Every business rule is enforced and tested.
- [ ] React + Tailwind SPA covering all the listed pages, plus the admin UI.
- [ ] TDD commit history, AI co-author trailers.
- [ ] README with setup instructions, screenshots and the My AI Usage section.
- [ ] Test report.
- [ ] `prompts/` folder.
- [ ] Public repository link.

## 9. Submit
- [ ] Share `https://github.com/shrinkhalachauhan1111-create/event-ticket-booking`.

## 10. Switch back
- [ ] Run `gh auth switch --user Pr1ncePS2002` and confirm with `gh auth status`.
