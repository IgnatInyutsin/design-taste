# AGENTS.md — design-taste

This repository helps a person find their visual taste through a 32-style tournament and then packages the winner as an installable design skill for their coding agent.

If the user asks you to "run the taste tournament", "help me pick a design", "make a design skill", or opens this repository with an agent, follow the workflow below.

## Workflow contract

1. **Ask for the user's name.** The tournament shows it in the greeting and profile of every mockup and writes it into the export. Never invent or silently substitute a name. If the user declines, the site falls back to «Алекс».

2. **Start the site.**
   - Local machine with a browser:

     ```bash
     python3 tools/serve.py --name "<User's name>"
     ```

     This serves the repo root at `http://127.0.0.1:8765/site/?name=...` and opens the browser unless `--no-browser` is passed. Requires only Python 3.10+ (stdlib).
   - If port 8765 is busy, pass `--port 8766` (or another free port).
   - If the user is on a remote/cloud machine, either expose/forward that local port, or use the hosted copy: `https://ignatinyutsin.github.io/design-taste/` (landing page → **Play the 32-style playoff**; direct tournament at `/site/?name=<urlencoded name>`). If Pages is temporarily unavailable or still building after a push, fall back to the local server — do not assume a newly created fork's Pages site is live without checking it.
   - Do **not** pick a winner for the user. The tournament is the user's taste, not yours.

3. **Brief the user on controls.**
   - 31 duels: click a preview or press `1` (left) / `2` (right).
   - `Z` / `я` undoes the last pick; `M` / `ь` toggles desktop ↔ phone; `B` / `и` opens the bracket; `Esc` closes overlays.
   - «Сомневаюсь в выборе» before a pick stores `confidence: "unsure"` for that duel.
   - Progress auto-saves in `localStorage` (`design-taste.playoff.v1`). The user can continue later in the same browser.
   - The header name chip changes the name at any time; previews update. URL `?name=...` overrides and persists the name.
   - When finished, the user clicks **Экспорт** and gets `design-taste-playoff-YYYY-MM-DD.json`. Ask them to save it in `results/` or upload/ paste its contents.

4. **Collect the finished export.**
   - It must contain `completed: true` and 31 picks. A partial export can be resumed on the site with **Импорт**; do not fabricate missing picks.
   - If the user explicitly asks for a specific style template instead of playing (e.g. "build me the Glassmorphism skill"), skip the export and build directly with `--style <number|slug|title> --name "<User's name>"`; the skill will record `selection: "direct"` and `tournament: null`. Never present a direct choice as a tournament result.
   - `results/*.json` is gitignored to keep personal names and preferences out of commits. Do not add an export to git unless the user explicitly asks.
   - If the user has an older export without `participant.name`, pass their name with `--name`.
   - Validate quickly:

     ```bash
     python3 -m json.tool results/<file>.json >/dev/null && echo OK
     ```

5. **Build the skill.**

   ```bash
   # from a completed tournament export
   python3 tools/build_skill.py "results/<file>.json"

   # or directly for an explicitly requested style template
   python3 tools/build_skill.py --style glassmorphism --name "<User's name>"

   # or install directly (default: ~/.config/opencode/skills/design-taste)
   python3 tools/build_skill.py "results/<file>.json" --install
   python3 tools/build_skill.py --style glassmorphism --name "<User's name>" --install

   # another agent's skills directory
   python3 tools/build_skill.py "results/<file>.json" --install --skills-dir ~/.claude/skills
   ```

   - The builder validates the bracket, takes the champion, reads the user's name from `participant.name` (or `--name`), and generates `SKILL.md`, `tokens.css/json`, `base.css`, icons, self-contained winner references, the research note and a manifest.
   - `--style` accepts a number `1`–`32`, a slug such as `glassmorphism`, or a title such as `Глассморфизм`; it cannot be mixed with an export path. Use it only when the user directly asks for that style.
   - `--force` is only for replacing an existing folder that is not a generated `design-taste` skill. A previously generated skill is overwritten automatically on re-run.
   - All 32 possible winners are supported. The output folder name defaults to `design-taste` (`--skill-name` changes it; lowercase, digits, hyphens only).
   - An incomplete export fails with a clear error; do not pass it off as a skill.

