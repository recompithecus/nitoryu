// Brave Fencer Musashi second screen: MOCK-UP view logic (docs/UI-DIRECTION.md).
// tick(state, env) gets the newest feed line (docs/FEED.md) and the window size; it returns the
// properties of Main in main.slint, which only draws. Everything is laid out on one native
// canvas in whole native px and drawn at one integer scale S (§4.1): plan(w, h, hud) picks S,
// the form and the ladder step; every edge then sits on the S grid.

const MOTION = true;  // false: every move shows its end state at once (reduced motion)

// ---- Tokens (§4.2) -------------------------------------------------------------------------
const T = {
    hp: '#f8d800', miss: '#f80000', bp: '#00f850', frame: '#000000',
    gold: ['#181000', '#403008', '#503810', '#705010', '#988020', '#c09828', '#e8d038', '#f8f048'],
    rivet: '#e8e8c0', well: '#404040', rim: '#f8f8f8', rimIn: '#b3badd', slot: '#00045c',
    tired: '#b8b8e0', flash: '#f8f8f8', spoil: '#f8e030',
    fill: [[0x00, 0x04, 0x5c], [0x00, 0x04, 0xcd]],   // window body, top to bottom
    title: [[0x00, 0x08, 0xc0], [0x00, 0x00, 0xb0]],  // window title bar
};
const FILL_STEPS = 15, TITLE_STEPS = 3;  // the gradients in bands (15-bit colour, as the PS1)

// ---- Measures, native px (§4.1, §6; HUD offsets measured on g1, docs/HANDOFF-rebuild.md) ---
const K = {
    S_MAX: 6, GAP: 8, STRIP_ASPECT: 2.6, PITCH: [12, 8, 6, 5],
    TOP: 2, SIDE: 4, SIDE_MIN: 2,     // the HUD sits 2 px from the top edge, the dials 4 px in
    HUD_H: 40, HUD_L: 122, HUD_R: 123, HUD_PAIR: 2,
    WIN_W: 134, WIN_H: 85, WIN_BARE: 71,
    FIND_W: 112, FIND_GAP: 6, SCROLL_W: 132, QUIET_H: 90, QUIET_STRIP_H: 62, FIND_PITCH: 14,
    TAB_H: 14, HIT: 48, STALE_S: 5, FLASH_S: 2 / 30, MOVE_S: 0.4,
    TIRED_W: 92, OVERHANG: 4, // "Tired" + gauge; the now marker's half width past the ruler
};
const ADV = 8, NARROW = 6, CELL_H = 9;
const GLYPHS = ' !"#$%&\'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~\x7f·¤';
const CLOCK = '0123456789:-';  // the clock sheets' order (tools/make-font.py)
// The clock at multiple m: ink m native px a glyph pixel, a 1 px outline; neighbours share
// one outline column, so a digit advances 6m + 1 and the colon 2m + 1. 'HH:MM': 4 digits, a colon.
const clockW = m => 4 * (6 * m + 1) + 2 * m + 2;
const clockH = m => 6 * m + 2;
const FINDS = [['bincho', 'Bincho'], ['minku', 'Minku'], ['figures', 'Figures'], ['armor', 'Armor'], ['techniques', 'Techniques']];
const FIND_ART = { bincho: 'bincho', minku: 'minku', figures: 'figure', armor: 'armor', techniques: 'technique' };
const SCROLLS = { earth: 'Earth', water: 'Water', fire: 'Fire', wind: 'Wind', sky: 'Sky' };

const box = (x, y, w, h) => ({ x, y, w, h });
const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));

// ---- Layout --------------------------------------------------------------------------------
// The day tier at clock multiple m, ruler pitch p (px per hour), tiredness inline or on its
// own row. cw: the content width (ruler, clock line); w adds the marker's overhang.
function dayBlock(m, p, inline) {
    const line = inline ? clockW(m) + K.GAP + K.TIRED_W : Math.max(clockW(m), K.TIRED_W);
    const cw = Math.max(24 * p, line);
    return { m, p, inline, cw, w: cw + 2 * K.OVERHANG, h: clockH(m) + 22 + (inline ? 0 : 12) };
}

// The ladder (§5.4) as a preference order: S first (outside), then the ruler pitch, then the
// tiredness inline, then the 3x clock; gaps yield first (every form tests at the 8 px minimum).
function* ladder() {
    for (const p of K.PITCH) for (const inline of [true, false]) for (const m of [3, 2]) yield dayBlock(m, p, inline);
}

