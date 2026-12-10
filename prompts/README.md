# Prompts

These are the five step-by-step implementation prompts that drove the AI-assisted build. I worked through them in order with **Claude Code** (Anthropic's CLI coding agent, model Claude Opus 5.5):

1. [`01-setup-and-foundation.md`](01-setup-and-foundation.md): repository, tooling, CI and the test harness
2. [`02-backend-auth-and-events.md`](02-backend-auth-and-events.md): authentication and the event catalogue
3. [`03-backend-bookings.md`](03-backend-bookings.md): bookings, cancellations and seat invariants
4. [`04-frontend.md`](04-frontend.md): the React + Tailwind SPA
5. [`05-quality-docs-and-submission.md`](05-quality-docs-and-submission.md): quality gates, documentation and submission

Each item was implemented test-first, with a failing test committed before the code that makes it pass. The ticked boxes and "Deviations from the plan" notes record what actually happened. The same files are kept in [`docs/implementation/`](../docs/implementation/).
