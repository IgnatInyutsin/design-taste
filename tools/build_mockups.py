#!/usr/bin/env python3
"""Generate the 32 static mockup pages and the shared front-end data file.

Every mockup uses the same canonical Russian content for a small personal
assistant service called "Маяк". Only the visual language changes.
"""
from __future__ import annotations

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "site" / "mockups"

# id, slug, title, short blurb shown on the tournament site, family, primary source hint, direction
STYLES = [
    dict(id=1, slug="swiss", title="Швейцарская типографика", en="International Typographic Style",
         blurb="Сетка, асимметрия, безличный гротеск и один красный акцент.",
         family="Модернизм", source="Josef Müller-Brockmann, Grid Systems in Graphic Design; Museum für Gestaltung Zürich"),
    dict(id=2, slug="bauhaus", title="Баухаус", en="Bauhaus",
         blurb="Первичные цвета, круг, квадрат и треугольник, геометрия как язык.",
         family="Модернизм", source="bauhaus-dessau.de; Bauhaus-Archiv"),
    dict(id=3, slug="de-stijl", title="Де Стейл", en="De Stijl / Neoplasticism",
         blurb="Только чёрные линии, белое поле и три первичных цвета.", family="Модернизм",
         source="Tate, De Stijl; Mondrian, Neo-Plasticism"),
    dict(id=4, slug="constructivism", title="Конструктивизм", en="Russian Constructivism",
         blurb="Диагональ, красно-чёрный, плакатная типографика и монтаж.", family="Модернизм",
         source="MoMA, Constructivism; Rodchenko & Mayakovsky"),
    dict(id=5, slug="braun", title="Браун / Ульмская школа", en="Braun / Ulm School functionalism",
         blurb="Сдержанный серый, оранжевый акцент, ясность функции без декора.",
         family="Функционализм", source="Dieter Rams, Ten Principles for Good Design; Vitsœ"),
    dict(id=6, slug="editorial", title="Редакционный глянец", en="Editorial magazine design",
         blurb="Крупная серифная типографика, буквица, колонки и воздух.", family="Печать / редакционное",
         source="Print magazine tradition; Eye Magazine"),
    dict(id=7, slug="japanese-ma", title="Японский минимализм", en="Japanese minimalism / ma",
         blurb="Пустота как содержание, тонкие линии, маленький киноварный акцент.", family="Минимализм",
         source="Japan House; Kenya Hara, Designing Design"),
    dict(id=8, slug="wabi-sabi", title="Ваби-саби", en="Wabi-sabi",
         blurb="Землистые оттенки, асимметрия, рукотворная неровность и тишина.", family="Органика",
         source="Leonard Koren, Wabi-Sabi for Artists, Designers, Poets & Philosophers"),
    dict(id=9, slug="web-brutalism", title="Веб-брутализм", en="Web brutalism",
         blurb="Сырой HTML, Times и Courier, синие ссылки, нарочито грубая структура.", family="Цифровой протест",
         source="Pascal Deville, Brutalist Websites; Web Design Museum"),
    dict(id=10, slug="neo-brutalism", title="Нео-брутализм", en="Neo-brutalism",
         blurb="Толстые чёрные обводки, жёсткие тени, кислотный фон и жирный гротеск.", family="Цифровой протест",
         source="Gumroad redesign case study (2021); trends.pdf by Michal Malewicz"),
    dict(id=11, slug="terminal", title="Терминал", en="Terminal / TUI",
         blurb="Чёрный экран, фосфорно-зелёный моноширинный шрифт, ASCII-рамки.", family="Ретро-компьютер",
         source="VT100 / ANSI escape standards; DEC documentation"),
    dict(id=12, slug="pixel-8bit", title="Пиксель-арт 8-бит", en="Pixel art / 8-bit",
         blurb="Точечный шрифт, квадратные спрайты, минимум цветов, игровой интерфейс.", family="Ретро-компьютер",
         source="Nintendo Entertainment System palette docs; Press Start 2P specimen"),
    dict(id=13, slug="vaporwave", title="Вейпорвейв", en="Vaporwave",
         blurb="Закатный градиент, неоновая сетка, розовый хром и ностальгия по 80-м.", family="Ретро-футуризм",
         source="Vaporwave aesthetics (2010s internet); V&A Museum, Vaporwave"),
    dict(id=14, slug="frutiger-aero", title="Frutiger Aero", en="Frutiger Aero / Y2K gloss",
         blurb="Глянцевые капли, небо, вода, стекло и доброжелательный округлый интерфейс.", family="Ретро-футуризм",
         source="Frutiger Aero, design archive / Visual style archive"),
    dict(id=15, slug="skeuomorphism", title="Скевоморфизм iOS 6", en="Skeuomorphism (early iOS)",
         blurb="Тиснёная кожа, дерево, глянцевые кнопки и объемные переключатели.", family="Материальность",
         source="Apple iOS Human Interface Guidelines (era iOS 6)"),
    dict(id=16, slug="neumorphism", title="Неуморфизм", en="Neumorphism / soft UI",
         blurb="Монохромная поверхность, из которой мягко «выдавлены» элементы.", family="Материальность",
         source="Michal Malewicz, Neumorphism in user interfaces (2020)"),
    dict(id=17, slug="glassmorphism", title="Глассморфизм", en="Glassmorphism",
         blurb="Матовое стекло, размытый фон, тонкие светлые границы и глубина.", family="Материальность",
         source="Microsoft Windows Aero / Fluent acrylic; CSS backdrop-filter"),
    dict(id=18, slug="bloomberg", title="Биржевой терминал", en="Data-dense terminal aesthetic",
         blurb="Чёрный фон, янтарные цифры, плотные строки, моно-подписи и тикеры.", family="Данные / плотность",
         source="Bloomberg Terminal; Microsoft Fluent 'data-dense' guidance"),
    dict(id=19, slug="material-3", title="Material Design 3", en="Material Design 3",
         blurb="Тональные пастельные поверхности, крупные радиусы, пилюли, Roboto-подобный набор.", family="Дизайн-системы",
         source="m3.material.io, Material Design 3 documentation"),
    dict(id=20, slug="apple-hig", title="Apple HIG", en="Apple Human Interface Guidelines",
         blurb="Чистый светлый холст, синий акцент, скруглённые панели, ясная иерархия.", family="Дизайн-системы",
         source="developer.apple.com/design/human-interface-guidelines"),
    dict(id=21, slug="windows-95", title="Windows 95", en="Windows 95 retro desktop",
         blurb="Бирюзовый рабочий стол, серые окна с фасками, пиксельные иконки.", family="Ретро-компьютер",
         source="Microsoft Windows 95 user interface Gallery; Computing History"),
    dict(id=22, slug="ibm-carbon", title="IBM Carbon", en="IBM Carbon Design System",
         blurb="Белый и серый, IBM Plex, синий 60, прямые углы и модульная сетка.", family="Дизайн-системы",
         source="carbondesignsystem.com"),
    dict(id=23, slug="gov-uk", title="GOV.UK", en="GOV.UK Design System",
         blurb="Предельно честный интерфейс: чёрный текст, синие ссылки, без украшений.", family="Дизайн-системы",
         source="design-system.service.gov.uk"),
    dict(id=24, slug="linear", title="Linear / тёмный SaaS", en="Linear-style dark product UI",
         blurb="Почти чёрный холст, тонкие светящиеся границы, лиловый луч и плотные панели.", family="Дизайн-системы",
         source="linear.app / Linear method & UI release notes"),
    dict(id=25, slug="memphis", title="Мемфис", en="Memphis Milano / 1980s postmodernism",
         blurb="Зигзаги, терраццо, неожиданные цвета и весёлые геометрические пазлы.", family="Постмодернизм",
         source="Memphis Milano archive; Vitra Design Museum"),
    dict(id=26, slug="risograph", title="Ризограф / зин", en="Risograph / zine print",
         blurb="Флуоресцентные розовый и синий, зерно, несовпадение красок, коллаж.", family="Печать / зин",
         source="Risograph printing guides; Stencil Wiki"),
    dict(id=27, slug="broadsheet", title="Газетная полоса", en="Broadsheet newspaper",
         blurb="Газетная бумага, готическая шапка, колонки, жирные линейки и заметки.", family="Печать / редакционное",
         source="Broadsheet typography; Newseum newspaper front pages archive"),
    dict(id=28, slug="blueprint", title="Чертёж / blueprint", en="Blueprint / technical drawing",
         blurb="Синяя миллиметровка, белые контуры, размеры, выноски и техно-подписи.", family="Техническая эстетика",
         source="Blueprint reproduction history; ISO 128 technical drawing standards"),
    dict(id=29, slug="cyberpunk", title="Киберпанк", en="Cyberpunk interface",
         blurb="Ночной город, кислотные розовый и циан, глитч, угловатые панели.", family="Ретро-футуризм",
         source="William Gibson, Neuromancer; Blade Runner production design"),
    dict(id=30, slug="comic-pop", title="Комикс / поп-арт", en="Comic book / pop art",
         blurb="Толстые контуры, жёлтые и красные плашки, растровые точки и звукоподражания.", family="Поп / игра",
         source="Roy Lichtenstein, pop art; comic-book lettering tradition"),
    dict(id=31, slug="art-deco", title="Ар-деко", en="Art Deco",
         blurb="Симметрия, золото, тёмно-изумрудный, веера, зиккурат и тонкие линии.", family="Исторические стили",
         source="Victoria and Albert Museum, Art Deco; Met Museum Heilbrunn Timeline"),
    dict(id=32, slug="claymorphism", title="Клейморфизм", en="Claymorphism",
         blurb="Объёмные пастельные «пластилиновые» блоки с мягкими бликами и тенями.", family="Материальность",
         source="Michal Malewicz, Claymorphism (2022)"),
]