// The minimum size of each form at one day block; hud = false drops the band.
function need(form, d, hud, G) {
    const hudH = hud ? K.HUD_H : 0;
    if (form === 'row') {
        const content = Math.max(d.cw, K.WIN_W + G + K.SCROLL_W);
        return {
            w: Math.max(content + 2 * K.OVERHANG + 2 * K.SIDE_MIN, hud ? 2 * K.SIDE + K.HUD_L + K.HUD_R + G : 0),
            h: K.TOP + hudH + (hud ? G : 0) + d.h + G + Math.max(K.WIN_H, K.QUIET_H) + G,
        };
    }
    if (form === 'stack' || form === 'pages') {
        const cw = Math.max(d.cw, K.WIN_W, K.SCROLL_W, hud ? Math.max(K.HUD_L, K.HUD_R) : 0);
        const lower = form === 'pages' ? K.TAB_H + 4 + Math.max(K.WIN_H, K.QUIET_H)
            : K.WIN_H + G + K.QUIET_H;
        return {
            w: Math.max(cw, d.cw + 2 * K.OVERHANG) + 2 * K.SIDE_MIN,
            h: K.TOP + (hud ? 2 * K.HUD_H + K.HUD_PAIR + G : 0) + d.h + G + lower + G,
        };
    }
    const dw = Math.max(d.w, K.OVERHANG + 2 * K.FIND_W + K.FIND_GAP, K.SCROLL_W);  // strip
    return {
        w: 2 * K.SIDE + (hud ? K.HUD_L + K.HUD_R + 2 * G : 0) + dw + G + K.WIN_W,
        h: Math.max(K.TOP + K.WIN_H + 2, hud ? K.TOP + K.HUD_H + 2 : 0, K.TOP + d.h + G + K.QUIET_STRIP_H + G),
    };
}

function fit(form, W, H, hud, G = K.GAP) {
    for (const d of ladder()) {
        const n = need(form, d, hud, G);
        if (n.w <= W && n.h <= H) return d;
    }
    return null;
}

const planCache = new Map();
// plan(w, h, hud): S, the native canvas, the form and every block's box in native px. Pure.
function plan(w, h, hud = true) {
    const key = `${w}x${h}${hud}`;
    if (planCache.has(key)) return planCache.get(key);
    let out = null;
    for (let S = K.S_MAX; S >= 1 && !out; S--) {
        const W = Math.floor(w / S), H = Math.floor(h / S);
        const fits = {};
        for (const f of ['row', 'stack', 'strip']) fits[f] = fit(f, W, H, hud);
        let form = null;
        if (fits.strip && w >= K.STRIP_ASPECT * h) form = 'strip';
        else if (fits.row) form = 'row';
        else if (fits.stack) form = 'stack';
        else if (fits.strip) form = 'strip';
        if (form) out = place(form, fits[form], S, W, H, w, h, hud, K.GAP);
    }
    // The last rung (§5): two pages at S = 1, behind a tab bar under the day. Below every
    // target size, the gaps may then go under 8 (to 2) before anything leaves the window.
    const W1 = Math.floor(w), H1 = Math.floor(h);
    for (const G of [K.GAP, 2]) {
        for (const form of G === K.GAP ? ['pages'] : ['row', 'strip', 'stack', 'pages']) {
            if (out) break;
            const d = fit(form, W1, H1, hud, G);
            if (d) out = place(form, d, 1, W1, H1, w, h, hud, G);
        }
    }
    // Smaller still (under 138 wide, or under about 176 tall when narrower than a strip): below
    // the floor, the pages rung is drawn as is and the window cuts it (marked cut).
    if (!out) out = { ...place('pages', dayBlock(2, 5, false), 1, W1, H1, w, h, hud, 2), cut: true };
    planCache.set(key, out);
    return out;
}

