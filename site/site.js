(() => {
  'use strict';

  const MOCKUPS = window.MOCKUPS || [];
  const SEEDS = window.SEEDS || [];
  const byId = new Map(MOCKUPS.map(m => [m.id, m]));

  const ROUNDS = [
    { name: '1/16 финала', short: '1/16', matches: 16 },
    { name: '1/8 финала', short: '1/8', matches: 8 },
    { name: '1/4 финала', short: '1/4', matches: 4 },
    { name: '1/2 финала', short: '1/2', matches: 2 },
    { name: 'Финал', short: 'Финал', matches: 1 },
  ];
  const START_INDEX = [0, 16, 24, 28, 30];
  const TOTAL_MATCHES = 31;
  const STORAGE_KEY = 'design-taste.playoff.v1';
  const REDUCED_MOTION = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  const state = { picks: [], mode: 'web', name: 'Алекс' };
  let doubtNext = false;
  let toastTimer = null;
  let zoomCtx = null;
  let champWinner = null;
  let lastFocus = null;
  let nameWasSaved = false;

  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));
  const pad = n => String(n).padStart(2, '0');
  const sanitizeName = value => String(value == null ? '' : value)
    .replace(/[\u0000-\u001f\u007f]/g, ' ')
    .replace(/\s+/g, ' ')
    .trim()
    .slice(0, 24);
  const initialOf = name => Array.from(sanitizeName(name) || 'А')[0].toUpperCase();
  const previewSrc = (style, mode = state.mode) => `${mode === 'mobile' ? 'mobile' : 'mockups'}/${style.file}?name=${encodeURIComponent(state.name)}`;
  const plural = (n, one, few, many) => {
    const mod10 = n % 10, mod100 = n % 100;
    if (mod10 === 1 && mod100 !== 11) return one;
    if (mod10 >= 2 && mod10 <= 4 && (mod100 < 12 || mod100 > 14)) return few;
    return many;
  };

  const els = {
    duelView: $('#duelView'),
    championView: $('#championView'),
    duel: $('#duel'),
    roundPill: $('#roundPill'),
    matchPos: $('#matchPos'),
    progressText: $('#progressText'),
    progressBar: $('#progressBar'),
    roundList: $('#roundList'),
    historyList: $('#historyList'),
    historyCount: $('#historyCount'),
    doubt: $('#doubt'),
    undoBtn: $('#undoBtn'),
    champTitle: $('#champTitle'),
    champEn: $('#champEn'),
    champBlurb: $('#champBlurb'),
    champSource: $('#champSource'),
    champStats: $('#champStats'),
    champPreviewWrap: $('#champPreviewWrap'),
    champModeLabel: $('#champModeLabel'),
    zoomModal: $('#zoomModal'),
    zoomFrame: $('#zoomFrame'),
    zoomTitle: $('#zoomTitle'),
    zoomMeta: $('#zoomMeta'),
    zoomModeBadge: $('#zoomModeBadge'),
    zoomBody: $('#zoomBody'),
    bracketModal: $('#bracketModal'),
    bracketContent: $('#bracketContent'),
    infoModal: $('#infoModal'),
    nameModal: $('#nameModal'),
    nameForm: $('#nameForm'),
    nameInput: $('#nameInput'),
    nameError: $('#nameError'),
    nameSkip: $('#nameSkip'),
    userChipName: $('#userChipName'),
    userChipInitial: $('#userChipInitial'),
    importFile: $('#importFile'),
    toast: $('#toast'),
  };

  /* ---------- state / validation ---------- */
  function locationForIndex(index) {
    for (let r = 0; r < ROUNDS.length; r++) {
      if (index < START_INDEX[r] + ROUNDS[r].matches) {
        return { round: r, match: index - START_INDEX[r] };
      }
    }
    return null;
  }

  function getLocation() {
    return locationForIndex(state.picks.length);
  }

  function participantIds(round, match, picks) {
    if (round === 0) return [SEEDS[2 * match], SEEDS[2 * match + 1]];
    const prevBase = START_INDEX[round - 1];
    return [
      picks[prevBase + 2 * match]?.winner,
      picks[prevBase + 2 * match + 1]?.winner,
    ];
  }

  function validatePicks(rawPicks) {
    if (!Array.isArray(rawPicks)) return { ok: false, error: 'Нет списка выборов' };
    if (rawPicks.length > TOTAL_MATCHES) return { ok: false, error: 'Слишком много выборов' };
    const picks = [];
    for (let i = 0; i < rawPicks.length; i++) {
      const raw = rawPicks[i];
      if (!raw || typeof raw !== 'object') return { ok: false, error: `Выбор №${i + 1} повреждён` };
      const loc = locationForIndex(i);
      if (!loc) return { ok: false, error: 'Некорректная длина турнира' };
      if (raw.round != null && Number(raw.round) !== loc.round) {
        return { ok: false, error: `Выбор №${i + 1}: неверный раунд` };
      }
      if (raw.match != null && Number(raw.match) !== loc.match) {
        return { ok: false, error: `Выбор №${i + 1}: неверный матч` };
      }
      const pair = participantIds(loc.round, loc.match, picks);
      if (pair.some(id => !byId.has(id))) return { ok: false, error: `Выбор №${i + 1}: участник не найден` };
      const winner = raw.winner && typeof raw.winner === 'object' ? raw.winner.id : raw.winner;
      const loserRaw = raw.loser && typeof raw.loser === 'object' ? raw.loser.id : raw.loser;
      if (!pair.includes(winner)) return { ok: false, error: `Выбор №${i + 1}: победитель не участвует в матче` };
      const other = pair.find(id => id !== winner);
      if (loserRaw != null && loserRaw !== other) return { ok: false, error: `Выбор №${i + 1}: не совпадает проигравший` };
      picks.push({
        round: loc.round,
        match: loc.match,
        winner,
        loser: other,
        confidence: raw.confidence === 'unsure' ? 'unsure' : 'confident',
        pickedAt: typeof raw.pickedAt === 'string' ? raw.pickedAt : new Date().toISOString(),
      });
    }
    return { ok: true, picks };
  }

  function loadState() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) return;
      const data = JSON.parse(raw);
      if (!data || typeof data !== 'object') return;
      const savedName = sanitizeName(data.name);
      if (savedName) {
        state.name = savedName;
        nameWasSaved = true;
      }
      const res = validatePicks(data.picks);
      if (res.ok) state.picks = res.picks;
      if (data.mode === 'mobile' || data.mode === 'web') state.mode = data.mode;
    } catch (err) {
      /* corrupted or unavailable storage — start clean */
    }
  }

  function saveState() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify({
        version: 2,
        name: state.name,
        picks: state.picks,
        mode: state.mode,
        savedAt: new Date().toISOString(),
      }));
    } catch (err) { /* private mode / quota — the tournament still works in memory */ }
  }

  /* ---------- preview scaling ---------- */
  function mountPreview(wrap, src, mode, label) {
    wrap.innerHTML = '';
    wrap.dataset.mode = mode;
    wrap.classList.toggle('mobile-frame', mode === 'mobile');
    wrap.classList.remove('loaded');
    const frame = document.createElement('iframe');
    frame.src = src;
    frame.title = label;
    frame.loading = 'eager';
    frame.tabIndex = -1;
    frame.setAttribute('aria-hidden', 'true');
    frame.addEventListener('load', () => wrap.classList.add('loaded'));
    wrap.appendChild(frame);
    wrap._frame = frame;
  }

  function layoutFrame(wrap) {
    const frame = wrap && wrap._frame;
    if (!frame || !wrap.isConnected) return;
    const isMobile = wrap.dataset.mode === 'mobile';
    const vw = isMobile ? 390 : 1280;
    const vh = isMobile ? 844 : 840;
    const width = wrap.clientWidth;
    if (!width) return;
    let scale;
    if (isMobile) {
      const isChampion = wrap.id === 'champPreviewWrap';
      const maxH = isChampion
        ? Math.min(Math.max(window.innerHeight - 220, 520), 660)
        : Math.min(Math.max(window.innerHeight - 340, 460), 610);
      scale = Math.min((width - 34) / vw, maxH / vh);
      frame.style.top = '11px';
      wrap.style.height = Math.round(vh * scale + 22) + 'px';
    } else {
      scale = width / vw;
      frame.style.top = '0px';
      wrap.style.height = Math.round(vh * scale) + 'px';
    }
    frame.style.width = vw + 'px';
    frame.style.height = vh + 'px';
    frame.style.left = '50%';
    frame.style.marginLeft = (-vw / 2) + 'px';
    frame.style.transform = `scale(${scale})`;
    frame.style.transformOrigin = 'top center';
  }

  function layoutAllPreviews() {
    $$('.preview-wrap').forEach(layoutFrame);
  }

  let resizeRaf = null;
  function scheduleLayout() {
    if (resizeRaf) cancelAnimationFrame(resizeRaf);
    resizeRaf = requestAnimationFrame(() => {
      resizeRaf = null;
      layoutAllPreviews();
    });
  }

  /* ---------- toast ---------- */
  function toast(message, duration = 2600) {
    if (!els.toast) return;
    els.toast.textContent = message;
    els.toast.classList.add('show');
    if (toastTimer) clearTimeout(toastTimer);
    toastTimer = setTimeout(() => els.toast.classList.remove('show'), duration);
  }

  /* ---------- rendering: header + sidebar ---------- */
  function updateHeader() {
    const n = state.picks.length;
    els.progressText.textContent = `${n} из ${TOTAL_MATCHES}`;
    els.progressBar.style.width = `${(n / TOTAL_MATCHES) * 100}%`;
    if (els.userChipName) els.userChipName.textContent = state.name;
    if (els.userChipInitial) els.userChipInitial.textContent = initialOf(state.name);
    $$('.segmented [data-mode]').forEach(btn => {
      const active = btn.dataset.mode === state.mode;
      btn.classList.toggle('is-active', active);
      btn.setAttribute('aria-pressed', String(active));
    });
    if (els.doubt) els.doubt.checked = doubtNext;
  }

  function renderSidebar() {
    const n = state.picks.length;
    const loc = getLocation();
    els.roundList.innerHTML = ROUNDS.map((round, r) => {
      const inRound = Math.max(0, Math.min(round.matches, n - START_INDEX[r]));
      const done = inRound >= round.matches;
      const active = loc && loc.round === r;
      const remaining = round.matches - inRound;
      const sub = done ? 'завершён' : active ? `осталось ${remaining}` : 'впереди';
      return `<li class="round-item ${done ? 'is-done' : ''} ${active ? 'is-active' : ''}">
        <span class="round-step">${done ? '✓' : (r + 1)}</span>
        <span class="round-name">${round.name}</span>
        <span class="round-count">${inRound}/${round.matches}</span>
        <span class="round-track"><span class="round-mini"><i style="width:${(inRound / round.matches) * 100}%"></i></span><span class="round-sub">${sub}</span></span>
      </li>`;
    }).join('');

    els.historyCount.textContent = String(n);
    if (!n) {
      els.historyList.innerHTML = '<p class="empty-note">Здесь появятся твои выборы. Кликни по макету или нажми <kbd>1</kbd> / <kbd>2</kbd>.</p>';
      return;
    }
    const recent = state.picks.slice(-5).reverse();
    const items = recent.map(p => {
      const s = byId.get(p.winner);
      const unsure = p.confidence === 'unsure';
      return `<div class="history-item">
        <span class="hist-swatch" style="background:${s.bg};--dot:${s.accent}"></span>
        <div class="hist-text">
          <div class="hist-title">${s.title}</div>
          <div class="hist-meta">${ROUNDS[p.round].short} · м${p.match + 1}${unsure ? '<span class="unsure">· сомневаюсь</span>' : ''}</div>
        </div>
      </div>`;
    }).join('');
    const older = n > recent.length ? `<div class="history-more">и ещё ${n - recent.length} ${plural(n - recent.length, 'выбор', 'выбора', 'выборов')} раньше</div>` : '';
    els.historyList.innerHTML = items + older;
  }

  /* ---------- rendering: duel ---------- */
  function contenderElement(style, side, keyNumber) {
    const card = document.createElement('article');
    card.className = 'contender';
    card.dataset.side = side;

    const wrap = document.createElement('div');
    wrap.className = 'preview-wrap';
    wrap.dataset.mode = state.mode;
    card.appendChild(wrap);
    mountPreview(
      wrap,
      previewSrc(style),
      state.mode,
      `${style.title} — ${style.en}`
    );

    const zoom = document.createElement('button');
    zoom.type = 'button';
    zoom.className = 'zoom-btn';
    zoom.title = 'Рассмотреть крупно';
    zoom.setAttribute('aria-label', `Рассмотреть крупно: ${style.title}`);
    zoom.innerHTML = '<svg class="ui-ico" aria-hidden="true"><use href="#u-expand"/></svg><span>Крупнее</span>';
    zoom.addEventListener('click', e => {
      e.stopPropagation();
      openZoom(style);
    });
    wrap.appendChild(zoom);

    const overlay = document.createElement('button');
    overlay.type = 'button';
    overlay.className = 'pick-overlay';
    overlay.setAttribute('aria-label', `Выбрать стиль «${style.title}»`);
    overlay.title = `Выбрать «${style.title}»`;
    const pill = document.createElement('span');
    pill.innerHTML = `<kbd>${keyNumber}</kbd> Выбрать этот дизайн`;
    overlay.appendChild(pill);
    overlay.addEventListener('click', e => {
      e.stopPropagation();
      pick(side);
    });
    wrap.appendChild(overlay);

    const info = document.createElement('div');
    info.className = 'contender-info';

    const meta = document.createElement('div');
    meta.className = 'contender-meta';
    const swatch = document.createElement('span');
    swatch.className = 'style-swatch';
    swatch.style.background = style.bg;
    swatch.style.setProperty('--dot', style.accent);
    const seed = document.createElement('span');
    seed.className = 'seed-num';
    seed.textContent = `#${pad(style.id)}`;
    const fam = document.createElement('span');
    fam.className = 'family';
    fam.textContent = style.family;
    const badge = document.createElement('span');
    badge.className = 'shot-badge';
    badge.textContent = state.mode === 'mobile' ? 'Телефон · 390×844' : 'Веб · 1280×840';
    meta.append(swatch, seed, fam, badge);
    info.appendChild(meta);

    const title = document.createElement('h3');
    title.className = 'contender-title';
    title.append(document.createTextNode(style.title));
    const en = document.createElement('span');
    en.className = 'en';
    en.textContent = style.en;
    title.appendChild(en);
    info.appendChild(title);

    const blurb = document.createElement('p');
    blurb.className = 'contender-blurb';
    blurb.textContent = style.blurb;
    info.appendChild(blurb);

    const source = document.createElement('p');
    source.className = 'contender-source';
    source.textContent = `Источник · ${style.source}`;
    source.title = style.source;
    info.appendChild(source);

    card.appendChild(info);
    return card;
  }

  function showDuel() {
    els.championView.hidden = true;
    els.duelView.hidden = false;
    champWinner = null;
    els.champPreviewWrap.innerHTML = '';
    els.champPreviewWrap._frame = null;

    const loc = getLocation();
    if (!loc) return;
    const [a, b] = participantIds(loc.round, loc.match, state.picks);
    const round = ROUNDS[loc.round];
    els.roundPill.textContent = round.name;
    els.matchPos.textContent = `Матч ${loc.match + 1} из ${round.matches}`;

    const left = contenderElement(byId.get(a), 'left', 1);
    const vs = document.createElement('div');
    vs.className = 'vs';
    vs.setAttribute('aria-hidden', 'true');
    vs.textContent = 'или';
    const right = contenderElement(byId.get(b), 'right', 2);
    els.duel.replaceChildren(left, vs, right);

    els.undoBtn.disabled = state.picks.length === 0;
    requestAnimationFrame(() => {
      layoutAllPreviews();
      requestAnimationFrame(layoutAllPreviews);
    });
  }

  /* ---------- rendering: champion ---------- */
  function showChampion() {
    const finalPick = state.picks[TOTAL_MATCHES - 1];
    if (!finalPick) return;
    const winner = byId.get(finalPick.winner);
    const runner = byId.get(finalPick.loser);
    champWinner = winner;

    els.duelView.hidden = true;
    els.championView.hidden = false;

    els.champTitle.textContent = winner.title;
    els.champEn.textContent = winner.en;
    els.champBlurb.textContent = winner.blurb;
    els.champSource.textContent = `Первоисточники: ${winner.source}. Полный разбор — в research/design-styles.md.`;

    const unsure = state.picks.filter(p => p.confidence === 'unsure').length;
    const chips = [
      { value: '5', label: 'побед подряд' },
      { value: '31', label: 'сравнение' },
      { value: String(unsure), label: 'с сомнением' },
      { value: runner.title, label: 'соперник в финале', title: true },
    ];
    els.champStats.innerHTML = '';
    chips.forEach(chip => {
      const box = document.createElement('div');
      box.className = 'stat-chip';
      const b = document.createElement('b');
      b.textContent = chip.value;
      if (chip.title) b.className = 'stat-title';
      const span = document.createElement('span');
      span.textContent = chip.label;
      box.append(b, span);
      els.champStats.appendChild(box);
    });

    els.champModeLabel.textContent = state.mode === 'mobile' ? 'мобильная версия · 390×844' : 'веб-версия · 1280×840';
    mountPreview(
      els.champPreviewWrap,
      previewSrc(winner),
      state.mode,
      `Победитель: ${winner.title} — ${winner.en}`
    );
    requestAnimationFrame(() => {
      layoutAllPreviews();
      requestAnimationFrame(layoutAllPreviews);
    });
  }

  function render() {
    updateHeader();
    renderSidebar();
    if (state.picks.length >= TOTAL_MATCHES) showChampion();
    else showDuel();
  }

  /* ---------- actions ---------- */
  function scrollTopSoft() {
    try { window.scrollTo({ top: 0, behavior: REDUCED_MOTION ? 'auto' : 'smooth' }); } catch (err) { window.scrollTo(0, 0); }
  }

  function pick(side) {
    if (state.picks.length >= TOTAL_MATCHES) return;
    const loc = getLocation();
    if (!loc) return;
    const pair = participantIds(loc.round, loc.match, state.picks);
    const winner = side === 'left' ? pair[0] : pair[1];
    const loser = side === 'left' ? pair[1] : pair[0];
    if (!byId.has(winner) || !byId.has(loser)) return;
    state.picks.push({
      round: loc.round,
      match: loc.match,
      winner,
      loser,
      confidence: doubtNext ? 'unsure' : 'confident',
      pickedAt: new Date().toISOString(),
    });
    doubtNext = false;
    saveState();
    render();
    scrollTopSoft();
  }

  function undo() {
    if (!state.picks.length) return;
    state.picks.pop();
    saveState();
    render();
    scrollTopSoft();
    toast('Последний выбор отменён');
  }

  function resetTournament() {
    if (!state.picks.length) return;
    const ok = window.confirm('Начать заново? Все выборы будут удалены.');
    if (!ok) return;
    state.picks = [];
    doubtNext = false;
    saveState();
    render();
    scrollTopSoft();
    toast('Турнир начат заново');
  }

  function setMode(mode) {
    if (mode !== 'web' && mode !== 'mobile') return;
    if (state.mode === mode) return;
    state.mode = mode;
    saveState();
    render();
    toast(mode === 'mobile' ? 'Мобильные экраны · 390×844' : 'Веб-экраны · 1280×840');
  }

  /* ---------- export / import ---------- */
  function buildExport() {
    const confident = state.picks.filter(p => p.confidence !== 'unsure').length;
    const unsure = state.picks.length - confident;
    const last = state.picks[state.picks.length - 1];
    const champion = state.picks.length >= TOTAL_MATCHES && last ? byId.get(last.winner) : null;
    return {
      version: 1,
      app: 'design-taste.playoff',
      exportedAt: new Date().toISOString(),
      completed: state.picks.length >= TOTAL_MATCHES,
      totalMatches: TOTAL_MATCHES,
      totalPicks: state.picks.length,
      participant: { name: state.name },
      champion: champion ? { id: champion.id, slug: champion.slug, title: champion.title, en: champion.en, source: champion.source } : null,
      modeAtExport: state.mode,
      confidenceSummary: { confident, unsure },
      picks: state.picks.map(p => {
        const w = byId.get(p.winner);
        const l = byId.get(p.loser);
        return {
          round: p.round,
          roundName: ROUNDS[p.round].name,
          match: p.match,
          matchNumber: p.match + 1,
          winner: { id: w.id, title: w.title, en: w.en },
          loser: { id: l.id, title: l.title, en: l.en },
          confidence: p.confidence,
          pickedAt: p.pickedAt,
        };
      }),
      seeds: SEEDS.slice(),
      styles: MOCKUPS,
    };
  }

  function exportJson() {
    const data = buildExport();
    const date = new Date().toISOString().slice(0, 10);
    const filename = `design-taste-playoff-${date}.json`;
    const blob = new Blob([JSON.stringify(data, null, 2) + '\n'], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1500);
    toast(`JSON сохранён: ${filename} · выборов: ${state.picks.length}`);
  }

  async function handleImportFile(file) {
    if (!file) return;
    try {
      const text = await file.text();
      const data = JSON.parse(text);
      const rawPicks = Array.isArray(data) ? data : data && data.picks;
      if (!Array.isArray(rawPicks)) throw new Error('в файле нет массива picks');
      if (state.picks.length) {
        const ok = window.confirm('Заменить текущий прогресс данными из файла?');
        if (!ok) return;
      }
      const res = validatePicks(rawPicks);
      if (!res.ok) throw new Error(res.error || 'история выборов повреждена');
      state.picks = res.picks;
      const modeFromFile = data && (data.modeAtExport || data.mode);
      if (modeFromFile === 'mobile' || modeFromFile === 'web') state.mode = modeFromFile;
      const importedName = sanitizeName(
        (data && data.participant && data.participant.name) ||
        (data && data.userName) ||
        ''
      );
      if (importedName) {
        state.name = importedName;
        nameWasSaved = true;
      }
      doubtNext = false;
      saveState();
      render();
      scrollTopSoft();
      toast(`Импортировано ${state.picks.length} ${plural(state.picks.length, 'выбор', 'выбора', 'выборов')}`);
    } catch (err) {
      toast(`Не удалось импортировать: ${err.message}`, 4200);
    } finally {
      if (els.importFile) els.importFile.value = '';
    }
  }

  /* ---------- zoom modal ---------- */
  function layoutZoom() {
    if (!zoomCtx) return;
    const body = els.zoomBody;
    const frame = els.zoomFrame;
    const w = body.clientWidth, h = body.clientHeight;
    if (!w || !h) return;
    const isMobile = zoomCtx.mode === 'mobile';
    const vw = isMobile ? 390 : 1280;
    const vh = isMobile ? 844 : 840;
    const scale = Math.min((w - 40) / vw, (h - 32) / vh);
    body.classList.toggle('mobile-frame', isMobile);
    frame.style.width = vw + 'px';
    frame.style.height = vh + 'px';
    frame.style.left = '50%';
    frame.style.top = '50%';
    frame.style.marginLeft = (-vw / 2) + 'px';
    frame.style.marginTop = (-vh / 2) + 'px';
    frame.style.transform = `scale(${scale})`;
    frame.style.transformOrigin = 'center center';
  }

  function openZoom(style) {
    zoomCtx = { style, mode: state.mode };
    const isMobile = state.mode === 'mobile';
    els.zoomTitle.textContent = style.title;
    els.zoomMeta.textContent = `${style.en} · стиль #${pad(style.id)}`;
    els.zoomModeBadge.textContent = isMobile ? 'Телефон · 390×844' : 'Веб · 1280×840';
    const frame = els.zoomFrame;
    frame.style.opacity = '0';
    frame.onload = () => { frame.style.opacity = '1'; };
    frame.src = previewSrc(style);
    openModal(els.zoomModal);
    requestAnimationFrame(() => {
      layoutZoom();
      requestAnimationFrame(layoutZoom);
    });
  }

  function closeModal(modal) {
    if (!modal || modal.hidden) return;
    modal.hidden = true;
    if (modal === els.zoomModal) {
      zoomCtx = null;
      els.zoomFrame.onload = null;
      els.zoomFrame.src = 'about:blank';
      els.zoomBody.classList.remove('mobile-frame');
    }
    if (!$$('.modal:not([hidden])').length) document.body.classList.remove('modal-open');
    if (lastFocus && typeof lastFocus.focus === 'function') {
      try { lastFocus.focus({ preventScroll: true }); } catch (err) { /* ignore */ }
    }
    lastFocus = null;
    if (modal === els.nameModal && !nameWasSaved) {
      nameWasSaved = true;
      state.name = state.name || 'Алекс';
      saveState();
      render();
      toast('Имя можно поменять в шапке');
    }
  }

  /* ---------- name personalization ---------- */
  function openNameModal(isFirst) {
    if (!els.nameModal || !els.nameInput) return;
    if (els.nameError) els.nameError.hidden = true;
    els.nameInput.value = nameWasSaved ? state.name : '';
    openModal(els.nameModal);
    setTimeout(() => {
      try { els.nameInput.focus(); els.nameInput.select(); } catch (err) { /* ignore */ }
    }, 60);
  }

  function skipName() {
    if (!nameWasSaved) {
      state.name = state.name || 'Алекс';
      nameWasSaved = true;
      saveState();
    }
    closeModal(els.nameModal);
    if (els.nameModal && els.nameModal.hidden) {
      render();
      toast('Имя можно поменять в шапке');
    }
  }

  function submitName(event) {
    if (event) event.preventDefault();
    const name = sanitizeName(els.nameInput ? els.nameInput.value : '');
    if (!name) {
      if (els.nameError) els.nameError.hidden = false;
      if (els.nameInput) els.nameInput.focus();
      return;
    }
    state.name = name;
    nameWasSaved = true;
    saveState();
    closeModal(els.nameModal);
    render();
    toast(`Привет, ${name}! Имя обновлено`);
  }

  function openModal(modal) {
    lastFocus = document.activeElement;
    modal.hidden = false;
    document.body.classList.add('modal-open');
    const closeBtn = $('[data-close]', modal);
    if (closeBtn) setTimeout(() => closeBtn.focus({ preventScroll: true }), 30);
  }

  /* ---------- bracket modal ---------- */
  function bracketSlotHtml(style, winnerId, pickRec) {
    if (!style) {
      return '<div class="bracket-slot empty"><span class="slot-swatch"></span><span class="slot-name">—</span></div>';
    }
    let stateClass = '';
    if (winnerId === style.id) stateClass = ' win';
    else if (pickRec && winnerId && winnerId !== style.id) stateClass = ' lose';
    return `<div class="bracket-slot${stateClass}">
      <span class="slot-swatch" style="--bg:${style.bg};--dot:${style.accent}"></span>
      <span class="slot-name">${style.title}</span>
      <span class="slot-num">#${pad(style.id)}</span>
    </div>`;
  }

  function renderBracket() {
    const current = getLocation();
    let slots = SEEDS.slice();
    const columns = [];
    for (let r = 0; r < ROUNDS.length; r++) {
      const matchesCount = slots.length / 2;
      const next = [];
      const blocks = [];
      for (let m = 0; m < matchesCount; m++) {
        const a = byId.get(slots[2 * m]);
        const b = byId.get(slots[2 * m + 1]);
        const isNext = current && current.round === r && current.match === m;
        const pickRec = state.picks[START_INDEX[r] + m];
        const winnerId = pickRec && (pickRec.winner === a?.id || pickRec.winner === b?.id) ? pickRec.winner : null;
        next.push(winnerId ? byId.get(winnerId)?.id : null);
        const span = 2 ** (r + 1);
        blocks.push(`<div class="bracket-match${isNext ? ' is-next' : ''}" style="grid-row: span ${span}" title="${ROUNDS[r].name} · матч ${m + 1}">
          ${bracketSlotHtml(a, winnerId, pickRec)}${bracketSlotHtml(b, winnerId, pickRec)}
        </div>`);
      }
      columns.push(`<div class="bracket-round">
        <div class="bracket-round-title"><b>${ROUNDS[r].name}</b><span>${matchesCount} ${plural(matchesCount, 'матч', 'матча', 'матчей')}</span></div>
        <div class="bracket-matches">${blocks.join('')}</div>
      </div>`);
      slots = next;
    }
    els.bracketContent.innerHTML = `<div class="bracket-grid">${columns.join('')}</div>`;
  }

  function openBracket() {
    renderBracket();
    openModal(els.bracketModal);
  }

  /* ---------- events ---------- */
  document.addEventListener('click', e => {
    const closeBtn = e.target.closest('[data-close]');
    if (closeBtn) {
      closeModal(closeBtn.closest('.modal'));
      return;
    }
    if (e.target.classList && e.target.classList.contains('modal')) {
      closeModal(e.target);
      return;
    }
    const modeBtn = e.target.closest('.segmented [data-mode]');
    if (modeBtn) {
      setMode(modeBtn.dataset.mode);
      return;
    }
    const actionEl = e.target.closest('[data-action]');
    if (!actionEl) return;
    const action = actionEl.dataset.action;
    if (action === 'undo') undo();
    else if (action === 'reset') resetTournament();
    else if (action === 'export') exportJson();
    else if (action === 'bracket') openBracket();
    else if (action === 'info') openModal(els.infoModal);
    else if (action === 'name') openNameModal(false);
  });

  if (els.nameForm) {
    els.nameForm.addEventListener('submit', submitName);
  }
  if (els.nameSkip) {
    els.nameSkip.addEventListener('click', skipName);
  }
  if (els.doubt) {
    els.doubt.addEventListener('change', () => { doubtNext = els.doubt.checked; });
  }
  if (els.importFile) {
    els.importFile.addEventListener('change', () => handleImportFile(els.importFile.files && els.importFile.files[0]));
  }
  if (els.champZoomBtn) {
    els.champZoomBtn.addEventListener('click', e => {
      e.stopPropagation();
      if (champWinner) openZoom(champWinner);
    });
  }
  els.champPreviewWrap.addEventListener('click', () => {
    if (champWinner) openZoom(champWinner);
  });

  document.addEventListener('keydown', e => {
    const key = e.key;
    const openModals = $$('.modal:not([hidden])');
    if (openModals.length) {
      if (key === 'Escape') {
        e.preventDefault();
        closeModal(openModals[openModals.length - 1]);
      }
      return;
    }
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    const t = e.target;
    if (t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.tagName === 'SELECT' || t.isContentEditable)) return;

    if (key === '1') { e.preventDefault(); pick('left'); }
    else if (key === '2') { e.preventDefault(); pick('right'); }
    else if (key === 'z' || key === 'Z' || key === 'я' || key === 'Я') { e.preventDefault(); undo(); }
    else if (key === 'm' || key === 'M' || key === 'ь' || key === 'Ь') { e.preventDefault(); setMode(state.mode === 'mobile' ? 'web' : 'mobile'); }
    else if (key === 'b' || key === 'B' || key === 'и' || key === 'И') { e.preventDefault(); openBracket(); }
    else if (key === '?' || key === '/') { e.preventDefault(); openModal(els.infoModal); }
  });

  window.addEventListener('resize', () => {
    scheduleLayout();
    if (zoomCtx) layoutZoom();
  });

  if (window.ResizeObserver) {
    const ro = new ResizeObserver(scheduleLayout);
    ro.observe(document.querySelector('.arena'));
  }

  /* ---------- boot ---------- */
  loadState();
  const queryName = sanitizeName(new URLSearchParams(location.search).get('name') || '');
  if (queryName) {
    state.name = queryName;
    nameWasSaved = true;
    saveState();
  }
  render();
  if (!nameWasSaved) {
    setTimeout(() => openNameModal(true), 160);
  }
  // Re-layout after webfonts settle, since card widths can shift slightly.
  if (document.fonts && document.fonts.ready) {
    document.fonts.ready.then(scheduleLayout).catch(() => {});
  }
})();
