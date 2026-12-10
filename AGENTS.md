# Agent guidelines

Lumiluuk is a playground project. Read `GLOSSARY.md` and `docs/adr/` before working.

## No tests

Never write tests, and don't add test tooling. Instead, when a feature is implemented, end with a **How to verify** section telling the user how to check the behavior:

- on a real board: the exact `uv run poe deploy <app>` command and what they should see and do (LEDs, dial turns, button presses);
- in the simulator: the exact `uv run poe sim <app>` command and what to expect (Wokwi interaction with the dials included).

Say so explicitly when something can only be verified on real hardware.

## Readable code

Luuk and his brother know Python and will review this code. Optimize for readability over cleverness. Code should read like a book: top to bottom, a module tells its story in order, high-level steps first and details below.

- names and function calls should make the code read like plain sentences (`if guess_matches_code(guess, code):`, not `if cmp(g, c):`);
- a function body stays at one level of abstraction, calling well-named helpers instead of inlining details;
- no magic numbers: give every constant a name (`LEDS_PER_ROW`, `USB2_BUDGET_MA`);
- clear, descriptive names; use the glossary's terms (`grid`, `cell`, `dial`, `app`);
- small functions that do one thing, and short modules;
- comments only where the code can't say it itself (the *why*, e.g. hardware quirks);
- plain, idiomatic Python; `uv run poe lint` must pass.

## Power

Never light the **Strip** without going through the power budget described in `docs/adr/0004-led-power-budget.md`.

## Agent skills

### Issue tracker

Issues live in GitHub Issues for CaptainBart/lumiluuk (via the `gh` CLI). See `docs/agents/issue-tracker.md`.

### Triage labels

Default vocabulary: `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: one `GLOSSARY.md` + `docs/adr/` at the repo root. See `docs/agents/domain.md`.