// The day tier's parts, relative to the canvas: clock, tiredness text and gauge, ruler, labels.
function dayParts(d, x, y) {
    const ch = clockH(d.m), clock = box(x, y, clockW(d.m), ch);
    const tiredY = d.inline ? y + ch - 8 : y + ch + 4;
    const tiredX = d.inline ? x + d.cw - K.TIRED_W : x;
    const rulerY = y + ch + 4 + (d.inline ? 0 : 12);
    return {
        clock, tired: box(tiredX, tiredY, 40, 8), gauge: box(tiredX + 43, tiredY + 2, 49, 4),
        ruler: box(x, rulerY, 24 * d.p, 8), labels: box(x, rulerY + 10, 24 * d.p, 8),
        box: box(x - K.OVERHANG, y, d.w, d.h),
    };
}

function place(form, d, S, W, H, w, h, hud, G) {
    const ox = Math.floor((w - W * S) / 2), oy = Math.floor((h - H * S) / 2);
    const p = { S, W, H, ox, oy, form, hud, m: d.m, pitch: d.p, inline: d.inline, tabs: [] };
    const hudH = hud ? K.HUD_H : 0;
    if (form === 'row') {
        const content = Math.max(d.cw, K.WIN_W + G + K.SCROLL_W);
        const x = Math.floor((W - content - 2 * K.OVERHANG) / 2) + K.OVERHANG;
        const lower = Math.max(K.WIN_H, K.QUIET_H);
        const gaps = hud ? 3 : 2;
        const g = Math.floor((H - K.TOP - hudH - d.h - lower) / gaps);
        const dayY = K.TOP + (hud ? hudH + g : 0), lowY = dayY + d.h + g;
        const gx = clamp(content - K.WIN_W - K.SCROLL_W, G, 16);
        Object.assign(p, {
            hudL: box(K.SIDE, K.TOP, K.HUD_L, K.HUD_H), hudR: box(W - K.SIDE - K.HUD_R, K.TOP, K.HUD_R, K.HUD_H),
            day: dayParts(d, x, dayY), window: box(x, lowY, K.WIN_W, K.WIN_H),
            quiet: box(x + K.WIN_W + gx, lowY, K.SCROLL_W, K.QUIET_H), quietForm: 'column',
        });
    } else if (form === 'stack' || form === 'pages') {
        const cw = Math.max(d.cw, K.WIN_W, K.SCROLL_W, hud ? Math.max(K.HUD_L, K.HUD_R) : 0);
        const tw = Math.max(cw, d.cw + 2 * K.OVERHANG);
        const x = Math.max(K.SIDE_MIN, Math.floor((W - tw) / 2)) + Math.floor((tw - cw) / 2);
        const bandH = hud ? 2 * K.HUD_H + K.HUD_PAIR : 0;
        const lower = form === 'pages' ? K.TAB_H + 4 + Math.max(K.WIN_H, K.QUIET_H) : K.WIN_H + K.QUIET_H;
        const gaps = (hud ? 1 : 0) + (form === 'pages' ? 2 : 3);
        const g = Math.floor((H - K.TOP - bandH - d.h - lower) / gaps);
        const dayY = K.TOP + (hud ? bandH + g : 0);
        const lowY = dayY + d.h + g;
        Object.assign(p, {
            hudL: box(x, K.TOP, K.HUD_L, K.HUD_H), hudR: box(x + cw - K.HUD_R, K.TOP + K.HUD_H + K.HUD_PAIR, K.HUD_R, K.HUD_H),
            day: dayParts(d, clamp(x, K.OVERHANG, W - K.OVERHANG - d.cw), dayY), quietForm: 'column',
        });
        if (form === 'stack') {
            p.window = box(x, lowY, K.WIN_W, K.WIN_H);
            p.quiet = box(x, lowY + K.WIN_H + g, K.SCROLL_W, K.QUIET_H);
        } else {
            const half = Math.floor(cw / 2);
            const hitH = Math.max(K.TAB_H, Math.ceil(K.HIT / S));
            const hy = clamp(lowY + K.TAB_H / 2 - hitH / 2, 0, H - hitH);
            p.tabs = [['items', 'ITEMS'], ['found', 'FOUND']].map(([id, label], i) => ({
                id, label, ...box(x + i * half, lowY, half - (i ? 0 : 2), K.TAB_H),
                hit: box(x + i * half, hy, half - (i ? 0 : 2), hitH),
            }));
            const pageY = lowY + K.TAB_H + 4;
            p.window = box(x, pageY, K.WIN_W, K.WIN_H);
            p.quiet = box(x, pageY, K.SCROLL_W, K.QUIET_H);
        }
    } else {  // strip
        const dw = Math.max(d.w, K.OVERHANG + 2 * K.FIND_W + K.FIND_GAP, K.SCROLL_W);
        const used = 2 * K.SIDE + (hud ? K.HUD_L + K.HUD_R : 0) + dw + K.WIN_W;
        const g = Math.floor((W - used) / (hud ? 3 : 1));
        const dayX = K.SIDE + (hud ? K.HUD_L + g : 0) + K.OVERHANG;
        const gv = Math.floor((H - K.TOP - d.h - K.QUIET_STRIP_H) / 2);
        Object.assign(p, {
            hudL: box(K.SIDE, K.TOP, K.HUD_L, K.HUD_H), hudR: box(W - K.SIDE - K.HUD_R, K.TOP, K.HUD_R, K.HUD_H),
            day: dayParts(d, dayX, K.TOP),
            window: box(dayX - K.OVERHANG + dw + g, K.TOP, K.WIN_W, K.WIN_H),
            quiet: box(dayX, K.TOP + d.h + gv, 2 * K.FIND_W + K.FIND_GAP, K.QUIET_STRIP_H), quietForm: 'strip',
        });
    }
    if (!hud) { delete p.hudL; delete p.hudR; }
    return p;
}

