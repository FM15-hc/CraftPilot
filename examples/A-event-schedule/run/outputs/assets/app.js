/* Lantern Lane Arts Weekend — schedule page.
 *
 * Reads events.json (same folder as index.html), builds the filters from the data,
 * and keeps the chosen filters in the page address (?day=saturday&type=music,family&venue=courtyard)
 * so they survive a refresh and can be shared. A per-tab copy in sessionStorage covers
 * the case where the address is lost (for example when the page is embedded in an iframe).
 */
(() => {
  'use strict';

  const DATA_URL = 'events.json';
  const STORAGE_KEY = 'lantern-lane-filters';
  const PARAM_KEYS = ['day', 'type', 'venue'];
  const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July',
    'August', 'September', 'October', 'November', 'December'];
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');

  const els = {
    filters: document.getElementById('filters'),
    form: document.getElementById('filter-form'),
    dayGroup: document.querySelector('[data-group="day"]'),
    dayOptions: document.getElementById('day-options'),
    typeOptions: document.getElementById('type-options'),
    venueOptions: document.getElementById('venue-options'),
    results: document.getElementById('schedule'),
    list: document.getElementById('schedule-list'),
    count: document.getElementById('result-count'),
    summary: document.getElementById('result-summary'),
    heroDates: document.getElementById('hero-dates'),
    heroStats: document.getElementById('hero-stats'),
    footerDates: document.getElementById('footer-dates'),
    toast: document.getElementById('toast'),
  };

  // Static, trusted markup only. Event data is always inserted as text.
  const ICONS = {
    pin: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="currentColor" d="M12 2.5a7 7 0 0 0-7 7c0 5.2 7 12 7 12s7-6.8 7-12a7 7 0 0 0-7-7Zm0 9.6a2.6 2.6 0 1 1 0-5.2 2.6 2.6 0 0 1 0 5.2Z"/></svg>',
    check: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="m5 12.5 4.5 4.5L19 7.5" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    lantern: '<svg viewBox="-30 -4 60 90" aria-hidden="true" focusable="false"><rect x="-8" y="0" width="16" height="6" rx="2" fill="#4f495c"/><ellipse cy="32" rx="22" ry="27" fill="#efe5d2" stroke="#cdb991" stroke-width="2"/><ellipse cy="32" rx="10.5" ry="27" fill="none" stroke="#cdb991" stroke-width="1.5"/><path d="M-21 22Q0 26 21 22M-22 32Q0 36 22 32M-21 42Q0 46 21 42" fill="none" stroke="#cdb991" stroke-width="1.5"/><rect x="-7" y="57" width="14" height="5" rx="2" fill="#4f495c"/><path d="M0 62v8" stroke="#4f495c" stroke-width="1.5"/><path d="M-2.5 70h5l1.2 9h-7.4z" fill="#cdb991"/></svg>',
  };

  let model = null;
  const state = { day: 'all', types: new Set(), venues: new Set() };

  /* ---------- Small helpers ---------- */

  function h(tag, props, ...children) {
    const el = document.createElement(tag);
    for (const [key, value] of Object.entries(props || {})) {
      if (value === null || value === undefined || value === false) continue;
      if (key === 'class') el.className = value;
      else if (key === 'text') el.textContent = value;
      else if (key.startsWith('on')) el.addEventListener(key.slice(2), value);
      else el.setAttribute(key, value === true ? '' : value);
    }
    for (const child of children.flat(Infinity)) {
      if (child === null || child === undefined || child === false) continue;
      el.append(child instanceof Node ? child : document.createTextNode(String(child)));
    }
    return el;
  }

  function icon(name, className) {
    const span = document.createElement('span');
    span.className = 'icon' + (className ? ' ' + className : '');
    span.setAttribute('aria-hidden', 'true');
    span.innerHTML = ICONS[name];
    return span;
  }

  const slugify = (value) => String(value || '')
    .toLowerCase()
    .normalize('NFKD').replace(/[̀-ͯ]/g, '')
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '');

  const pad = (n) => String(n).padStart(2, '0');
  const plural = (n, one, many) => `${n} ${n === 1 ? one : many}`;

  function parseTime(value) {
    const m = /^(\d{1,2}):(\d{2})$/.exec(String(value || '').trim());
    if (!m) return null;
    const hours = Number(m[1]), minutes = Number(m[2]);
    return hours < 24 && minutes < 60 ? hours * 60 + minutes : null;
  }

  function parseDate(value) {
    const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(value || '').trim());
    return m ? { y: Number(m[1]), m: Number(m[2]), d: Number(m[3]) } : null;
  }

  const fmtTime = (mins) => `${pad(Math.floor(mins / 60) % 24)}:${pad(mins % 60)}`;

  function fmtDuration(mins) {
    if (!(mins > 0)) return '';
    const hours = Math.floor(mins / 60), rest = mins % 60;
    const parts = [];
    if (hours) parts.push(`${hours} hr${hours > 1 ? 's' : ''}`);
    if (rest) parts.push(`${rest} min`);
    return parts.join(' ');
  }

  const isoDate = (d) => `${d.y}-${pad(d.m)}-${pad(d.d)}`;
  const dayMonth = (d) => `${d.d} ${MONTHS[d.m - 1]}`;

  function longRange(days) {
    const dated = days.filter((d) => d.date);
    if (!dated.length) return '';
    const a = dated[0], b = dated[dated.length - 1];
    if (a === b) return `${a.name} ${dayMonth(a.date)} ${a.date.y}`;
    let left = `${a.name} ${a.date.d}`;
    if (a.date.m !== b.date.m || a.date.y !== b.date.y) left += ` ${MONTHS[a.date.m - 1]}`;
    if (a.date.y !== b.date.y) left += ` ${a.date.y}`;
    return `${left} – ${b.name} ${dayMonth(b.date)} ${b.date.y}`;
  }

  function shortRange(days) {
    const dated = days.filter((d) => d.date);
    if (!dated.length) return '';
    const a = dated[0].date, b = dated[dated.length - 1].date;
    if (a.m === b.m && a.y === b.y) return a.d === b.d ? dayMonth(a) : `${a.d}–${b.d} ${MONTHS[a.m - 1]}`;
    return `${dayMonth(a)} – ${dayMonth(b)}`;
  }

  /* ---------- Data ---------- */

  function prepare(raw) {
    if (!raw || !Array.isArray(raw.events)) throw new Error('events.json has no "events" list');

    const dayMap = new Map();
    let order = 0;
    for (const [name, iso] of Object.entries(raw.dates || {})) {
      const slug = slugify(name);
      if (slug && !dayMap.has(slug)) dayMap.set(slug, { slug, name: String(name), date: parseDate(iso), order: order++ });
    }

    const typeMap = new Map();
    const venueMap = new Map();
    const events = [];

    raw.events.forEach((e, index) => {
      const start = e ? parseTime(e.start) : null;
      if (!e || !e.title || !e.day || start === null) {
        console.warn('Skipping an event with a missing title, day or start time:', e);
        return;
      }
      let end = parseTime(e.end);
      if (end !== null && end <= start) end += 24 * 60; // runs past midnight

      const daySlug = slugify(e.day);
      if (!dayMap.has(daySlug)) dayMap.set(daySlug, { slug: daySlug, name: String(e.day).trim(), date: null, order: order++ });

      const typeLabel = String(e.type || 'Other').trim();
      const venueLabel = String(e.venue || 'Venue to be confirmed').trim();
      const type = slugify(typeLabel);
      const venue = slugify(venueLabel);
      if (!typeMap.has(type)) typeMap.set(type, { slug: type, label: typeLabel });
      if (!venueMap.has(venue)) venueMap.set(venue, { slug: venue, label: venueLabel });

      events.push({
        id: slugify(e.id) || `event-${index + 1}`,
        title: String(e.title).trim(),
        description: e.description ? String(e.description).trim() : '',
        day: daySlug, type, venue, start, end,
      });
    });

    const dayKey = (d) => (d.date ? Date.UTC(d.date.y, d.date.m - 1, d.date.d) : Number.MAX_SAFE_INTEGER);
    const days = [...dayMap.values()]
      .filter((d) => events.some((e) => e.day === d.slug))
      .sort((a, b) => dayKey(a) - dayKey(b) || a.order - b.order);
    const dayIndex = new Map(days.map((d, i) => [d.slug, i]));

    events.sort((a, b) => dayIndex.get(a.day) - dayIndex.get(b.day)
      || a.start - b.start
      || (a.end ?? a.start) - (b.end ?? b.start)
      || a.title.localeCompare(b.title, 'en-GB'));

    const byLabel = (a, b) => a.label.localeCompare(b.label, 'en-GB');
    return {
      festival: raw.festival ? String(raw.festival) : 'Lantern Lane Arts Weekend',
      days,
      dayBySlug: new Map(days.map((d) => [d.slug, d])),
      types: [...typeMap.values()].sort(byLabel),
      typeBySlug: typeMap,
      venues: [...venueMap.values()].sort(byLabel),
      venueBySlug: venueMap,
      events,
    };
  }

  /* ---------- Filter state, URL and storage ---------- */

  function stateFromParams(params) {
    const s = { day: 'all', types: new Set(), venues: new Set() };
    const values = (key) => params.getAll(key).flatMap((v) => v.split(',')).map(slugify).filter(Boolean);
    const day = values('day')[0];
    if (day && model.dayBySlug.has(day)) s.day = day;
    for (const v of values('type')) if (model.typeBySlug.has(v)) s.types.add(v);
    for (const v of values('venue')) if (model.venueBySlug.has(v)) s.venues.add(v);
    return s;
  }

  function initialState() {
    const params = new URLSearchParams(location.search);
    if (PARAM_KEYS.some((k) => params.has(k))) return stateFromParams(params);
    let saved = null;
    try { saved = sessionStorage.getItem(STORAGE_KEY); } catch (_) { /* storage blocked */ }
    return stateFromParams(new URLSearchParams(saved || ''));
  }

  const inOrder = (list, set) => list.filter((x) => set.has(x.slug));

  function filterQuery() {
    const parts = [];
    if (state.day !== 'all') parts.push(`day=${state.day}`);
    if (state.types.size) parts.push(`type=${inOrder(model.types, state.types).map((x) => x.slug).join(',')}`);
    if (state.venues.size) parts.push(`venue=${inOrder(model.venues, state.venues).map((x) => x.slug).join(',')}`);
    return parts.join('&');
  }

  function persist() {
    const ours = filterQuery();
    const others = new URLSearchParams(location.search);
    PARAM_KEYS.forEach((k) => others.delete(k));
    const query = [others.toString(), ours].filter(Boolean).join('&');
    const next = location.pathname + (query ? `?${query}` : '') + location.hash;
    if (next !== location.pathname + location.search + location.hash) {
      try { history.replaceState(history.state, '', next); } catch (_) { /* e.g. sandboxed frame */ }
    }
    try { sessionStorage.setItem(STORAGE_KEY, ours); } catch (_) { /* storage blocked */ }
  }

  const isFiltered = () => state.day !== 'all' || state.types.size > 0 || state.venues.size > 0;

  function matches(e, ignore) {
    if (ignore !== 'day' && state.day !== 'all' && e.day !== state.day) return false;
    if (ignore !== 'type' && state.types.size && !state.types.has(e.type)) return false;
    if (ignore !== 'venue' && state.venues.size && !state.venues.has(e.venue)) return false;
    return true;
  }

  function activeLabels() {
    const bits = [];
    if (state.day !== 'all') bits.push(model.dayBySlug.get(state.day).name);
    if (state.types.size) bits.push(inOrder(model.types, state.types).map((x) => x.label).join(' + '));
    if (state.venues.size) bits.push(inOrder(model.venues, state.venues).map((x) => x.label).join(' + '));
    return bits;
  }

  /* ---------- Filters UI ---------- */

  function countNode() {
    return [h('span', { 'data-n': '' }), h('span', { class: 'sr-only', text: ' events' })];
  }

  function dayOption(value, name, meta) {
    return h('label', { class: 'seg' },
      h('input', { type: 'radio', name: 'day', value }),
      h('span', { class: 'seg__face' },
        h('span', { class: 'seg__name', text: name }),
        h('span', { class: 'seg__meta' }, meta ? `${meta} · ` : '', countNode())));
  }

  function chip(group, item) {
    const typed = group === 'type';
    return h('label', { class: 'chip', 'data-type': typed ? item.slug : null },
      h('input', { type: 'checkbox', name: group, value: item.slug }),
      h('span', { class: 'chip__face' },
        typed ? h('span', { class: 'chip__dot', 'aria-hidden': 'true' }) : null,
        icon('check', 'chip__check'),
        h('span', { class: 'chip__label', text: item.label }),
        h('span', { class: 'chip__count' }, h('span', { class: 'sr-only', text: ',' }), ' ', countNode())));
  }

  function buildFilters() {
    const { days } = model;
    els.dayGroup.hidden = days.length < 2;
    els.dayOptions.style.setProperty('--cols', String(days.length + 1));
    els.dayOptions.replaceChildren(
      dayOption('all', days.length === 2 ? 'Both days' : 'All days', shortRange(days)),
      ...days.map((d) => dayOption(d.slug, d.name, d.date ? dayMonth(d.date).replace(/ (\w{3})\w*$/, ' $1') : '')),
    );
    els.typeOptions.replaceChildren(...model.types.map((t) => chip('type', t)));
    els.venueOptions.replaceChildren(...model.venues.map((v) => chip('venue', v)));
  }

  function syncFilters() {
    for (const input of els.form.querySelectorAll('input')) {
      const { name, value } = input;
      let checked;
      let count;
      if (name === 'day') {
        checked = state.day === value;
        count = model.events.filter((e) => matches(e, 'day') && (value === 'all' || e.day === value)).length;
      } else {
        checked = (name === 'type' ? state.types : state.venues).has(value);
        count = model.events.filter((e) => matches(e, name) && e[name] === value).length;
      }
      input.checked = checked;
      const label = input.closest('label');
      label.querySelector('[data-n]').textContent = String(count);
      label.classList.toggle('is-empty', count === 0 && !checked);
    }
  }

  /* ---------- Schedule UI ---------- */

  function eventItem(e, day, index) {
    const type = model.typeBySlug.get(e.type);
    const venue = model.venueBySlug.get(e.venue);
    const date = day.date ? isoDate(day.date) : null;
    const stamp = (mins) => (date ? `${date}T${fmtTime(mins)}` : fmtTime(mins));
    const titleId = `${e.id}-title`;

    const li = h('li', { class: 'event', 'data-type': e.type, id: e.id, style: `--i:${Math.min(index, 10)}` },
      h('span', { class: 'event__node', 'aria-hidden': 'true' }),
      h('p', { class: 'event__when' },
        h('time', { class: 'event__start', datetime: stamp(e.start), text: fmtTime(e.start) }),
        e.end !== null
          ? h('span', { class: 'event__range' },
            h('span', { class: 'event__sep', text: '– ' }),
            h('span', { class: 'event__to', text: 'to ' }),
            h('time', { datetime: stamp(e.end % (24 * 60)), text: fmtTime(e.end) }))
          : null,
        e.end !== null ? h('span', { class: 'event__dur', text: fmtDuration(e.end - e.start) }) : null),
      h('article', { class: 'event__card', 'aria-labelledby': titleId },
        h('div', { class: 'event__tags' },
          h('span', { class: 'tag', text: type.label }),
          h('span', { class: 'status', hidden: true })),
        h('h4', { class: 'event__title', id: titleId, text: e.title }),
        h('p', { class: 'event__venue' }, icon('pin'), h('span', { text: venue.label })),
        e.description ? h('p', { class: 'event__desc', text: e.description }) : null));

    if (day.date) {
      const { y, m, d } = day.date;
      li.dataset.start = String(new Date(y, m - 1, d, 0, e.start).getTime());
      li.dataset.end = String(new Date(y, m - 1, d, 0, e.end ?? e.start + 60).getTime());
    }
    return li;
  }

  function renderSchedule(visible, animate) {
    if (!visible.length) {
      els.list.replaceChildren(emptyState());
      return;
    }
    const frag = document.createDocumentFragment();
    let index = 0;
    for (const day of model.days) {
      const items = visible.filter((e) => e.day === day.slug);
      if (!items.length) continue;
      const headingId = `day-${day.slug}`;
      frag.append(h('section', { class: 'day', 'aria-labelledby': headingId },
        h('header', { class: 'day__head' },
          h('h3', { class: 'day__title', id: headingId },
            h('span', { class: 'day__name', text: day.name }),
            day.date ? h('span', { class: 'day__date', text: ` ${dayMonth(day.date)} ${day.date.y}` }) : null),
          h('p', { class: 'day__count', text: plural(items.length, 'event', 'events') })),
        h('ol', { class: 'day__list' }, items.map((e) => eventItem(e, day, index++)))));
    }
    els.list.classList.toggle('is-animating', Boolean(animate) && !reduceMotion.matches);
    els.list.replaceChildren(frag);
    applyStatuses();
  }

  function emptyState() {
    const relax = [];
    const options = [
      ['day', state.day !== 'all', model.days.length === 2 ? 'Show both days' : 'Show all days'],
      ['type', state.types.size > 0, 'Any type of event'],
      ['venue', state.venues.size > 0, 'Any venue'],
    ];
    for (const [group, active, label] of options) {
      if (!active) continue;
      const n = model.events.filter((e) => matches(e, group)).length;
      if (n) relax.push(h('button', { type: 'button', class: 'btn btn--ghost', 'data-relax': group, text: `${label} (${n})` }));
    }
    return h('div', { class: 'notice' },
      h('div', { class: 'notice__art' }, icon('lantern')),
      h('h3', { class: 'notice__title', text: 'Nothing matches all of those' }),
      h('p', { class: 'notice__text', text: 'There are no events for this combination:' }),
      h('ul', { class: 'notice__filters' }, activeLabels().map((t) => h('li', { text: t }))),
      h('div', { class: 'notice__actions' },
        relax,
        h('button', { type: 'button', class: 'btn btn--primary', 'data-clear': '', text: 'Clear all filters' })));
  }

  function renderSummary(shown) {
    const total = model.events.length;
    const filtered = isFiltered();
    els.count.textContent = filtered
      ? `${shown} of ${plural(total, 'event', 'events')}`
      : (total === 1 ? '1 event' : `All ${total} events`);
    const labels = activeLabels();
    els.summary.textContent = labels.join(' · ');
    els.summary.hidden = labels.length === 0;
    document.querySelectorAll('.filters [data-clear], .toolbar [data-clear]').forEach((b) => { b.hidden = !filtered; });
  }

  function applyStatuses() {
    const now = Date.now();
    els.list.querySelectorAll('.event[data-start]').forEach((li) => {
      const start = Number(li.dataset.start);
      const end = Number(li.dataset.end);
      const status = now >= end ? 'past' : now >= start ? 'now' : '';
      li.classList.toggle('is-now', status === 'now');
      li.classList.toggle('is-past', status === 'past');
      const badge = li.querySelector('.status');
      badge.hidden = !status;
      badge.className = status ? `status status--${status}` : 'status';
      badge.textContent = status === 'now' ? 'On now' : status === 'past' ? 'Finished' : '';
    });
  }

  function update(animate = true) {
    syncFilters();
    const visible = model.events.filter((e) => matches(e));
    renderSummary(visible.length);
    renderSchedule(visible, animate);
    persist();
  }

  function renderHero() {
    const range = longRange(model.days);
    if (range) {
      els.heroDates.textContent = range;
      els.footerDates.textContent = range;
    }
    els.heroStats.textContent = [
      plural(model.events.length, 'event', 'events'),
      plural(model.venues.length, 'venue', 'venues'),
      plural(model.days.length, 'day', 'days'),
    ].join(' · ');
  }

  /* ---------- Loading and errors ---------- */

  function renderError() {
    const fromFolder = location.protocol === 'file:';
    els.count.textContent = 'Schedule unavailable';
    els.filters.hidden = true;
    document.querySelectorAll('[data-jump-filters]').forEach((b) => { b.hidden = true; });
    els.list.classList.remove('is-animating');
    els.list.replaceChildren(h('div', { class: 'notice', role: 'alert' },
      h('div', { class: 'notice__art' }, icon('lantern')),
      h('h3', { class: 'notice__title', text: 'The schedule didn’t load' }),
      fromFolder
        ? h('p', { class: 'notice__text' },
          'Browsers block events.json when this page is opened straight from a folder. To preview it, run ',
          h('code', { text: 'python -m http.server' }), ' in this folder and open ',
          h('code', { text: 'http://localhost:8000' }), '.')
        : h('p', { class: 'notice__text', text: 'Please check your connection and try again.' }),
      h('div', { class: 'notice__actions' },
        h('button', { type: 'button', class: 'btn btn--primary', onclick: load, text: 'Try again' }))));
  }

  async function load() {
    els.count.textContent = 'Loading the schedule…';
    try {
      const response = await fetch(DATA_URL, { cache: 'no-cache' });
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      model = prepare(await response.json());
    } catch (err) {
      console.error('Could not load the schedule:', err);
      model = null;
      renderError();
      return;
    }
    els.filters.hidden = false;
    document.querySelectorAll('[data-jump-filters]').forEach((b) => { b.hidden = false; });
    renderHero();
    buildFilters();
    Object.assign(state, initialState());
    update(true);
    document.documentElement.classList.add('is-ready');
  }

  /* ---------- Sharing ---------- */

  let toastTimer = 0;
  function toast(message) {
    els.toast.textContent = message;
    els.toast.classList.add('is-visible');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => els.toast.classList.remove('is-visible'), 3200);
  }

  async function share() {
    const url = location.href;
    const range = model ? longRange(model.days) : '';
    const title = model ? model.festival : 'Lantern Lane Arts Weekend';
    if (navigator.share) {
      try {
        await navigator.share({ title, text: range ? `${title}, ${range}` : title, url });
        return;
      } catch (err) {
        if (err && err.name === 'AbortError') return; // the visitor closed the share sheet
      }
    }
    try {
      await navigator.clipboard.writeText(url);
      toast(model && isFiltered() ? 'Link copied. It opens with your filters.' : 'Link copied');
    } catch (_) {
      toast('Copy the address from your browser bar to share it');
    }
  }

  /* ---------- Events ---------- */

  els.form.addEventListener('submit', (e) => e.preventDefault());
  els.form.addEventListener('change', (e) => {
    const input = e.target;
    if (!model || !(input instanceof HTMLInputElement)) return;
    if (input.name === 'day') {
      state.day = input.value;
    } else {
      const set = input.name === 'type' ? state.types : state.venues;
      if (input.checked) set.add(input.value); else set.delete(input.value);
    }
    update(true);
  });

  document.addEventListener('click', (e) => {
    const target = e.target instanceof Element ? e.target : null;
    if (!target) return;

    if (target.closest('[data-share]')) { share(); return; }

    if (target.closest('[data-jump-filters]')) {
      els.filters.scrollIntoView({ behavior: reduceMotion.matches ? 'auto' : 'smooth', block: 'start' });
      const first = els.form.querySelector('input:checked') || els.form.querySelector('input');
      if (first) first.focus({ preventScroll: true });
      return;
    }

    if (!model) return;
    const relax = target.closest('[data-relax]');
    const clear = target.closest('[data-clear]');
    if (!relax && !clear) return;

    if (clear) {
      state.day = 'all';
      state.types.clear();
      state.venues.clear();
    } else {
      const group = relax.getAttribute('data-relax');
      if (group === 'day') state.day = 'all';
      if (group === 'type') state.types.clear();
      if (group === 'venue') state.venues.clear();
    }
    update(true);
    // The clicked button may have just disappeared; keep keyboard focus somewhere sensible.
    els.results.focus({ preventScroll: true });
  });

  // Keep "On now" / "Finished" labels current during the weekend.
  setInterval(() => { if (model) applyStatuses(); }, 30000);
  document.addEventListener('visibilitychange', () => {
    if (model && document.visibilityState === 'visible') applyStatuses();
  });

  load();
})();