# First round pairings: contrasts are deliberate. Order of pairs = bracket order.
PAIRS = [
    (1, 32), (2, 8), (3, 13), (4, 7), (5, 30), (6, 28), (9, 20), (10, 23),
    (11, 31), (12, 19), (14, 22), (15, 24), (16, 27), (17, 26), (18, 25), (21, 29),
]
SEEDS = [sid for pair in PAIRS for sid in pair]

PALETTE = {
    1: ("#f4f2ed", "#111111", "#e3261c"), 2: ("#f3ead8", "#141414", "#e63323"),
    3: ("#f7f4ec", "#101010", "#e5302a"), 4: ("#efe6d5", "#161210", "#d62d22"),
    5: ("#e9e7e1", "#2b2b29", "#f05a1a"), 6: ("#f4efe6", "#1b1815", "#c84a32"),
    7: ("#f2eee6", "#2b2925", "#b5452f"), 8: ("#e7dfd1", "#37322b", "#8c6a4f"),
    9: ("#ffffff", "#000000", "#0000ee"), 10: ("#ffd84d", "#111111", "#ff6fa8"),
    11: ("#050a06", "#5dff8a", "#b6ffcd"), 12: ("#0c1445", "#f7f3e8", "#ffcc33"),
    13: ("#2a1454", "#ff71ce", "#01cdfe"), 14: ("#c9f1ff", "#0b5c8a", "#37b9f1"),
    15: ("#d8c3a0", "#3a2a1c", "#8c5a33"), 16: ("#dfe5ec", "#333c48", "#6d7c90"),
    17: ("#151829", "#ffffff", "#a78bfa"), 18: ("#090b0d", "#ffb000", "#e8e8e8"),
    19: ("#f6ecfa", "#231a2b", "#7b4bc9"), 20: ("#f5f5f7", "#1d1d1f", "#0071e3"),
    21: ("#008080", "#c0c0c0", "#000080"), 22: ("#ffffff", "#161616", "#0f62fe"),
    23: ("#ffffff", "#0b0c0c", "#1d70b8"), 24: ("#0a0a0f", "#f2f0ff", "#8b7cff"),
    25: ("#fef3d8", "#111111", "#ff4f79"), 26: ("#f4f0e6", "#1c1b22", "#ff4d8d"),
    27: ("#e9e2d0", "#171512", "#8b1e1e"), 28: ("#0d3b7a", "#e8f1ff", "#7fc8ff"),
    29: ("#090015", "#ff2bd6", "#37f7ff"), 30: ("#ffe14a", "#111111", "#ef3e36"),
    31: ("#0d1f1b", "#e8c77a", "#d9b25f"), 32: ("#e8e3ff", "#4a3d8f", "#a490ff"),
}