// ---- Model (from the feed) -----------------------------------------------------------------
const two = n => String(n).padStart(2, '0');
function gameTime(min) {
    const h = Math.floor(min / 60), m = Math.round(min % 60);
    return h > 0 ? `${h}h${two(m)}` : `${m}m`;
}
function cut(s, cells) {
    return s.length <= cells ? s : s.slice(0, Math.max(0, cells - 3)) + '...';
}
const hud3 = v => (Array.isArray(v) ? v : [0, 0]).map(n => clamp(Math.round(n), 0, 999));  // 3-cell fields
const ITEM_ART = (it) => (it.id === 'bread' || it.id === 'milk') ? `item-${it.id}-${clamp(it.stage ?? 0, 0, 2)}` : `item-${it.id}`;

function model(s) {
    const c = s.clock && typeof s.clock.min === 'number' ? s.clock : null;
    const f = s.fusion ?? {};
    const held = (f.learned ?? []).find(x => x.id === f.active);
    const bag = (Array.isArray(s.bag) ? s.bag : []).slice(0, 12).map(it => {
        const perish = it.next_min != null && it.stage_min > 0;
        return { key: `${it.id}|${it.name}`, name: it.name, art: ITEM_ART(it), next: perish ? it.next_min : null,
            frac: perish ? clamp(it.next_min / it.stage_min, 0, 1) : null };
    });
    const soon = bag.filter(b => b.next != null).sort((a, b) => a.next - b.next)[0] ?? null;
    const sc = s.scrolls ?? {};
    const found = (Array.isArray(sc) ? sc : sc.found ?? []).filter(k => SCROLLS[k]);
    const equipped = found.includes(sc.equipped) ? sc.equipped : null;
    return {
        hp: hud3(s.hp), bp: hud3(s.bp), money: clamp(Math.floor(s.drans ?? 0), 0, 9999999),
        skill: held ? held.name : 'Fusion',
        day: c ? c.day : null, dow: c ? c.dow : '', min: c ? clamp(Math.floor(c.min), 0, 1439) : null,
        tired: c && typeof s.sleep === 'number' ? clamp(s.sleep, 0, 1) : null,
        bag, soon, hasBag: Array.isArray(s.bag),
        scrolls: equipped ? [equipped, ...found.filter(k => k !== equipped)] : found, equipped,
        finds: FINDS.filter(([k]) => (s[k] ?? 0) >= 1).map(([k, word]) => ({ k, word, n: Math.min(99, s[k]) })),
    };
}

