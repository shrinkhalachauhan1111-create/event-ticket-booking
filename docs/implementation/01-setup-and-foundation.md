# 01 — Setup and foundation

Goal: a fresh repo pushed under `shrinkhalachauhan1111-create`, with tooling, CI and a test harness in place before any feature code.

## 1. GitHub account (this project only)
- [ ] Run `! gh auth login --hostname github.com --git-protocol https --web` and sign in as `shrinkhalachauhan1111-create`.
- [ ] Run `gh auth status` and confirm `shrinkhalachauhan1111-create` is the active account.
- [ ] Run `gh auth setup-git` so HTTPS pushes use the active account.
- [ ] In the repo only, run `git config user.name "<name>"` and `git config user.email "<email>"`. Never use `--global`.
- [ ] Switching back happens at the end of doc 05, step 10: `gh auth switch --user Pr1ncePS2002`.

## 2. Toolchain
- [ ] Install Node: `brew install node@22`, then put it on PATH and check `node -v` reports 22.x.
- [ ] Install Python 3.12: `uv python install 3.12`.

## 3. Repository skeleton
- [ ] Run `git init -b main` in `/Users/prince/Shrink/event-ticket-booking`.
- [ ] Add these files:
  - `.gitignore`, covering Python, Node, `.env`, `*.db` and coverage output.
  - `.editorconfig`.
  - `LICENSE` (MIT).
  - `.env.example`, with a comment for each variable.
- [ ] Add a stub `README.md`.
- [ ] Commit `chore: initial repository skeleton`, with the AI co-author trailer.

## 4. Backend scaffold (`backend/`)
- [ ] Create a `pyproject.toml` with a `src/` layout and `requires-python = ">=3.12"`.
- [ ] Runtime dependencies, each pinned with `==`:
  - fastapi
  - uvicorn[standard]
  - sqlalchemy 2
  - alembic
  - pydantic-settings
  - email-validator
  - pyjwt
  - bcrypt
- [ ] Dev dependency group: pytest, pytest-cov, httpx, hypothesis, ruff, mypy, pip-audit.
- [ ] Configure ruff:
  - `line-length = 120`
  - `target-version = "py312"`
  - `select = ["E","W","F","I","B","UP","BLE","RUF"]`
- [ ] Configure mypy with `strict = true` and the pydantic plugin.
- [ ] Configure coverage with `branch = true`, `fail_under = 90` and `show_missing`.

## 5. Backend layout
```
backend/src/booking/
  main.py              # create_app() factory, wires routers and error handlers
  core/                # settings.py, security.py (hash/jwt), errors.py, clock.py, logging.py
  db/                  # base.py, session.py (engine + get_session), models.py
  domain/              # enums.py (Role, Category, BookingStatus)
  repositories/        # users.py, events.py, bookings.py
  services/            # auth.py, events.py, bookings.py  (business rules live here)
  schemas/             # pydantic request/response models
  api/                 # deps.py (current user, admin, services), routers/*.py
backend/migrations/    # alembic
backend/tests/         # conftest.py, test_<module>.py
```
- [ ] Responsibilities by layer:
  - Routers are thin. They only parse and validate input, call a service, and map the result to a response.
  - Services own the business rules and depend on repositories and a `Clock`, all passed in through their constructors.
  - Repositories are the only code that talks to SQLAlchemy.

## 6. Test harness
- [ ] `tests/conftest.py` sets up:
  - A temp-file SQLite database per test, created with `tmp_path`. A file rather than `:memory:`, so the tests exercise a real database.
  - A `FakeClock` that overrides the clock dependency, so "past event" tests are deterministic.
  - A `client` fixture built on FastAPI's `TestClient`.
  - Factory helpers: `make_user`, `make_admin`, `auth_headers`, `make_event`.

## 7. CI (`.github/workflows/ci.yml`)
- [ ] Workflow-wide settings:
  - `permissions: contents: read`
  - `concurrency` with cancel-in-progress
  - `timeout-minutes` on every job
  - runner `ubuntu-24.04`
  - actions pinned to commit SHAs, each with a `# vX` comment
- [ ] Job `backend`:
  - `uv lock --check`
  - `ruff check`
  - `ruff format --check`
  - `mypy`
  - `pytest --cov --junitxml`, then upload the JUnit and coverage reports as artifacts
- [ ] Job `frontend`: `npm ci`, lint, typecheck, `vitest --coverage`, build.
- [ ] Job `security`:
  - `pip-audit`
  - `npm audit --audit-level=high`
  - gitleaks
  - a check that `.env` is not tracked

## 8. First red → green
- [ ] Red: commit `test: health endpoint reports ok`. The test fails because the app doesn't exist yet.
- [ ] Green: commit `feat: add app factory and GET /api/health`.
- [ ] Refactor: commit `ci: add backend, frontend and security workflow`.

## Done when
`uv run ruff check && uv run mypy && uv run pytest --cov` is green locally, and the first commits show the test before the feature.