for s in STYLES:
    s["file"] = f"{s['id']:02d}-{s['slug']}.html"
    s["bg"], s["ink"], s["accent"] = PALETTE[s["id"]]

ICON = {
    "spark": '<path d="M12 1.8c.7 5.4 4.8 9.5 10.2 10.2-5.4.7-9.5 4.8-10.2 10.2C11.3 16.8 7.2 12.7 1.8 12 7.2 11.3 11.3 7.2 12 1.8Z" fill="currentColor" stroke="none"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
    "tasks": '<rect x="4" y="4" width="16" height="16" rx="2"/><path d="m8 12 3 3 5-6"/>',
    "calendar": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M16 3v4M8 3v4M3 11h18"/>',
    "note": '<path d="M6 3h9l4 4v14H6z"/><path d="M14 3v5h5M9.5 12h5M9.5 16h5"/>',
    "sliders": '<path d="M4 6h10M18 6h2M4 12h4M12 12h8M4 18h12"/><circle cx="16" cy="6" r="2"/><circle cx="10" cy="12" r="2"/><circle cx="18" cy="18" r="2"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/>',
    "bell": '<path d="M6 9a6 6 0 0 1 12 0c0 7 3 7 3 9H3c0-2 3-2 3-9ZM10 21h4"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "send": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "mic": '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/>',
    "chevron": '<path d="m9 6 6 6-6 6"/>',
    "grid": '<rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/>',
}