// ---- Drawing helpers: everything in native px; Slint multiplies by S -----------------------
const col = h => `color:${h}`;
const hex = rgb => '#' + rgb.map(v => v.toString(16).padStart(2, '0')).join('');
function band(stops, i, n) {  // colour i of n bands between two stops, on 8-bit values
    return hex(stops[0].map((v, k) => Math.round(v + (stops[1][k] - v) * (n > 1 ? i / (n - 1) : 0))));
}
function gradient(out, x, y, w, h, stops, steps) {  // horizontal bands, top to bottom
    let y0 = 0;
    for (let r = 1; r <= h; r++) {
        const lv = k => Math.round((steps - 1) * k / Math.max(1, h - 1));
        if (r === h || lv(r) !== lv(y0)) {
            out.push({ x, y: y + y0, w, h: r - y0, c: col(band(stops, lv(y0), steps)) });
            y0 = r;
        }
    }
}
// A glyph run: one sprite per glyph from the ink's sheet. adv 8 (the HUD face) or 6 (the
// narrow Day line: a 7-wide clip, so neighbours overlap only on outline pixels).
function clockRun(out, str, x, y, ink, m) {
    const cell = 6 * m + 2;
    for (const ch of str) {
        const k = CLOCK.indexOf(ch), colon = ch === ':';
        const sx = k * cell + (colon ? 2 * m : 0), sw = colon ? 2 * m + 2 : cell;
        out.push({ x, y, w: sw, h: cell, sx, sy: 0, sw, sh: cell, src: `img:art/clock-${ink}-${m}.png` });
        x += sw - 1;
    }
    return out;
}
function run(out, str, x, y, ink, m = 1, adv = ADV) {
    const clip = adv === ADV ? 8 : 7;
    for (let i = 0; i < str.length; i++) {
        const k = GLYPHS.indexOf(str[i]);
        if (k <= 0) continue;
        out.push({ x: x + i * adv * m, y, w: clip * m, h: CELL_H * m, sx: (k % 16) * 8, sy: Math.floor(k / 16) * CELL_H,
            sw: clip, sh: CELL_H, src: `img:art/font-${ink}.png` });
    }
    return out;
}
// The run's drawn width: the last 8 px cell ends in an empty column; a narrow cell is 7 wide.
const runW = (str, m = 1, adv = ADV) => (adv === ADV ? str.length * 8 - 1 : str.length * 6 + 1) * m;
const runRight = (out, str, right, y, ink, m = 1, adv = ADV) => run(out, str, right - runW(str, m, adv), y, ink, m, adv);
const sprite = (out, name, x, y, w, h) => out.push({ x, y, w, h, sx: 0, sy: 0, sw: w, sh: h, src: `img:art/${name}.png` });
// A bar in the HUD's construction: a 1 px black frame round a 2 px fill (§6.1).
function bar(out, x, y, w, parts) {
    out.push({ x, y, w, h: 4, c: col(T.frame) });
    let at = x + 1;
    for (const [len, c] of parts) if (len > 0) { out.push({ x: at, y: y + 1, w: len, h: 2, c: col(c) }); at += len; }
}

// ---- The static layer: frames, wells, dials, icons and text --------------------------------
function drawHud(p, m, o) {
    if (!p.hudL) return;
    const L = p.hudL, R = p.hudR;
    sprite(o.art, 'dial', L.x, L.y, 39, 39);
    run(o.text, `HP·${m.hp[0]}/${m.hp[1]}`, L.x + 42, L.y + 12, 'pale');
    run(o.text, `BP·${m.bp[0]}/${m.bp[1]}`, L.x + 42, L.y + 32, 'green');
    run(o.text, '¤', R.x, R.y + 12, 'pale');
    runRight(o.text, String(m.money), R.x + 80, R.y + 12, 'pale');
    run(o.text, cut(m.skill, 10), R.x, R.y + 22, 'blue');
    if (m.day != null) {
        run(o.text, 'Day:', R.x, R.y + 32, 'gold', 1, NARROW);
        runRight(o.text, `${m.day} ${m.dow}`, R.x + 82, R.y + 32, 'gold', 1, NARROW);  // g1: 3 px past the money digits
    }
    sprite(o.art, 'portrait', R.x + 84, R.y, 39, 39);
    o.strings.push(`HP·${m.hp[0]}/${m.hp[1]}`, `BP·${m.bp[0]}/${m.bp[1]}`, String(m.money), cut(m.skill, 10));
    if (m.day != null) o.strings.push('Day:', `${m.day} ${m.dow}`);
}

