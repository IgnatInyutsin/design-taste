# Contributing to design-taste

Thanks for helping make taste discovery better. Issues and pull requests are welcome.

## Good first contributions

- **New UI state or mockup content** — keep the canonical content identical across all styles (see `tools/build_mockups.py`), and keep the existing `data-user-name` / `data-user-initial` hooks.
- **Accessibility fixes** in a specific style: better contrast, focus rings, tap targets, reduced motion.
- **New documented style** — add a brief and primary sources to `research/design-styles.md`, add desktop/mobile CSS sections with the same section markers, then regenerate pages.
- **Translations** — the tournament UI and mockup copy are Russian; an English UI/localisation is a natural contribution.
- **Agent integrations** — examples for other agents/skills directories are welcome in docs, without adding runtime dependencies.

## Rules that keep the generator working

1. **Section markers matter.**
   - Desktop: every style starts with a comment block like `/* ===... 17 · GLASSMORPHISM ... === */` in `site/styles/mockups.css`.
   - Mobile: every style starts with `/* ---------- 17 Glassmorphism ---------- */` in `site/styles/mobile.css`.
   `tools/build_skill.py` extracts the chosen style's sections by those markers.
2. **Keep both surfaces.** A style is incomplete without a desktop section and a matching mobile section.
3. **Never fabricate tournament history.** A direct `--style` build must keep `"selection": "direct"` and `"tournament": null`.
4. **Do not commit personal exports.** `results/*.json` is gitignored.
5. **No build step for the static site.** The tournament and mockups are plain HTML/CSS/JS; Python scripts use the standard library only. Node/pnpm exist solely for the GitHub Pages deploy workflow.

## Local checks before opening a PR

```bash
python3 -m py_compile tools/build_mockups.py tools/build_skill.py tools/serve.py tools/style_guides.py
python3 tools/build_mockups.py            # regenerate mockup HTML + metadata
python3 tools/serve.py --name "Тест"       # visually check http://127.0.0.1:8765/site/
python3 tools/build_skill.py --style glassmorphism --name "Тест" --out /tmp/design-taste-check --force
npm run build                              # optional: verify the Pages artifact builds into out/
```

If you changed a style, open it in both Web and Phone mode, and inspect `assets/reference/desktop.html` / `mobile.html` in a generated test skill.

## Commit / PR style

Small, focused commits with a clear "what and why" are appreciated. Describe the user-visible effect and list what you checked. Screenshots for visual changes are very welcome.