PERSONALIZE_SCRIPT = """<script>
(function () {
  try {
    var raw = new URLSearchParams(location.search).get('name');
    if (!raw) return;
    var name = raw.replace(/[\\u0000-\\u001f\\u007f]/g, ' ').replace(/\\s+/g, ' ').trim().slice(0, 24);
    if (!name) return;
    var initial = Array.from(name)[0].toUpperCase();
    document.querySelectorAll('[data-user-name]').forEach(function (el) { el.textContent = name; });
    document.querySelectorAll('[data-user-initial]').forEach(function (el) { el.textContent = initial; });
  } catch (err) { /* personalization is optional */ }
})();
</script>
"""


def icon(name: str, cls: str = "ico") -> str:
    return f'<svg class="{cls}" aria-hidden="true"><use href="#i-{name}"></use></svg>'


def sprite() -> str:
    syms = "".join(
        f'<symbol id="i-{k}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{v}</symbol>'
        for k, v in ICON.items()
    )
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="0" height="0" style="position:absolute;overflow:hidden" aria-hidden="true">{syms}</svg>'


def nav_item(name: str, label: str, active: bool = False, count: str = "") -> str:
    cnt = f'<span class="nav-count">{count}</span>' if count else ""
    return f'<a class="nav-item{" is-active" if active else ""}" href="#"><span class="nav-ico">{icon(name)}</span><span class="nav-label">{label}</span>{cnt}</a>'