function drawRuler(p, o) {
    const r = p.day.ruler, P = p.pitch;
    o.base.push({ ...r, c: col(T.gold[1]) });
    o.base.push({ x: r.x + 1, y: r.y + 1, w: r.w - 2, h: 6, c: col(T.gold[3]) });
    o.base.push({ x: r.x + 1, y: r.y + 1, w: r.w - 2, h: 1, c: col(T.gold[5]) });
    o.base.push({ x: r.x + 1, y: r.y + 1, w: 1, h: 5, c: col(T.gold[5]) });
    o.base.push({ x: r.x + 2, y: r.y + 2, w: r.w - 4, h: 4, c: col(T.well) });
    for (const x of [r.x, r.x + r.w - 2]) o.base.push({ x, y: r.y + 3, w: 2, h: 2, c: col(T.rivet) });
    for (const hr of [6, 12, 18]) {
        const s = String(hr);
        run(o.text, s, r.x + hr * P - 4 * s.length + 1, p.day.labels.y, 'quiet');
        o.strings.push(s);
    }
}

function drawWindow(p, m, o) {
    const b = p.window, caption = m.soon != null;
    const h = caption ? K.WIN_H : K.WIN_BARE;
    o.base.push({ x: b.x, y: b.y, w: b.w, h, c: col(T.rim) });
    o.base.push({ x: b.x + 1, y: b.y + 1, w: b.w - 2, h: h - 2, c: col(T.rimIn) });
    gradient(o.base, b.x + 2, b.y + 15, b.w - 4, h - 17, T.fill, FILL_STEPS);
    gradient(o.base, b.x + 2, b.y + 2, b.w - 4, 13, T.title, TITLE_STEPS);
    run(o.text, 'ITEMS', b.x + (b.w - 40) / 2, b.y + 4, 'blue');
    o.strings.push('ITEMS');
    for (let i = 0; i < 12; i++) {
        const x = b.x + 8 + (i % 6) * 20, y = b.y + 21 + Math.floor(i / 6) * 24;
        o.base.push({ x, y, w: 18, h: 18, c: col(T.slot) });
        const it = m.bag[i];
        if (!it) continue;
        sprite(o.art, it.art, x + 1, y + 1, 16, 16);
        if (it.frac != null) {
            const len = Math.round(16 * it.frac);
            bar(o.base, x, y + 19, 18, [[len, T.spoil], [16 - len, T.frame]]);
        }
    }
    if (caption) {
        const t = gameTime(m.soon.next);
        const cells = Math.floor((118 - runW(t) - 8 + 1) / ADV);
        const name = cut(m.soon.name, cells);
        run(o.text, name, b.x + 8, b.y + 69, 'blue');
        runRight(o.text, t, b.x + 126, b.y + 69, 'gold');
        o.strings.push(name, t);
    }
}

function drawQuiet(b, form, m, o) {
    let y = b.y;
    if (m.scrolls.length) {
        let x = b.x;
        m.scrolls.forEach((k, i) => {
            sprite(o.art, `scroll-${k}`, x, y, 16, 16);
            x += 18;
            if (i === 0 && m.equipped) {
                run(o.text, SCROLLS[k], x, y + 4, 'pale');
                o.strings.push(SCROLLS[k]);
                x += runW(SCROLLS[k]) + 5;
            }
        });
        y += 20;
    }
    const rows = form === 'strip' ? Math.ceil(m.finds.length / 2) : m.finds.length;
    m.finds.forEach((f, i) => {
        const c = rows ? Math.floor(i / rows) : 0;
        const x = b.x + c * (K.FIND_W + K.FIND_GAP), fy = y + (i - c * rows) * K.FIND_PITCH + 3;
        sprite(o.art, `find-${FIND_ART[f.k]}`, x, fy, 8, 8);
        run(o.text, f.word, x + 11, fy, 'pale');
        runRight(o.text, String(f.n), x + K.FIND_W, fy, 'gold');
        o.strings.push(f.word, String(f.n));
    });
}

function drawTabs(p, page, o) {
    for (const t of p.tabs) {
        const sel = t.id === page;
        if (sel) gradient(o.base, t.x, t.y, t.w, t.h, T.title, TITLE_STEPS);
        run(o.text, t.label, t.x + Math.floor((t.w - 39) / 2), t.y + 3, sel ? 'blue' : 'quiet');
        o.strings.push(t.label);
    }
}

