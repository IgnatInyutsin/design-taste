# design-taste

**32-style UI design playoff for web and mobile — turn your taste into an installable design skill for AI coding agents.**

design-taste is a free, open-source design taste test and design-system generator. Compare 32 documented UI styles as a small personal-assistant app, choose your favorite in 31 head-to-head duels (every mockup shows your own name), then generate a `design-taste` skill with design tokens, starter CSS, icons, web and mobile rules, and reference mockups for **Claude Code, Codex, Cursor and OpenCode**.

Every style has a desktop screen (1280×840) and a mobile screen (390×844): Swiss typography, Bauhaus, De Stijl, Constructivism, Braun/Ulm, editorial, Japanese minimalism, Wabi-sabi, web brutalism, neo-brutalism, terminal, pixel art, vaporwave, Frutiger Aero, skeuomorphism, neumorphism, glassmorphism, Bloomberg-style data terminal, Material 3, Apple HIG, Windows 95, IBM Carbon, GOV.UK, Linear-style dark UI, Memphis, Risograph, broadsheet, blueprint, cyberpunk, pop-art comic, Art Deco and Claymorphism.

![design-taste tournament: Swiss typography vs Claymorphism, with mobile and desktop previews](docs/screenshot.png)

## Run locally — without an agent

Requirements: Python 3.10+ and a modern browser. No npm, pip packages or build step.

```bash
git clone https://github.com/IgnatInyutsin/design-taste
cd design-taste
python3 tools/serve.py --name "Your Name"
```

1. Open `http://127.0.0.1:8765/site/`, enter your name, and play the 31 duels. Click a preview or press `1` / `2`; `Z` undoes, `M` toggles web/phone, `B` opens the bracket.
2. Click **Экспорт** and save the downloaded `design-taste-playoff-YYYY-MM-DD.json` into `results/`.
3. Build the skill from that export:

```bash
python3 tools/build_skill.py results/design-taste-playoff-YYYY-MM-DD.json --out dist/design-taste
```

To install it for OpenCode (`~/.config/opencode/skills/design-taste`) instead:

```bash
python3 tools/build_skill.py results/design-taste-playoff-YYYY-MM-DD.json --install
```

If you already know the style you want, skip the tournament and build directly:

```bash
python3 tools/build_skill.py --style glassmorphism --name "Your Name" --install
# accepts a number (17), slug (glassmorphism) or title (Глассморфизм)
```

`--skills-dir ~/.claude/skills` installs elsewhere; `--help` lists all options. Regenerate mockup pages after editing metadata with `python3 tools/build_mockups.py`.

## Run locally — with an agent

Paste this into Claude Code, Codex, Cursor, OpenCode or any agent with shell access:

```text
Clone https://github.com/IgnatInyutsin/design-taste and read README.md. Ask me for my name, run `python3 tools/serve.py --name "<my name>"` without a browser flag if needed, and give me the local URL. Wait while I play the 31 duels and export the winner JSON into results/. Then run `python3 tools/build_skill.py <that export> --install` and tell me the winner and where the skill was installed. Do not pick designs for me or invent tournament picks.
```

If you prefer a known style, tell the agent: *"Build the design-taste skill for glassmorphism with `--style glassmorphism --name \"Your Name\" --install`."*

## The 32 design topics

1. Swiss / International Typographic Style
2. Bauhaus
3. De Stijl / Neoplasticism
4. Russian Constructivism
5. Braun / Ulm functionalism
6. Editorial magazine
7. Japanese minimalism / *ma*
8. Wabi-sabi
9. Web brutalism
10. Neo-brutalism
11. Terminal / TUI
12. Pixel art / 8-bit
13. Vaporwave
14. Frutiger Aero
15. Skeuomorphism (iOS 6 era)
16. Neumorphism
17. Glassmorphism
18. Bloomberg-style data terminal
19. Material Design 3
20. Apple Human Interface Guidelines
21. Windows 95
22. IBM Carbon
23. GOV.UK Design System
24. Linear-style dark SaaS
25. Memphis Milano
26. Risograph / zine print
27. Broadsheet newspaper
28. Blueprint / technical drawing
29. Cyberpunk interface
30. Comic book / pop art
31. Art Deco
32. Claymorphism

![Eight of the 32 styles: Swiss, neo-brutalism, vaporwave, glassmorphism, Windows 95, broadsheet, cyberpunk, claymorphism](docs/styles-gallery.jpg)

Research with primary sources, confidence notes and appendices: [`research/design-styles.md`](research/design-styles.md).

Licence: MIT.