BODY = """
<div class="ornament" aria-hidden="true"><span></span><span></span><span></span></div>

<div class="shell">
  <aside class="side">
    <div class="brand">
      <span class="brand-mark">{spark}</span>
      <span class="brand-text">
        <span class="brand-name">Маяк</span>
        <span class="brand-sub">личный помощник</span>
      </span>
    </div>

    <nav class="nav" aria-label="Разделы">
      {nav_today}
      {nav_tasks}
      {nav_calendar}
      {nav_notes}
      {nav_settings}
    </nav>

    <div class="side-foot">
      <div class="profile">
        <span class="avatar" data-user-initial>А</span>
        <span class="profile-text"><strong data-user-name>Алекс</strong><span>Личный план</span></span>
      </div>
      <div class="meter-label"><span>Загрузка дня</span><span>62%</span></div>
      <div class="meter"><i style="width:62%"></i></div>
    </div>
  </aside>

  <main class="main">
    <header class="top">
      <div class="top-date">{sun} Среда, 14 октября</div>
      <div class="top-actions">
        <button class="icon-btn" aria-label="Поиск">{search}</button>
        <button class="icon-btn bell" aria-label="Уведомления">{bell}<span class="dot"></span></button>
        <button class="btn btn-primary">{plus} Новая задача</button>
      </div>
    </header>

    <section class="hero">
      <div class="hero-copy">
        <p class="eyebrow">Доброе утро</p>
        <h1><span data-user-name>Алекс</span>, сегодня <em>спокойный</em> день.</h1>
        <p class="lede">Три встречи, два дедлайна. Свободное окно с 16:00 до 18:00 — могу разобрать входящие.</p>
      </div>
      <div class="hero-chat" aria-label="Диалог с ассистентом">
        <div class="bubble bubble-user">Разбери входящие после обеда</div>
        <div class="bubble bubble-assistant"><span class="ai-mark">{spark}</span><span>Хорошо. Напомню в 14:00 и покажу, что требует ответа.</span></div>
      </div>
    </section>

    <div class="content">
      <section class="panel schedule">
        <header class="panel-head">
          <h2>Расписание</h2>
          <span class="panel-meta">4 события</span>
        </header>
        <ol class="timeline">
          <li class="is-now">
            <time>10:00</time>
            <div class="event-body"><strong>Созвон с командой</strong><span>30 минут · видеовстреча</span></div>
            <span class="tag">Сейчас</span>
          </li>
          <li>
            <time>12:30</time>
            <div class="event-body"><strong>Обед с Анной</strong><span>Кафе «Полдень»</span></div>
          </li>
          <li>
            <time>15:00</time>
            <div class="event-body"><strong>Отчёт для клиента</strong><span>Дедлайн · осталось 4 часа</span></div>
          </li>
          <li>
            <time>17:00</time>
            <div class="event-body"><strong>Свободное окно</strong><span>Разобрать входящие</span></div>
          </li>
        </ol>
      </section>

      <section class="panel tasks">
        <header class="panel-head">
          <h2>Задачи</h2>
          <span class="panel-meta">3 из 7</span>
        </header>
        <ul class="task-list">
          <li class="is-done"><button class="check" aria-label="Готово"></button><span class="task-body"><strong>Оплатить интернет</strong><span>выполнено</span></span></li>
          <li><button class="check" aria-label="Отметить выполненным"></button><span class="task-body"><strong>Ответить Сергею</strong><span class="due">до 13:00</span></span></li>
          <li><button class="check" aria-label="Отметить выполненным"></button><span class="task-body"><strong>Проверить договор</strong><span class="due">сегодня</span></span></li>
          <li><button class="check" aria-label="Отметить выполненным"></button><span class="task-body"><strong>Забронировать билеты</strong><span class="due">пятница</span></span></li>
        </ul>
        <form class="quick-add" action="#" method="get"><span class="plus">{plus}</span><input type="text" placeholder="Добавить задачу…" aria-label="Новая задача"></form>
      </section>

      <section class="panel chat-card">
        <header class="panel-head">
          <h2>Маяк</h2>
          <span class="status"><i></i>на связи</span>
        </header>
        <div class="chat-log">
          <div class="msg msg-user">Что у меня сегодня?</div>
          <div class="msg msg-ai">Три встречи и два дедлайна. До 11:00 лучше не отвлекаться — я соберу письма к обеду.</div>
        </div>
        <div class="chips">
          <button type="button">Что важного?</button>
          <button type="button">Перенести созвон</button>
          <button type="button">Разбери почту</button>
        </div>
        <form class="ask" action="#" method="get">
          <span class="ask-ico">{spark}</span>
          <input type="text" placeholder="Спросить Маяк…" aria-label="Спросить Маяк">
          <button type="submit" aria-label="Отправить">{send}</button>
        </form>
      </section>
    </div>
  </main>
</div>
"""


def page_for(style: dict) -> str:
    body = BODY.format(
        spark=icon("spark", "ico ico-spark"),
        nav_today=nav_item("sun", "Сегодня", True),
        nav_tasks=nav_item("tasks", "Задачи", False, "3"),
        nav_calendar=nav_item("calendar", "Календарь"),
        nav_notes=nav_item("note", "Заметки"),
        nav_settings=nav_item("sliders", "Настройки"),
        sun=icon("sun", "ico ico-date"),
        search=icon("search"),
        bell=icon("bell"),
        plus=icon("plus", "ico ico-plus"),
        send=icon("send", "ico ico-send"),
    )
    return f"""<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(style['title'])} — Маяк</title>
<link rel="icon" href="data:,">
<link rel="stylesheet" href="../styles/mockups.css">
</head>
<body class="mockup s{style['id']:02d}">
{sprite()}
{body}
{PERSONALIZE_SCRIPT}</body>
</html>
"""