function drawStatic(p, m, page) {
    const o = { base: [], art: [], text: [], strings: [] };
    drawHud(p, m, o);
    if (m.tired != null) {
        run(o.text, 'Tired', p.day.tired.x, p.day.tired.y, 'pale');
        o.strings.push('Tired');
    }
    drawRuler(p, o);
    const showItems = p.form !== 'pages' || page === 'items';
    const showFound = p.form !== 'pages' || page === 'found';
    if (showItems) drawWindow(p, m, o);
    if (showFound) drawQuiet(p.quiet, p.quietForm, m, o);
    if (p.form === 'pages') drawTabs(p, page, o);
    return o;
}

// ---- The live layer: values that move (bars, ticks, flashes) -------------------------------
function drawLive(p, m, mo) {
    const out = [];
    if (p.hudL) {
        const L = p.hudL;
        const hp = m.hp[1] > 0 ? Math.round(47 * clamp(m.hp[0] / m.hp[1], 0, 1)) : 0;
        const bp = m.bp[1] > 0 ? Math.round(47 * clamp(m.bp[0] / m.bp[1], 0, 1)) : 0;
        bar(out, L.x + 43, L.y + 21, 49, [[hp, T.hp], [47 - hp, T.miss]]);
        bar(out, L.x + 43, L.y + 27, 49, [[bp, T.bp], [47 - bp, T.frame]]);
    }
    if (mo.tired != null) {
        const g = p.day.gauge, len = Math.round(47 * mo.tired);
        bar(out, g.x, g.y, 49, [[len, mo.tired >= 0.7 ? T.miss : T.tired], [47 - len, T.well]]);
        out.push({ x: g.x + 1 + Math.round(47 * 0.7), y: g.y, w: 1, h: 4, c: col(T.frame) });  // the 70 % notch
    }
    const r = p.day.ruler, P = p.pitch;
    for (let hr = 1; hr < 24; hr++) {
        const long = hr % 6 === 0;
        out.push({ x: r.x + hr * P, y: r.y + (long ? 2 : 4), w: 1, h: long ? 4 : 2, c: col(mo.ticksLit ? T.flash : T.gold[0]) });
    }
    if (p.form !== 'pages' || mo.page === 'items') {
        for (const i of mo.wells) {
            const x = p.window.x + 8 + (i % 6) * 20, y = p.window.y + 21 + Math.floor(i / 6) * 24;
            for (const e of [[x, y, 18, 1], [x, y + 17, 18, 1], [x, y, 1, 18], [x + 17, y, 1, 18]])
                out.push({ x: e[0], y: e[1], w: e[2], h: e[3], c: col(T.rim) });
        }
    }
    return out;
}

const markerX = (p, min) => Math.min(24 * p.pitch - 1, Math.floor(min * p.pitch / 60));

// ---- Motion (§8, docs/DIRECTION.md): every move is a function of env.t ---------------------
let mem = null;
function reset() {
    mem = { size: null, sizeAt: 0, settled: false, shown: null, prevKeys: null, newDay: null, flash: {},
            page: 'items', discAt: null, cache: { key: null, o: null } };
}
reset();

function on(name, args) {
    if (name === 'page' && (args[0] === 'items' || args[0] === 'found')) mem.page = args[0];
    return null;
}

// Stepped linear: whole native px from a to b over [at, at + dur].
function stepped(a, b, t, at, dur) {
    if (!MOTION || t >= at + dur) return b;
    if (t < at) return a;
    return Math.round(a + (b - a) * (t - at) / dur);
}

function motion(p, m, t) {
    const mo = { ticksLit: false, wells: [], tired: m.tired, markerX: m.min == null ? null : markerX(p, m.min), busy: false };
    const nd = mem.newDay;
    if (nd && MOTION) {
        const at = nd.at + K.FLASH_S;
        mo.ticksLit = t < nd.at + K.FLASH_S;
        if (mo.markerX != null) mo.markerX = stepped(0, mo.markerX, t, at, K.MOVE_S);
        if (mo.tired != null && nd.tired != null) {
            const px = stepped(Math.round(47 * nd.tired), Math.round(47 * mo.tired), t, at, K.MOVE_S);
            mo.tired = t >= at + K.MOVE_S ? mo.tired : px / 47;
        }
        mo.busy = t < at + K.MOVE_S + 0.05;
    }
    if (MOTION) for (const [i, at] of Object.entries(mem.flash)) {
        if (t - at < K.FLASH_S) { mo.wells.push(Number(i)); mo.busy = true; }
    }
    return mo;
}

