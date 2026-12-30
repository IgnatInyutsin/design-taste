#!/usr/bin/env python3
"""Turn a design-taste choice into an installable design skill.

Two input modes:
  * a finished tournament export (31/31 picks)
  * a direct style template chosen by the user (no fake tournament picks are invented)

Examples:
    python3 tools/build_skill.py results/design-taste-playoff-2026-12-30.json
    python3 tools/build_skill.py --style glassmorphism --name "Игнат"
    python3 tools/build_skill.py --style 17 --name "Игнат" --install

The generated skill is a normal folder with SKILL.md, tokens, starter CSS, icon assets,
reference HTML/CSS of the winning mockup, the source research note, and a manifest.
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
ROOT = TOOLS_DIR.parent
sys.path.insert(0, str(TOOLS_DIR))

from style_guides import GUIDES  # noqa: E402
import build_mockups as mock  # noqa: E402

ROUNDS = [
    ("1/16 финала", 16),
    ("1/8 финала", 8),
    ("1/4 финала", 4),
    ("1/2 финала", 2),
    ("Финал", 1),
]
START = [0, 16, 24, 28, 30]
TOTAL_MATCHES = 31
CORE_TOKEN_KEYS = {
    "font-display", "font-body", "font-mono", "bg", "bg-image", "surface", "ink", "muted",
    "accent", "accent-ink", "border", "radius-card", "radius-control", "radius-chip",
    "shadow-card", "shadow-control", "panel-blur", "heading-weight", "heading-tracking",
    "heading-transform", "body-weight", "body-size",
}


def sanitize_name(value) -> str:
    text = "".join(" " if ord(ch) < 32 or ord(ch) == 127 else ch for ch in str(value or ""))
    return re.sub(r"\s+", " ", text).strip()[:24]


def location_for(index: int):
    for r, (_, count) in enumerate(ROUNDS):
        if index < START[r] + count:
            return r, index - START[r]
    return None


def validate_picks(raw_picks, seeds, by_id):
    if not isinstance(raw_picks, list):
        raise ValueError("Export has no 'picks' array.")
    if len(raw_picks) > TOTAL_MATCHES:
        raise ValueError("Export has more than 31 picks.")
    picks = []
    for i, raw in enumerate(raw_picks):
        if not isinstance(raw, dict):
            raise ValueError(f"Pick #{i + 1} is not an object.")
        loc = location_for(i)
        if loc is None:
            raise ValueError(f"Pick #{i + 1} is outside the bracket.")
        r, m = loc
        if raw.get("round") is not None and int(raw["round"]) != r:
            raise ValueError(f"Pick #{i + 1} has wrong round.")
        if raw.get("match") is not None and int(raw["match"]) != m:
            raise ValueError(f"Pick #{i + 1} has wrong match.")
        if r == 0:
            pair = [seeds[2 * m], seeds[2 * m + 1]]
        else:
            prev = START[r - 1]
            pair = [picks[prev + 2 * m]["winner"], picks[prev + 2 * m + 1]["winner"]]
        if any(x not in by_id for x in pair):
            raise ValueError(f"Pick #{i + 1} references an unknown style.")
        raw_winner = raw.get("winner")
        winner = raw_winner.get("id") if isinstance(raw_winner, dict) else raw_winner
        if winner not in pair:
            raise ValueError(f"Pick #{i + 1}: winner is not a participant in this match.")
        other = pair[0] if pair[1] == winner else pair[1]
        raw_loser = raw.get("loser")
        loser = raw_loser.get("id") if isinstance(raw_loser, dict) else raw_loser
        if loser is not None and loser != other:
            raise ValueError(f"Pick #{i + 1}: loser does not match the bracket.")
        picks.append({
            "round": r,
            "match": m,
            "winner": winner,
            "loser": other,
            "confidence": "unsure" if raw.get("confidence") == "unsure" else "confident",
            "pickedAt": raw.get("pickedAt") if isinstance(raw.get("pickedAt"), str) else None,
        })
    return picks


def extract_desktop_sections():
    css = (ROOT / "site" / "styles" / "mockups.css").read_text(encoding="utf-8")
    parts = re.split(r"(?=^/\* =+\n\s+\d{2} · )", css, flags=re.M)
    if len(parts) != 33:
        raise RuntimeError(f"Expected base + 32 desktop style sections, got {len(parts)} parts.")
    out = {}
    for part in parts[1:]:
        m = re.search(r"^/\* =+\n\s+(\d{2}) ·", part)
        if not m:
            raise RuntimeError("Could not parse a desktop style section header.")
        out[int(m.group(1))] = part
    return parts[0], out


def extract_mobile_sections():
    css = (ROOT / "site" / "styles" / "mobile.css").read_text(encoding="utf-8")
    parts = re.split(r"(?=^/\* ---------- \d{2} )", css, flags=re.M)
    if len(parts) != 33:
        raise RuntimeError(f"Expected base + 32 mobile style sections, got {len(parts)} parts.")
    out = {}
    for part in parts[1:]:
        m = re.search(r"^/\* ---------- (\d{2}) ", part)
        if not m:
            raise RuntimeError("Could not parse a mobile style section header.")
        out[int(m.group(1))] = part
    base = re.sub(r"^@import url\([^\n]+\);\n?", "", parts[0], flags=re.M)
    return base, out


def tokens_css(style_guide):
    tokens = style_guide["tokens"]
    lines = [f"/* Design Taste tokens — {style_guide.get('_title', '')}. Generated from the winning mockup. */"]
    imports = []
    for _, _, url in style_guide["fonts"]:
        if url and url not in imports:
            imports.append(url)
    for url in imports:
        lines.append(f"@import url('{url}');")
    if imports:
        lines.append("")
    lines.append(":root {")
    for key, value in tokens.items():
        clean = " ".join(str(value).split())
        lines.append(f"  --dt-{key}: {clean};")
    lines.append("}")
    lines.append("")
    return "\n".join(lines)


def write_icons(out_dir: Path):
    icons_dir = out_dir / "assets" / "icons"
    icons_dir.mkdir(parents=True, exist_ok=True)
    # Standalone sprite, usable inline or copied into a page.
    (out_dir / "assets" / "icons.svg").write_text(mock.sprite() + "\n", encoding="utf-8")
    for name, inner in mock.ICON.items():
        if name == "spark":
            attrs = 'fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"'
        else:
            attrs = 'fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"'
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" {attrs}>{inner}</svg>\n'
        (icons_dir / f"{name}.svg").write_text(svg, encoding="utf-8")


def personalize_reference_html(source: str, name: str) -> str:
    if not name:
        return source
    safe_name = html.escape(name)
    initial = html.escape(first_initial(name))
    source = re.sub(r"(data-user-name[^>]*>)Алекс<", lambda m: m.group(1) + safe_name + "<", source)
    source = re.sub(r"(data-user-initial[^>]*>)А<", lambda m: m.group(1) + initial + "<", source)
    return source


def first_initial(text: str) -> str:
    return (list(text)[0] if text else "А").upper()


def write_reference(out_dir: Path, style, owner_name: str = ""):
    desk_base, desk_sections = extract_desktop_sections()
    mob_base, mob_sections = extract_mobile_sections()
    ref_dir = out_dir / "assets" / "reference"
    ref_dir.mkdir(parents=True, exist_ok=True)
    css = (
        "/* Exact winning-mockup reference CSS.\n"
        "   Desktop base + winning desktop section + mobile base + winning mobile section.\n"
        "   This is reference material; production code should use tokens.css + base.css. */\n\n"
        + desk_base
        + "\n"
        + desk_sections[style["id"]]
        + "\n\n/* ===== MOBILE BASE + WINNING MOBILE SECTION ===== */\n"
        + mob_base
        + "\n"
        + mob_sections[style["id"]]
    )
    (ref_dir / "reference.css").write_text(css, encoding="utf-8")

    desk_html = (ROOT / "site" / "mockups" / style["file"]).read_text(encoding="utf-8")
    desk_html = desk_html.replace('href="../styles/mockups.css"', 'href="reference.css"')
    (ref_dir / "desktop.html").write_text(personalize_reference_html(desk_html, owner_name), encoding="utf-8")

    mob_html = (ROOT / "site" / "mobile" / style["file"]).read_text(encoding="utf-8")
    mob_html = mob_html.replace('href="../styles/mobile.css"', 'href="reference.css"')
    (ref_dir / "mobile.html").write_text(personalize_reference_html(mob_html, owner_name), encoding="utf-8")


def md_escape(text: str) -> str:
    return str(text).replace("\n", " ").strip()


def build_skill_md(skill_name, style, runner, guide, name, manifest):
    t = guide["tokens"]
    lines = []
    desc = (
        f"Applies {name}'s chosen visual language — {style['title']} ({style['en']}) — whenever designing, "
        f"restyling, reviewing, or implementing a web or mobile interface for {name}. "
        "Use for pages, screens, dashboards, chat UIs, cards, forms and navigation. "
        "Triggers: дизайн, стиль, вёрстка, интерфейс, экран, страница, приложение, UI, design, style."
    )
    lines += [
        "---",
        f"name: {skill_name}",
        f"description: {json.dumps(desc, ensure_ascii=False)}",
        "---",
        "",
        f"# {skill_name} — {style['title']} design language",
        "",
    ]
    if manifest.get("selection") == "direct":
        lines.append(
            f"> Built for **{name}** from the **{style['title']}** ({style['en']}) style template, style #{style['id']:02d}. "
            f"Chosen directly by {name}; no tournament picks or scores were invented. Every new interface for {name} should be composed in this direction unless {name} explicitly chooses another."
        )
    else:
        lines.append(
            f"> Built for **{name}** from a 32-style taste playoff. Winner: **{style['title']}** ({style['en']}), style #{style['id']:02d}. "
            f"Final opponent: **{runner['title']}**. Every new interface for {name} should be composed in this direction unless {name} explicitly chooses another."
        )
    lines += [
        "",
        "## The direction",
        "",
        md_escape(guide["thesis"]),
        "",
        "### Signature moves",
        "",
    ]
    lines += [f"- {md_escape(p)}" for p in guide["principles"]]
    lines += [
        "",
        "## How to apply this skill",
        "",
        "1. Read this file and `assets/tokens.css`. Use `assets/base.css` (it imports the tokens) as the starting layer, or copy the `:root` block into the project.",
        "2. Load the typefaces listed under **Typography** (or keep the declared system stacks if no URL is given).",
        "3. Inspect `assets/reference/desktop.html` and `assets/reference/mobile.html` together with `assets/reference/reference.css`: they are the exact winning mockup and the visual source of truth.",
        "4. Compose the new screen from the tokens and the rules below. Do not fall back to generic Material / Bootstrap / default Apple styling.",
        "5. Verify at 1280–1440px and at 390px, then walk through the acceptance checklist. If something must bend, preserve the signature moves before anything else.",
        "",
        "## Tokens",
        "",
        "Full variables are in `assets/tokens.css` (and machine-readable in `assets/tokens.json`). Summary:",
        "",
        f"- **Canvas** `--dt-bg: {t['bg']}`; surface `{t['surface']}`; ink `{t['ink']}`; muted `{t['muted']}`; accent `{t['accent']}`; on-accent `{t['accent-ink']}`.",
    ]
    extras = []
    for key, value in t.items():
        if key in CORE_TOKEN_KEYS:
            continue
        if key in ("extra-1", "extra-2", "extra-3", "extra-4") or key not in {"soft", "gap", "focus", "divider", "mobile-h1", "mobile-body-size", "avatar-radius", "avatar-bg", "avatar-ink", "nav-border", "row-border", "check-border", "check-radius", "check-bg", "check-done", "primary-border", "ghost-border", "ghost-bg", "ghost-ink", "ghost-shadow", "primary-shadow", "input-border", "input-bg", "control-border", "bg-size", "btn-font", "soft"}:
            extras.append(f"`--dt-{key}: {value}`")
    if extras:
        lines.append("- **Additional tokens**: " + ", ".join(extras) + ".")
    if t.get("bg-image", "none") != "none":
        lines.append(f"- **Background art**: `background-image: {t['bg-image']}`" + (f"; `background-size: {t['bg-size']}`" if t.get("bg-size") else "") + ".")
    lines += [
        f"- **Typography**: display `{t['font-display']}`; body `{t['font-body']}`; mono/meta `{t['font-mono']}`; headings weight `{t['heading-weight']}`, tracking `{t['heading-tracking']}`, transform `{t['heading-transform']}`; body `{t['body-weight']}` at `{t['body-size']}`.",
        f"- **Shape**: card radius `{t['radius-card']}`, control radius `{t['radius-control']}`, chip radius `{t['radius-chip']}`.",
        f"- **Edges & depth**: card border `{t['border']}`; card shadow `{t['shadow-card']}`; control shadow `{t['shadow-control']}`; panel blur `{t['panel-blur']}`.",
    ]
    if t.get("soft"):
        lines.append(f"- **Soft/active tint**: `--dt-soft: {t['soft']}`.")
    lines += [
        "",
        "## Typography",
        "",
    ]
    for family, role, url in guide["fonts"]:
        if url:
            lines.append(f"- **{family}** — {role}. Load: {url}")
        else:
            lines.append(f"- **{family}** — {role}. System/installed stack, no web request.")
    lines += [
        "",
        f"Use `{t['font-display']}` for H1–H3, brand and numerals where specified; `{t['font-body']}` for running UI copy; `{t['font-mono']}` for timestamps, metadata, micro-labels and code. Keep the category intact — do not substitute a generic sans when the direction calls for serif, display or monospace.",
        "",
        "## Desktop / web rules",
        "",
    ]
    lines += [f"- {md_escape(x)}" for x in guide["web"]]
    lines += ["", "## Mobile rules (390×844 baseline)", ""]
    lines += [f"- {md_escape(x)}" for x in guide["mobile"]]
    lines += ["", "## Do", ""]
    lines += [f"- {md_escape(x)}" for x in guide["do"]]
    lines += ["", "## Don't", ""]
    lines += [f"- {md_escape(x)}" for x in guide["dont"]]
    lines += [
        "",
        "## Pitfalls & accessibility",
        "",
        md_escape(guide["pitfalls"]),
        "",
        "General baseline: body text contrast at least 4.5:1 (3:1 for large display type), visible keyboard focus on every control, at least 44×44px touch targets on phones, semantic HTML, reduced-motion media query for non-essential animation, and no state communicated by colour alone.",
        "",
        "## Assets in this skill",
        "",
        "- `assets/tokens.css` — ready-to-import custom properties (the source of truth).",
        "- `assets/tokens.json` — same tokens + typefaces + winner metadata for tools.",
        "- `assets/base.css` — starter primitives (`.dt-page`, `.dt-card`, `.dt-btn`, `.dt-input`, `.dt-list`, `.dt-bubble`, `.dt-tabbar`, …) driven by the tokens; safe starting layer for a new app or page.",
        "- `assets/icons.svg` and `assets/icons/*.svg` — the interface icon set used in the reference: spark, sun, tasks, calendar, note, sliders, search, bell, plus, send, mic, chevron, grid.",
        "- `assets/reference/desktop.html`, `assets/reference/mobile.html`, `assets/reference/reference.css` — self-contained winning mockups (open in a browser, 1280×840 and 390×844). Read these when a rule here feels abstract.",
        "- `references/design-styles.md` — the primary-source style catalogue behind the tournament.",
        "- `manifest.json` — winner, owner, final score path, confidence summary and per-pick records.",
        "",
        "## Acceptance checklist",
        "",
        f"- [ ] The screen reads as **{style['title']}** at a glance — its thesis is visible, not just a similar palette: {md_escape(guide['thesis'])}",
        f"- [ ] Typefaces and category match: display `{t['font-display']}`, body `{t['font-body']}`, mono/meta `{t['font-mono']}`; heading weight/tracking/transform follow the tokens.",
        f"- [ ] Palette roles match tokens: canvas `{t['bg']}`, surface `{t['surface']}`, ink `{t['ink']}`, accent `{t['accent']}`; extra accents stay secondary.",
        f"- [ ] Shape and depth match: radius card `{t['radius-card']}`, control `{t['radius-control']}`, chip `{t['radius-chip']}`; border/shadow/blur stay within the token definitions.",
    ]
    for p in guide["principles"]:
        lines.append(f"- [ ] Signature move present: {md_escape(p)}")
    lines += [
        "- [ ] Desktop/web rules and mobile rules above were both considered; mobile layout was checked around 390px.",
        "- [ ] Focus visible, colour contrast checked, tap targets ≥44px, no colour-only state, reduced-motion safe.",
        f"- [ ] Specific pitfall reviewed: {md_escape(guide['pitfalls'])}",
        "",
        "## Sources & provenance",
        "",
        f"- Winning style sources: {md_escape(style['source'])}.",
        "- Full research note: `references/design-styles.md` (primary-source catalogue; see Appendix A for styles added beyond the 48 catalogued entries).",
    ]
    if manifest.get("selection") == "direct":
        lines.append(
            f"- Selected directly by {name} as the **{style['title']}** style template; no tournament export or pick history was used."
        )
    else:
        lines.append(
            f"- Selected by {name}; tournament export completed {manifest['tournament']['completedAt'] or 'unknown time'} with {manifest['tournament']['totalPicks']}/31 picks ({manifest['tournament']['confidence']['unsure']} marked unsure)."
        )
    lines += [
        f"- Skill generated by `tools/build_skill.py` on {manifest['generatedAt']}. Re-run it from the repository after another choice.",
        "",
    ]
    return "\n".join(lines)


def resolve_style(styles, selector: str):
    raw = str(selector or "").strip()
    if not raw:
        raise ValueError("Empty style selector.")
    if raw.isdigit():
        style = styles.get(int(raw))
        if style:
            return style
        raise ValueError(f"Style number must be between 1 and 32 (got {raw}).")
    key = raw.casefold()
    exact = [
        s for s in styles.values()
        if key in {s["slug"].casefold(), s["en"].casefold(), s["title"].casefold()}
    ]
    if len(exact) == 1:
        return exact[0]
    loose = [
        s for s in styles.values()
        if key in s["title"].casefold() or key in s["en"].casefold() or key in s["slug"].casefold()
    ]
    if len(loose) == 1:
        return loose[0]
    if len(loose) > 1:
        names = ", ".join(f"{s['id']}:{s['slug']}" for s in loose)
        raise ValueError(f"Style selector '{selector}' is ambiguous. Candidates: {names}. Pass a number or exact slug.")
    raise ValueError(f"Unknown style '{selector}'. Use a number 1-32, a slug (e.g. glassmorphism), or a title.")


def build(export_path, out_dir: Path, name_override, skill_name: str, force: bool, style_selector=None):
    data_meta = json.loads((ROOT / "site" / "styles.json").read_text(encoding="utf-8"))
    styles = {s["id"]: s for s in data_meta["styles"]}
    seeds = data_meta["seeds"]

    name_from_export = ""
    picks = []
    loser = None
    if style_selector:
        if export_path is not None:
            raise ValueError("Pass either a tournament export or --style, not both. A direct style choice must not masquerade as tournament data.")
        winner = resolve_style(styles, style_selector)
        selection = "direct"
    else:
        if export_path is None:
            raise ValueError("Provide a tournament export path or --style.")
        data = json.loads(Path(export_path).read_text(encoding="utf-8"))
        if isinstance(data, list):
            raise ValueError("This looks like a raw picks array. Pass the JSON downloaded by the tournament's Экспорт button.")
        picks = validate_picks(data.get("picks"), seeds, styles)
        if len(picks) != TOTAL_MATCHES:
            raise ValueError(
                f"Tournament is incomplete: {len(picks)}/31 picks. Finish all rounds, export the final JSON, then build the skill. "
                "You can resume an export with Импорт on the site, or use --style for a direct style choice."
            )
        final = picks[TOTAL_MATCHES - 1]
        winner = styles[final["winner"]]
        loser = styles[final["loser"]]
        selection = "tournament"
        name_from_export = (data.get("participant") or {}).get("name") or data.get("userName") or data.get("name") or ""

    if winner["id"] not in GUIDES:
        raise ValueError(f"No design guide for style #{winner['id']}.")
    guide = dict(GUIDES[winner["id"]])
    guide["_title"] = winner["title"]
    name = sanitize_name(name_override) or sanitize_name(name_from_export) or "the user"

    out_dir = out_dir.resolve()
    if out_dir.exists():
        manifest_app = None
        try:
            manifest_app = json.loads((out_dir / "manifest.json").read_text(encoding="utf-8")).get("app")
        except Exception:
            pass
        if manifest_app == "design-taste.skill" or force:
            shutil.rmtree(out_dir)
        else:
            raise FileExistsError(f"{out_dir} already exists and is not a generated skill; pass --force to replace it.")
    out_dir.parent.mkdir(parents=True, exist_ok=True)

    completed_at = picks[-1].get("pickedAt") if picks else None
    confidence = {
        "confident": sum(1 for p in picks if p["confidence"] == "confident"),
        "unsure": sum(1 for p in picks if p["confidence"] == "unsure"),
    }
    tournament = None
    if selection == "tournament":
        tournament = {
            "sourceExport": Path(export_path).name,
            "completed": True,
            "totalPicks": TOTAL_MATCHES,
            "completedAt": completed_at,
            "confidence": confidence,
            "picks": [
                {k: p[k] for k in ("round", "match", "winner", "loser", "confidence", "pickedAt")}
                for p in picks
            ],
        }
    manifest = {
        "app": "design-taste.skill",
        "schema": 1,
        "generatedAt": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "skillName": skill_name,
        "selection": selection,
        "owner": {"name": name},
        "winner": {k: winner[k] for k in ("id", "slug", "title", "en", "family", "blurb", "source")},
        "runnerUp": ({k: loser[k] for k in ("id", "slug", "title", "en")} if loser else None),
        "tournament": tournament,
        "styleSelector": (str(style_selector) if selection == "direct" else None),
        "tokens": guide["tokens"],
    }

    with tempfile.TemporaryDirectory(prefix=".design-taste-skill-", dir=str(out_dir.parent)) as td:
        tmp = Path(td) / "skill"
        (tmp / "assets" / "reference").mkdir(parents=True, exist_ok=True)
        (tmp / "references").mkdir(parents=True, exist_ok=True)

        (tmp / "assets" / "tokens.css").write_text(tokens_css(guide), encoding="utf-8")
        tokens_json = {
            "app": "design-taste.skill",
            "owner": name,
            "selection": selection,
            "winner": manifest["winner"],
            "tokens": guide["tokens"],
            "fonts": [{"family": f, "role": r, "url": u} for f, r, u in guide["fonts"]],
        }
        (tmp / "assets" / "tokens.json").write_text(json.dumps(tokens_json, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        shutil.copyfile(TOOLS_DIR / "skill_base.css", tmp / "assets" / "base.css")
        write_icons(tmp)
        write_reference(tmp, winner, name)
        shutil.copyfile(ROOT / "research" / "design-styles.md", tmp / "references" / "design-styles.md")
        (tmp / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (tmp / "SKILL.md").write_text(build_skill_md(skill_name, winner, loser, guide, name, manifest), encoding="utf-8")
        shutil.move(str(tmp), str(out_dir))
    return out_dir, manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("export", nargs="?", help="Path to the JSON downloaded by the tournament's Экспорт button. Omit when using --style.")
    parser.add_argument("--style", help="Choose a style template directly by number, slug or title (e.g. 17, glassmorphism, 'Глассморфизм') instead of a tournament export.")
    parser.add_argument("--out", help="Output skill directory. Default: dist/<skill-name>")
    parser.add_argument("--name", help="Owner name override (otherwise read from export.participant.name).")
    parser.add_argument("--skill-name", default="design-taste", help="Skill name and installed folder name (default: design-taste).")
    parser.add_argument("--install", action="store_true", help="Install to <skills-dir>/<skill-name> instead of dist/.")
    parser.add_argument("--skills-dir", default="~/.config/opencode/skills", help="Root skills folder used with --install.")
    parser.add_argument("--force", action="store_true", help="Replace an existing folder that is not a generated skill.")
    args = parser.parse_args()

    if not re.match(r"^[a-z0-9][a-z0-9-]*$", args.skill_name):
        parser.error("--skill-name must be lowercase letters, digits and hyphens.")
    if not args.export and not args.style:
        parser.error("Pass a tournament export JSON or --style <number|slug|title>.")
    if args.export and args.style:
        parser.error("Pass either a tournament export or --style, not both: a direct choice must not be recorded as tournament picks.")

    export_path = None
    if args.export:
        export_path = Path(args.export).expanduser().resolve()
        if not export_path.exists():
            parser.error(f"Export file not found: {export_path}")
    if args.install:
        out_dir = Path(args.skills_dir).expanduser().resolve() / args.skill_name
    elif args.out:
        out_dir = Path(args.out).expanduser()
    else:
        out_dir = ROOT / "dist" / args.skill_name

    try:
        result_dir, manifest = build(export_path, out_dir, args.name, args.skill_name, args.force, args.style)
    except Exception as exc:
        print(f"build_skill: {exc}", file=sys.stderr)
        sys.exit(1)

    print(f"Built skill: {result_dir}")
    print(f"  owner:   {manifest['owner']['name']}")
    print(f"  style:   #{manifest['winner']['id']:02d} {manifest['winner']['title']} ({manifest['winner']['en']})")
    if manifest["selection"] == "direct":
        print(f"  source:  direct style choice ({manifest.get('styleSelector')}); no tournament picks recorded")
    else:
        print(f"  picks:   {manifest['tournament']['totalPicks']}/31, unsure: {manifest['tournament']['confidence']['unsure']}")
    print("  files:   SKILL.md, manifest.json, assets/{tokens.css,tokens.json,base.css,icons*,reference/*}, references/design-styles.md")
    if args.install:
        print("Installed. An OpenCode agent will pick it up from the skills directory on the next session (or reload skills).")


if __name__ == "__main__":
    main()