SOURCES = {
    1: "MoMA, The New Typography; Josef Müller-Brockmann, Grid Systems in Graphic Design",
    2: "Bauhaus-Archiv, 14 Years of Bauhaus; The Met, The Bauhaus 1919–1933",
    3: "Tate, De Stijl; Tate, Neo-Plasticism",
    4: "Tate, Constructivism; MoMA, Engineer, Agitator, Constructor",
    5: "HfG-Archiv Ulm; Vitsœ, Dieter Rams: Ten Principles for Good Design",
    6: "Vignelli Canon (RIT Vignelli Center); Eye Magazine",
    7: "Ryōhin Keikaku / MUJI, The Art of Simple Design; Kenya Hara, Designing Design",
    8: "The Met, The Japanese Tea Ceremony; Stanford Encyclopedia of Philosophy, Japanese Aesthetics",
    9: "Brutalist Websites (Pascal Deville); Adobe Blog, Brutalist Web Designers (2016)",
    10: "NN/g, Neobrutalism; Hype4 (Michal Malewicz); Gumroad redesign (2021)",
    11: "VT100 User Guide; ECMA-48",
    12: "Atari 2600 Stella Guide (1979); PICO-8 manual",
    13: "Adam Harper on vaporwave (2012); CARI, Corporate Vaporwave",
    14: "CARI, Frutiger Aero; CARI team notes",
    15: "Apple Human Interface Guidelines (1992); iOS 6-era interface",
    16: "Michal Malewicz, Neumorphism in User Interfaces (Hype4)",
    17: "Michal Malewicz, Glassmorphism in User Interfaces (Hype4); Microsoft Acrylic docs",
    18: "Bloomberg, How Bloomberg Keeps the Terminal Cutting Edge (2022); Terminal UX design",
    19: "m3.material.io — Color system, Typography, Shape",
    20: "developer.apple.com/design/human-interface-guidelines — Typography, Materials",
    21: "Microsoft Windows Interface Guidelines (1995); Matt Pietrek / Inside Windows 95",
    22: "carbondesignsystem.com — 2x Grid, Typography, Color",
    23: "design-system.service.gov.uk — Typeface, Colour, Paragraphs; Government Design Principles",
    24: "Linear, How we redesigned the Linear UI, part II (2024); Linear Method",
    25: "Memphis Milano, History; Design Museum, Memphis",
    26: "RISO UK, Risograph creative; Quentin Blake Centre, Risograph glossary",
    27: "The New York Times, Building the Front Page (2014); 2003 typographic redesign",
    28: "PSAP, Architectural Drawings reproduction; ISO 128-1 / ISO 128-2",
    29: "Henry Jenkins, MIT, Cyberpunk; V&A, Cyberpunk ensemble (1991) — Appendix A",
    30: "Tate, Comic strip art; Tate, WOW! Pop art",
    31: "The Met, French Art Deco; V&A, An Introduction to Art Deco",
    32: "Michal Malewicz, Claymorphism in User Interfaces (Hype4) — Appendix A",
}
for _s in STYLES:
    _s["source"] = SOURCES[_s["id"]]