// What changed between two shown models: the new day and the wells that changed.
function events(prev, m, prevScene, scene, t) {
    if (!prev) return;
    if (prevScene !== 'field' && scene === 'field' && m.day != null && prev.day != null && m.day > prev.day)
        mem.newDay = { at: t, tired: prev.tired };
    for (let i = 0; i < 12; i++) {
        const a = prev.bag[i]?.key ?? '', b = m.bag[i]?.key ?? '';
        if (a !== b && prev.hasBag && m.hasBag) mem.flash[i] = t;
    }
}

// ---- Tick ----------------------------------------------------------------------------------
function tick(state, env) {
    // Motion runs on the frame's present time (a 1/60 s grid), so a 2-frame flash lasts
    // exactly 4 frames at 60 Hz (view.md); env.t is the fallback.
    const t = env.present_t ?? env.t;
    const size = `${env.w}x${env.h}`;
    if (size !== mem.size) { mem.size = size; mem.sizeAt = t; mem.settled = false; }
    // Compositors resize a new window: draw nothing until the size holds 0.15 s.
    if (!mem.settled && t - mem.sizeAt < 0.15) return { ready: false, busy: true };
    mem.settled = true;
    if (!state || state.valid !== true) {
        mem.shown = null; mem.newDay = null; mem.flash = {};
        return { ready: false, busy: false };
    }
    // Standby (sleep, load, cutscene): the values freeze at the last field state (§8).
    const scene = state.scene === 'field' ? 'field' : 'standby';
    if (scene === 'field' || !mem.shown) {
        const m = model(state);
        if (mem.shown) events(mem.shown.m, m, mem.shown.scene, scene, t);
        mem.shown = { m, scene };
    } else mem.shown.scene = scene;
    const m = mem.shown.m;
    // The feed stopped (§11 error): the last values stay; after 5 s the clock turns quiet.
    if (env.connected !== false) mem.discAt = null;
    else if (mem.discAt == null) mem.discAt = t;
    const stale = mem.discAt != null && t - mem.discAt >= K.STALE_S;

    const p = plan(env.w, env.h);
    const key = `${size}|${mem.page}|${JSON.stringify(m)}`;
    if (mem.cache.key !== key) mem.cache = { key, o: drawStatic(p, m, mem.page) };
    const o = mem.cache.o;
    const mo = motion(p, m, t);
    mo.page = mem.page;
    const clock = [];
    const c = p.day.clock;
    const quiet = m.min == null || stale;
    clockRun(clock, m.min == null ? '--:--' : clockText(m.min), c.x, c.y, quiet ? 'quiet' : 'pale', p.m);
    const r = p.day.ruler;
    return {
        ready: true,
        busy: mo.busy || (mem.discAt != null && !stale),
        s: p.S, ox: p.ox, oy: p.oy, cw: p.W, ch: p.H,
        base: o.base, art: o.art, text: o.text, clock, live: drawLive(p, m, mo),
        // The marker is a one-item list, so it moves in the same frame as the other lists
        // (Slint shows a changed list one frame after a scalar set with it).
        marker: mo.markerX == null ? [] : [{ x: r.x + mo.markerX - 4, y: r.y - 1, w: 9, h: 9, sx: 0, sy: 0, sw: 9, sh: 9, src: 'img:art/marker.png' }],
        hits: p.tabs.map(tb => ({ id: tb.id, ...tb.hit })),
    };
}

const clockText = min => `${two(Math.floor(min / 60))}:${two(min % 60)}`;

// For tests (node): the visible strings at rest, and the drawing, for one state and size.
function inspect(state, w, h, page = 'items') {
    const p = plan(w, h), m = model(state), o = drawStatic(p, m, page);
    const clock = m.min == null ? '--:--' : clockText(m.min);
    return { plan: p, model: m, strings: [clock, ...o.strings], static: o };
}
const palette = () => [
    ...Array.from({ length: FILL_STEPS }, (_, i) => band(T.fill, i, FILL_STEPS)),
    ...Array.from({ length: TITLE_STEPS }, (_, i) => band(T.title, i, TITLE_STEPS)),
    T.hp, T.miss, T.bp, T.frame, ...T.gold, T.rivet, T.well, T.rim, T.rimIn, T.slot, T.tired, T.flash, T.spoil,
];

if (typeof module !== 'undefined') module.exports = { plan, model, tick, on, reset, inspect, palette, K, T, markerX };
