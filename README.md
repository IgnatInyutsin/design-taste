# design-taste

### Pick the UI style you actually love. Make your AI agent build everything in it.

[![License: MIT](https://img.shields.io/badge/license-MIT-ffb454.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776ab.svg)](tools/serve.py)
[![No dependencies](https://img.shields.io/badge/runtime-zero%20dependencies-2ea44f.svg)](#quick-start-with-an-agent)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-ff6fa8.svg)](CONTRIBUTING.md)

**design-taste** is a free, open-source **32-style UI design playoff** for web and mobile apps. Compare hand-written HTML/CSS mockups of the same personal-assistant app, choose your favourite in 31 head-to-head duels — **with your own name in every screen** — and turn the champion into an installable **design skill for AI coding agents** like Claude Code, Codex, Cursor and OpenCode.

No generic "make it modern and clean" prompts. You get concrete colours, fonts, spacing, radii, shadows, mobile rules and an acceptance checklist — packaged as a skill your agent actually reads before building UI.

**Play online:** https://ignatinyutsin.github.io/design-taste/ · **Use with an agent:** paste the prompt below.

![design-taste tournament screenshot](docs/screenshot.png)

![Eight of the 32 included styles: Swiss, neo-brutalism, vaporwave, glassmorphism, Windows 95, newspaper, cyberpunk, claymorphism](docs/styles-gallery.jpg)

## Why it exists

Most developers can say what they *dislike* in an interface, but not what they want. Designers call this taste; agents need it written down. Existing design skills hand you someone else's opinion — this one makes you discover your own through structured comparison.

- **Playoff instead of a giant questionnaire.** Two mockups at a time, one question: *which one feels more like yours?* The bracket does the rest.
- **Grounded, not invented.** Every style is a documented movement, design system or first-party product language: Swiss typography, Bauhaus, De Stijl, Constructivism, Braun/Ulm, Memphis, Art Deco, editorial print, glassmorphism, neubrutalism, Material 3, Apple HIG, IBM Carbon, GOV.UK, Windows 95, Bloomberg terminal, Cyberpunk, Claymorphism and more. Primary sources are collected in [`research/design-styles.md`](research/design-styles.md).
- **Web and mobile together.** Each style has a desktop screen (1280×840) and a phone screen (390×844), designed for the same content. Toggle `Веб` / `Телефон` while comparing; picks are shared.
- **Your name, everywhere.** Every mockup greets *you* and shows your initial in the avatar. Enter it on first launch, change it via the name chip in the header, or share a link with `?name=Александра`.
- **The result is executable.** The winner becomes a skill with real design tokens and starter CSS — not just a mood board.
- **Zero runtime dependencies.** A static site plus Python 3 standard-library scripts. No npm, no pip install, no server accounts.

## What you can do with it

| Goal | How design-taste helps |
|---|---|
| Find your visual taste | 31 forced choices in a single-elimination bracket with fixed, high-contrast pairings |
| Keep the result | Export JSON with all picks, optional "unsure" flags, your name and the champion; resume later via import |
| Make your agent follow your style | Generate a skill with tokens, `base.css`, icons, reference screens and per-style rules |
| Judge web *and* mobile design | Every entrant has both surfaces; switch modes with one click or `M` |
| Compare styles without installing anything | Hosted version (GitHub Pages) + every mockup is a plain HTML file |
| Start from a known favourite | Skip the tournament: `--style glassmorphism --name "You"` (or any of the 32 by number/slug/title) |
| Build a house style for personal apps | Use the generated `design-taste` skill in every new project |

## Quick start with an agent

Paste this into Claude Code, Codex, Cursor, OpenCode or any agent that can run shell commands:

```text
Clone https://github.com/IgnatInyutsin/design-taste, read AGENTS.md, ask me for my name, start the tournament locally, then when I finish and export my winner, build and install my personal design-taste skill.
```

The agent asks your name and runs:

```bash
git clone https://github.com/IgnatInyutsin/design-taste
cd design-taste
python3 tools/serve.py --name "Your Name"
```

It opens `http://127.0.0.1:8765/site/?name=...`. Play the 31 duels, press **Экспорт**, and let the agent continue:

```bash
python3 tools/build_skill.py results/design-taste-playoff-YYYY-MM-DD.json --install
# installed to ~/.config/opencode/skills/design-taste by default
```

[`AGENTS.md`](AGENTS.md) is the agent-facing contract: ask for the name, never pick for the user, validate the 31/31 export, build the skill, install it and report back. It also covers other skills directories (`--skills-dir ~/.claude/skills`).

### Already know the style you want?

```bash
python3 tools/build_skill.py --style glassmorphism --name "Your Name" --install
# accepts a number (17), a slug (glassmorphism) or a title (Глассморфизм)
```

Direct builds record `"selection": "direct"` and `"tournament": null` in `manifest.json` — no tournament picks are invented. `--style` and an export path are mutually exclusive.

## Quick start without an agent

- **Play hosted:** open **https://ignatinyutsin.github.io/design-taste/** (landing page → **Play the 32-style playoff**). Add `?name=YourName` to either the landing or `/site/` URL to prefill the name.
- **Play locally:** `python3 tools/serve.py --name "Your Name"`, or `python3 -m http.server 8765` from this directory and open `http://127.0.0.1:8765/site/`.
- **Build the skill manually:** see [Turn your winner into a skill](#turn-your-winner-into-a-skill).

Requirements: Python 3.10+ (stdlib only) and a modern browser. The GitHub Pages workflow also uses Node/pnpm; that is only for hosting, not for local use.

## How the tournament works

| Action | Mouse / touch | Keyboard |
|---|---|---|
| Pick left / right design | click the preview | `1` / `2` |
| Undo last pick | «Отменить последний» | `Z` (or `Я`) |
| Toggle desktop / phone previews | **Веб / Телефон** | `M` (or `Ь`) |
| Inspect a mockup larger | expand icon on the preview | — |
| Open the full bracket | **Сетка** | `B` (or `И`) |
| Close a dialog | × / backdrop | `Esc` |
| Mark a close call | toggle **«Сомневаюсь в выборе»** before picking | — |
| Export / resume | **Экспорт** / **Импорт** | — |

- **32 → 16 → 8 → 4 → 2 → 1 = 31 duels.** Seeding is fixed so first-round pairs contrast strongly (see the table below).
- **Autosave** in `localStorage` (`design-taste.playoff.v1`) — close the tab and continue later in the same browser.
- **Change your name** anytime with the name chip in the header; previews update immediately. Your name lives only in your browser and exported JSON.
- **Confidence flag:** «Сомневаюсь в выборе» stores `confidence: "unsure"` for that duel; exported summaries help with tie-breaking analysis later.
- **Bracket overview** shows every pick, winners and the current match.

### First-round pairings

| # | Left | Right | Contrast being tested |
|---|---|---|---|
| 1 | Swiss / International Typographic | Claymorphism | grid discipline vs soft inflated 3D |
| 2 | Bauhaus | Wabi-sabi | primary-colour geometry vs earthy irregularity |
| 3 | De Stijl | Vaporwave | orthogonal primary planes vs neon sunset |
| 4 | Constructivism | Japanese minimalism | diagonal poster urgency vs quiet emptiness |
| 5 | Braun / Ulm functionalism | Comic / pop art | functional restraint vs loud halftone fun |
| 6 | Editorial magazine | Blueprint | serif magazine vs technical cyanotype |
| 7 | Web brutalism | Apple HIG | raw default HTML vs polished platform calm |
| 8 | Neo-brutalism | GOV.UK | candy pop borders vs plain civic honesty |
| 9 | Terminal / TUI | Art Deco | phosphor monospace vs gold symmetry |
| 10 | Pixel 8-bit | Material 3 | cartridge pixels vs plump tonal surfaces |
| 11 | Frutiger Aero | IBM Carbon | glossy sky glass vs flat industrial grid |
| 12 | Skeuomorphism | Linear-style dark SaaS | leather & paper vs luminous product console |
| 13 | Neumorphism | Broadsheet | soft monochrome extrusion vs inky newsprint |
| 14 | Glassmorphism | Risograph | frosted aurora vs fluorescent spot print |
| 15 | Bloomberg-style terminal | Memphis | dense amber data wall vs playful pastel shapes |
| 16 | Windows 95 | Cyberpunk | grey 3D bevels vs clipped neon HUD |

### All 32 styles

Modernist: Swiss, Bauhaus, De Stijl, Constructivism, Braun/Ulm · Print & art: editorial, Broadsheet newspaper, blueprint, Risograph/zine, art deco, Memphis, pop-art comic, Wabi-sabi · Japanese minimalism · Digital & retro: web brutalism, neo-brutalism, terminal/TUI, pixel 8-bit, Vaporwave, Frutiger Aero, Windows 95, cyberpunk · Materiality: skeuomorphism, neumorphism, glassmorphism, claymorphism · Data & systems: Bloomberg-style terminal, Material 3, Apple HIG, IBM Carbon, GOV.UK, Linear-style dark UI.

Every style is hand-written HTML/CSS (no screenshot images). Source files live in [`site/mockups/`](site/mockups) and [`site/mobile/`](site/mobile).

## Turn your winner into a skill

When the final is decided, click **Экспорт**. The JSON contains your name, winner, all 31 picks, confidence flags, seeds and style metadata.

```bash
# build into dist/design-taste/
python3 tools/build_skill.py results/design-taste-playoff-2026-12-30.json

# or install directly (default: ~/.config/opencode/skills/design-taste)
python3 tools/build_skill.py results/design-taste-playoff-2026-12-30.json --install

# direct style choice, e.g. Glassmorphism
python3 tools/build_skill.py --style glassmorphism --name "Your Name" --install
```

What the generated skill contains:

```text
design-taste/
├── SKILL.md                      # agent-facing design instructions for the chosen style
├── manifest.json                 # owner, winner, picks/confidence or direct selection, tokens
├── assets/
│   ├── tokens.css                # ready-to-import design tokens (colours, type, radii, shadows)
│   ├── tokens.json               # same tokens for tools
│   ├── base.css                  # optional starter layer: .dt-page, .dt-card, .dt-btn, .dt-input,
│   │                             #   .dt-list, .dt-bubble, .dt-tabbar, ...
│   ├── icons.svg                 # interface icon sprite
│   ├── icons/*.svg               # individual icon files
│   └── reference/
│       ├── desktop.html          # exact chosen desktop mockup, self-contained, with your name
│       ├── mobile.html           # exact chosen mobile mockup, self-contained, with your name
│       └── reference.css         # desktop base + chosen section + mobile base + chosen section
└── references/
    └── design-styles.md          # the primary-source research catalogue
```

`SKILL.md` is written in English for agents. It documents the style's thesis and signature moves, a token table, font loading URLs, desktop/web rules, mobile rules (390×844 baseline), do/don't lists, accessibility pitfalls and a concrete acceptance checklist. The builder includes careful guidance for **all 32 styles**, so any winner produces a useful skill.

Options:

- `--style <number|slug|title>` — build directly for a named style instead of an export (e.g. `17`, `glassmorphism`, `Глассморфизм`).
- `--name "Name"` — owner name; read from the export automatically when present.
- `--out DIR` — write anywhere instead of `dist/design-taste`.
- `--install [--skills-dir DIR]` — install into `<skills-dir>/<skill-name>` (default `~/.config/opencode/skills/design-taste`).
- `--skill-name NAME` — use another folder/skill name (lowercase, digits, hyphens).
- `--force` — replace an existing folder that was not generated by this tool.

An incomplete export fails with a clear message: resume it on the site via **Импорт**, finish the bracket, export again. Re-running with another export or style overwrites a previously generated skill automatically.

## Use the skill in your agent

Once installed, the skill is automatically available in OpenCode (reload/open a new session if needed). Ask your agent something like:

```text
Build a settings page for my assistant app using my design-taste skill.
```

For other agents, point them at the folder's `SKILL.md` or add it to their skills directory:

```bash
python3 tools/build_skill.py --style glassmorphism --name "Your Name" --install --skills-dir ~/.claude/skills
```

## FAQ

**Is design-taste a design quiz or a design system generator?**
Both. It is a taste test for developers who can't articulate their visual preferences, and a generator that turns the result into concrete design tokens, CSS primitives and agent instructions.

**Does it work with Claude Code, Codex, Cursor and OpenCode?**
Yes. The repo includes an `AGENTS.md` workflow any coding agent can follow, and the skill it produces is a standard folder with `SKILL.md` + assets. Install directly into OpenCode or pass `--skills-dir` for another agent's skills folder.

**Does it cover mobile app design, not just websites?**
Yes. Every one of the 32 styles has both a desktop screen (1280×840) and a native-style mobile screen (390×844). The generated `SKILL.md` has dedicated mobile rules and a 390px baseline.

**Will my own name appear in the mockups?**
Yes. On first launch the site asks your name; it replaces the name in the greeting, profile and avatar in all 32 styles. Change it via the header chip or `?name=Имя` in the URL. Nothing is sent to a server.

**Is my data private?**
Progress and name stay in browser `localStorage`. Exports are written to local files; `results/*.json` is gitignored so personal picks/names aren't accidentally committed. The local server binds `127.0.0.1` by default.

**Can I skip the tournament and pick a known style, e.g. glassmorphism?**
Yes: `python3 tools/build_skill.py --style glassmorphism --name "Your Name" --install`. It records a direct choice, not fake tournament picks.

**Which styles are included?**
Swiss/International Typographic, Bauhaus, De Stijl, Constructivism, Braun/Ulm, editorial magazine, Japanese minimalism, Wabi-sabi, web brutalism, neo-brutalism, terminal/TUI, pixel art, vaporwave, Frutiger Aero, skeuomorphism, neumorphism, glassmorphism, Bloomberg-style data terminal, Material 3, Apple HIG, Windows 95, IBM Carbon, GOV.UK, Linear-style dark SaaS, Memphis Milano, Risograph/zine, broadsheet newspaper, blueprint, cyberpunk, pop-art comic, Art Deco, Claymorphism. Each is grounded in a documented movement or design system — sources are in [`research/design-styles.md`](research/design-styles.md).

**Is it free? Can I contribute or fork it?**
Yes — MIT licence. Fork it, add your own style or a UI state, or help localise the site (see [`CONTRIBUTING.md`](CONTRIBUTING.md)). If it helped you find your style, a star helps other developers find it.

**How do I enable GitHub Pages on my fork?**
The included Pages workflow deploys the landing page, tournament (`site/`), research and docs on every push to `main` if Pages is set to **GitHub Actions** in Settings → Pages. No local build step is needed; the workflow runs `npm run build` only to stage the static artifact (`out/`).

## Repository map

```text
design-taste/
├── AGENTS.md                   # workflow contract for AI agents
├── README.md
├── CONTRIBUTING.md
├── LICENSE
├── index.html                  # SEO landing page linking to the tournament
├── package.json / pnpm-lock.yaml # only used by the GitHub Pages deploy workflow
├── robots.txt / sitemap.xml    # crawler hints for the hosted site
├── .github/workflows/          # deploy static site to GitHub Pages
├── research/
│   └── design-styles.md        # 48 documented styles + appendices, with primary sources
├── results/                    # local exports (gitignored; yours stays private)
├── docs/                       # screenshots, gallery, social preview image
├── site/
│   ├── index.html              # tournament UI
│   ├── site.css, site.js
│   ├── og-image.png            # social preview image
│   ├── mockups-data.js         # generated metadata + seed order
│   ├── styles.json             # same data as JSON
│   ├── mockups/                # 32 desktop mockups (HTML)
│   ├── mobile/                 # 32 mobile mockups (HTML)
│   └── styles/
│       ├── mockups.css         # desktop base + 32 hand-written style sections
│       └── mobile.css          # mobile base + 32 hand-written style sections
├── tools/
│   ├── build_mockups.py        # regenerates mockup HTML + site metadata
│   ├── build_skill.py          # export JSON or --style → installable design skill
│   ├── serve.py                # local server with optional ?name= prefill
│   ├── skill_base.css          # starter layer copied into each generated skill
│   └── style_guides.py         # per-style tokens + web/mobile instructions
└── .gitignore
```

Regenerate mockup pages after editing metadata or templates:

```bash
python3 tools/build_mockups.py
```

CSS is hand-written in `site/styles/mockups.css` and `site/styles/mobile.css`. `build_skill.py` extracts the chosen style's desktop and mobile sections into the skill's `reference.css`, so keep the section markers intact.

## Verification

- End-to-end browser tests via Chromium CDP cover onboarding and name changes, personalisation inside iframes, picks, the doubt flag, undo, web/phone switching, all 31 selections, champion view, export/import, bracket/info/zoom overlays and keyboard shortcuts.
- The skill generator was smoke-tested on synthetic exports for all 32 winners; generated reference mockups were rendered to confirm the extracted CSS is self-contained.
- A complete run produced a 31-pick export JSON that rebuilt the same champion skill; a direct `--style glassmorphism` build installed cleanly to `~/.config/opencode/skills/design-taste`.

## Research & provenance

[`research/design-styles.md`](research/design-styles.md) was produced by a background research agent against primary sources: official design-system docs, museum pages, creator essays, standards and first-party product write-ups. It separates documented movements from retroactive labels and records confidence and accessibility caveats. Three additions used in the final bracket — Claymorphism, Cyberpunk aesthetic and Linear-style dark product UI — are documented in Appendix A with the same evidence standard; Appendix B maps the final 32 entrants to catalogue entries.

The 32 entrants are a curated subset chosen for contrast and readability in a text-heavy assistant product, not a ranking of all design history.

## Contributing

Issues and pull requests are welcome: new UI states, extra styles, accessibility improvements, translations, or agent integrations. See [`CONTRIBUTING.md`](CONTRIBUTING.md) for the short guide. For anything visual, run the site locally and check both desktop and phone modes.

If design-taste helped you find your style, **star the repo** — stars are how other developers discover it.

## License

MIT — see [`LICENSE`](LICENSE). Style names, referenced trademarks and external sources belong to their respective owners; the research note is commentary/analysis with citations.