MOBILE_BODY = """
<div class="phone">
  <div class="m-status"><span>9:41</span><span class="m-sys"><b class="bars"><i></i><i></i><i></i><i></i></b><b class="wifi"></b><b class="batt"></b></span></div>
  <header class="m-head">
    <div class="m-brand">
      <span class="brand-mark">{spark}</span>
      <span class="m-brand-text"><strong>Маяк</strong><small>личный помощник</small></span>
    </div>
    <button class="m-avatar" data-user-initial aria-label="Профиль">А</button>
  </header>

  <main class="m-main">
    <section class="m-hero">
      <p class="m-kicker">Среда, 14 октября</p>
      <h1>Доброе утро,<br><span data-user-name>Алекс</span>.</h1>
      <p class="m-sub">Сегодня <em>спокойный</em> день: три встречи и два дедлайна.</p>
    </section>

    <section class="m-ai-card">
      <div class="m-ai-head"><span class="m-ai-mark">{spark}</span><strong>Маяк</strong><span class="m-online"><i></i>на связи</span></div>
      <p class="m-ai-text">Свободное окно с 16:00 до 18:00. Разобрать входящие?</p>
      <div class="m-actions">
        <button class="m-primary-btn" type="button">Да, разбери</button>
        <button class="m-ghost-btn" type="button">Позже</button>
      </div>
    </section>

    <section class="m-block m-schedule">
      <div class="m-block-head"><h2>Расписание</h2><span>4 события</span></div>
      <ul class="m-events">
        <li class="is-now"><time>10:00</time><div><strong>Созвон с командой</strong><span>30 минут · видеовстреча</span></div><b>Сейчас</b></li>
        <li><time>12:30</time><div><strong>Обед с Анной</strong><span>Кафе «Полдень»</span></div></li>
        <li><time>15:00</time><div><strong>Отчёт для клиента</strong><span>Дедлайн · осталось 4 часа</span></div></li>
        <li><time>17:00</time><div><strong>Свободное окно</strong><span>Разобрать входящие</span></div></li>
      </ul>
    </section>

    <section class="m-block m-tasks">
      <div class="m-block-head"><h2>Задачи</h2><span>3 из 7</span></div>
      <ul class="m-task-list">
        <li class="is-done"><button class="m-check" aria-label="Готово"></button><div><strong>Оплатить интернет</strong><span>выполнено</span></div></li>
        <li><button class="m-check" aria-label="Отметить выполненным"></button><div><strong>Ответить Сергею</strong><span>до 13:00</span></div></li>
        <li><button class="m-check" aria-label="Отметить выполненным"></button><div><strong>Проверить договор</strong><span>сегодня</span></div></li>
        <li><button class="m-check" aria-label="Отметить выполненным"></button><div><strong>Забронировать билеты</strong><span>пятница</span></div></li>
      </ul>
    </section>

    <div class="m-quick">
      <span class="m-ai-mark small">{spark}</span>
      <span class="m-quick-text">Спросить Маяк…</span>
      <button type="button" aria-label="Голосовой ввод">{mic}</button>
    </div>
  </main>

  <nav class="m-tabbar" aria-label="Навигация">
    <a class="is-active" href="#">{nav_today}<span>Сегодня</span></a>
    <a href="#">{nav_tasks}<span>Задачи</span><b>3</b></a>
    <a href="#">{nav_calendar}<span>Календарь</span></a>
    <a href="#">{nav_notes}<span>Заметки</span></a>
  </nav>
  <div class="m-home"></div>
</div>
"""


def mobile_page_for(style: dict) -> str:
    body = MOBILE_BODY.format(
        spark=icon("spark", "ico ico-spark"),
        mic=icon("mic", "ico"),
        nav_today=icon("sun", "ico"),
        nav_tasks=icon("tasks", "ico"),
        nav_calendar=icon("calendar", "ico"),
        nav_notes=icon("note", "ico"),
    )
    return f"""<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=390, initial-scale=1">
<title>{html.escape(style['title'])} — Маяк · мобильное приложение</title>
<link rel="icon" href="data:,">
<link rel="stylesheet" href="../styles/mobile.css">
</head>
<body class="mobile m{style['id']:02d}">
{sprite()}
{body}
{PERSONALIZE_SCRIPT}</body>
</html>
"""


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    MOUT = ROOT / "site" / "mobile"
    MOUT.mkdir(parents=True, exist_ok=True)
    for style in STYLES:
        (OUT / style["file"]).write_text(page_for(style), encoding="utf-8")
        (MOUT / style["file"]).write_text(mobile_page_for(style), encoding="utf-8")
    public = [{k: s[k] for k in ("id", "slug", "title", "en", "blurb", "family", "source", "bg", "ink", "accent", "file")} for s in STYLES]
    for p in public:
        p["mobileFile"] = p["file"]
    (ROOT / "site" / "mockups-data.js").write_text(
        "// Generated by tools/build_mockups.py — edit metadata there.\nwindow.MOCKUPS = "
        + json.dumps(public, ensure_ascii=False, indent=2)
        + ";\nwindow.SEEDS = "
        + json.dumps(SEEDS)
        + ";\n",
        encoding="utf-8",
    )
    (ROOT / "site" / "styles.json").write_text(
        json.dumps({"styles": public, "pairs": PAIRS, "seeds": SEEDS}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"wrote {len(STYLES)} desktop mockups, {len(STYLES)} mobile mockups + data")


if __name__ == "__main__":
    main()