6. **Report back concisely.**
   - Winner title + style number, user's name the skill was built for, output path or install location, and how to invoke the skill in a future session (e.g. "read the `design-taste` skill before building UI").
   - Mention the skill works for both web and mobile and includes `assets/base.css`, tokens, icons and the winner reference HTML.
   - If you installed it, note that the agent runtime may need a new session / skill reload to pick it up.

## Rules & boundaries

- **User's choice is sovereign.** Never choose a mockup on the user's behalf, never seed/import fake picks into their session, and never claim their winner. You may explain the controls or the styles.
- **Name is personal data.** Keep it in `localStorage` and the export/skill only. Do not open PRs/issues or commit exports containing it. The local server binds `127.0.0.1` by default.
- **No server-side accounts or telemetry.** Everything is static files plus local Python scripts.
- **Do not change bracket pairs, mockups or CSS when the user is mid-tournament.** Finish the session first. If you edit metadata/templates, regenerate with `python3 tools/build_mockups.py` and make sure the unchanged seed order still matches saved picks (the validator catches malformed picks).
- **Preserve section markers** in `site/styles/mockups.css` (`/* ===... NN · ... === */`) and `site/styles/mobile.css` (`/* ---------- NN ... ---------- */`): `tools/build_skill.py` extracts the winner's sections by those markers.
- **No network dependencies at runtime** beyond Google Fonts loaded by the mockups. If fonts fail offline, system fallbacks still render; the skill lists each font URL separately.
- **Language.** Repo docs and generated `SKILL.md` are English. The tournament UI and mockup content are Russian; user-facing replies should follow the user's language.

## Repository check commands

Run these after changing site/tooling code:

```bash
python3 -m py_compile tools/build_mockups.py tools/build_skill.py tools/serve.py tools/style_guides.py
python3 tools/build_mockups.py
# build a skill from a finished export (if one exists in results/)
ls results/*.json >/dev/null 2>&1 && python3 tools/build_skill.py "$(ls results/*.json | head -1)" --out /tmp/design-taste-check --force
```

For browser checks: open `http://127.0.0.1:8765/site/?name=Тест`, confirm both iframes contain the name in `[data-user-name]`, pick left/right, undo, toggle phone mode (`M`), finish the bracket, export JSON with `participant.name`, and confirm `tools/build_skill.py` completes. The UI is static; no bundler/test runner is required.

## Useful files

| Path | Purpose |
|---|---|
| `tools/serve.py` | local static server + `?name=` prefill |
| `tools/build_mockups.py` | generates 32 desktop + 32 mobile HTML pages and `mockups-data.js` / `styles.json` |
| `tools/build_skill.py` | export JSON → skill folder or installed skill |
| `tools/style_guides.py` | per-style tokens, fonts and instructions for the generated `SKILL.md` |
| `tools/skill_base.css` | starter primitive layer copied into each skill |
| `research/design-styles.md` | primary-source catalogue + Appendix A/B |
| `site/index.html`, `site/site.js`, `site/site.css` | tournament UI |
| `site/styles/mockups.css`, `site/styles/mobile.css` | hand-written design languages |
| `README.md` | public quick start and reference |

## Common failure modes

- **"Tournament is incomplete"** — the export has fewer than 31 picks. Import it on the site, finish, export again.
- **"Pick #N has wrong round/match" or "winner does not participate"** — export was edited or generated against a different seed order. Re-export from the site; do not patch picks by hand.
- **Names missing in previews** — the preview URL needs `?name=...`; the site adds it automatically. Direct overlay pages (`site/mockups/01-swiss.html`) accept `?name=Имя` too and otherwise show «Алекс».
- **Port already in use** — choose another port or stop the old server. Never kill unrelated processes.
- **Skill directory exists without `manifest.json` app=`design-taste.skill`** — builder refuses to overwrite; inspect it with the user, then use `--force` only with their consent.
