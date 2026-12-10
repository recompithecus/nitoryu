// Brave Fencer Musashi second screen: MOCK-UP view logic (docs/UI-DIRECTION.md, as changed by
// docs/UI-CRITIQUE.md rounds 2 and 3). tick(state, env) gets the newest feed line (docs/FEED.md)
// and the window size; it returns the properties of Main in main.slint, which only draws.
// Everything is laid out on one native canvas in whole native px and drawn at one integer scale
// S (§4.1). plan(w, h, hud) picks S, the form, the ladder step and every position from the size
// alone: the frame is the layout of the fullest content (critique r3, decision 1). The content
// only sizes the window (its caption rows grow it down into black kept for them) and fills the
// quiet tier's rows from its fixed first row. Every edge sits on the S grid.

const MOTION = true;  // false: every move shows its end state at once (reduced motion)
const HUD = true;     // false: no HUD band; frees its 42 native rows (the remedy below the floor)
const CLOCK_MAX_M = 3;     // the largest clock multiple the ladder may pick (2..6); null: no cap.
                           // 3: Simon, 2026-12-09 ("the clock is way too big"; he chose 3x)

// ---- Tokens (§4.2) -------------------------------------------------------------------------
const T = {
    hp: '#f8d800', miss: '#f80000', bp: '#00f850', frame: '#000000',
    gold: ['#181000', '#403008', '#503810', '#705010', '#988020', '#c09828', '#e8d038', '#f8f048'],
    rivet: '#e8e8c0', well: '#404040', rim: '#f8f8f8', rimIn: '#b3badd', slot: '#00045c',
    tired: '#b8b8e0', flash: '#f8f8f8',
    fill: [[0x00, 0x04, 0x5c], [0x00, 0x04, 0xcd]],   // window body, top to bottom
    title: [[0x00, 0x08, 0xc0], [0x00, 0x00, 0xb0]],  // window title bar
};
const FILL_STEPS = 15, TITLE_STEPS = 3;  // the gradients in bands (15-bit colour, as the PS1)

// ---- Measures, native px (§4.1, §6; HUD offsets measured on g1, docs/HANDOFF-rebuild.md) ---
const K = {
    S_MAX: 6, GAP: 8, STRIP_ASPECT: 2.6, PITCH: [12, 10, 8, 6, 5], MULT: [6, 5, 4, 3, 2],
    TOP: 2, SIDE: 4, SIDE_MIN: 2,     // the HUD sits 2 px from the top edge, the dials 4 px in
    MARGIN_MIN: 1,                    // the least room under the last tier; the spare height goes there
    CLOCK_GAP: 24,                    // the least room between the clock and an inline tiredness
    HUD_H: 40, HUD_L: 122, HUD_R: 123, HUD_PAIR: 2,
    WIN_W: 134, WIN_BASE: 63, WIN_BARE: 67, TITLE: 13, CAP_MAX: 3, WELLS_W: 118, WELL_PITCH: 20,
    ROW: 14, QUIET_PAD: 4, QUIET_MIN: 96, QUIET_GAP: 16, FIND_MIN: 92, FIND_GAP: 6, ICON_GAP: 3,
    FIND_GUTTER: 32,                  // the strip's gutter between its two finds columns (r3, fix 3)
    TAB_H: 14, HIT: 48, STALE_S: 5, FLASH_S: 2 / 30, MOVE_S: 0.4,
    TIRED_W: 82, TIRED_TXT: 33, GAUGE: 49, OVERHANG: 4, // "Tired" (31) + 2 + gauge; the marker's half width
    DAY_GAP: 6,                       // the least empty columns between `Day:` and its value, outline to outline
};
// The 8 px face: 9-wide sheet cells (a 7 px capital's outline reaches column 8, which the next
// glyph's column 0 shares). The narrow face (6 px advance): 8-wide cells drawn through a 7 clip.
const ADV = 8, NARROW = 6, CELL_H = 9;
const GLYPHS = ' !"#$%&\'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~\x7f·¤';
const CLOCK = '0123456789:-';  // the clock sheets' order (tools/make-font.py)
const CLOCK_LEAD = { '-': 1 };  // empty glyph columns before the ink (font.json clock_lead)
// The last outline column of a glyph in the 8 px face (font.json right), so a right-aligned run
// (a count, a time) ends on its column's edge whatever its last glyph: a `1` ends at 5, not 6.
const SHORT_RIGHT = { 3: "'", 4: '!),.:;`|', 5: '"(-1<>[]cfijlt{}\u00b7' };
const RIGHT = ch => (ch >= 'A' && ch <= 'Z' ? ('BCIJ'.includes(ch) ? 7 : 8)
    : Number(Object.keys(SHORT_RIGHT).find(r => SHORT_RIGHT[r].includes(ch)) ?? 6));
// The same in the narrow face (font.json narrow_right): its capitals are the 5 px ones, so a run
// that ends in `-` ends on the same last ink column as one that ends in `n` (critique r4, finding 3).
const RIGHT_N = ch => (ch >= 'A' && ch <= 'Z' ? (ch === 'I' ? 5 : 6) : RIGHT(ch));
// Glyphs with their own advance in both faces (font.json advances): the apostrophe advances 4, so
// the gap after `Ol'` is a word gap (critique r4, finding 1). TIGHT also closes the word space to
// 4: a crowded day value (critique r4, finding 2).
const OWN_ADV = { "'": 4 }, TIGHT = { ...OWN_ADV, ' ': 4 };
const step = (ch, adv, own) => own[ch] ?? adv;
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
// The content that sizes the lower tiers: perishable foods (caption rows, at most 3), finds,
// an equipped scroll (the Lumina row) and the other found scrolls. REF is the fullest content
// with one caption row: S, the form, the pitch and the clock are chosen against it (critique r2,
// departure 7; caption rows yield to 1 before the clock shrinks). FULL is the fullest content:
// its layout is the frame, and every position of every state comes from it (critique r3,
// decision 1). No content needs more rows than FULL: 5 scrolls fill as many rows unequipped.
const REF = { perish: 1, finds: 5, equipped: true, others: 4 };
const FULL = { perish: K.CAP_MAX, finds: 5, equipped: true, others: 4 };
const winH = (k, titled = true) => (k > 0 ? K.WIN_BASE + K.ROW * k : K.WIN_BARE) - (titled ? 0 : K.TITLE);

// The quiet tier: the Lumina row, the other scrolls 2 a row per finds column, then the finds
// (one column; two on the strip). Rows pitch 14; a row is 8 tall (outline, cap 6, outline).
function quietRows(c, form) {
    const findCols = form === 'strip' ? 2 : 1, perRow = 2 * findCols;
    const rows = (c.equipped ? 1 : 0) + Math.ceil(c.others / perRow) + Math.ceil(c.finds / findCols);
    return { rows, findCols, perRow, h: rows ? K.ROW * (rows - 1) + 8 : 0 };
}

// The largest number of caption rows (at most 3, at least 1 while a perishable food is held)
// for which fits(k) holds; null if none does.
function pickK(perish, fits, force) {
    const lo = perish > 0 ? 1 : 0;
    for (let k = Math.min(perish, K.CAP_MAX); k >= lo; k--) if (fits(k)) return k;
    return force ? lo : null;
}

// The day tier at clock multiple m, ruler pitch p (px per hour), tiredness inline or on its own
// row. cw is the ruler's width: the clock line never passes it (critique r2, defect 1).
function dayBlock(m, p, inline) {
    const cw = 24 * p;
    const ok = inline ? clockW(m) + K.CLOCK_GAP + K.TIRED_W <= cw : clockW(m) <= cw && K.TIRED_TXT + K.GAUGE <= cw;
    return ok ? { m, p, inline, cw, w: cw + 2 * K.OVERHANG, h: clockH(m) + 22 + (inline ? 0 : 12) } : null;
}

// The ladder as a preference order: S first (outside), then the ruler pitch, then the tiredness
// inline, then the largest clock (6x down to 2x); gaps yield first (every form fits at 8).
function* ladder() {
    for (const p of K.PITCH) for (const inline of [true, false]) for (const m of K.MULT) {
        if (CLOCK_MAX_M != null && m > CLOCK_MAX_M) continue;   // capped: the next size down
        const d = dayBlock(m, p, inline);
        if (d) yield d;
    }
}

// The day tier's parts, relative to the canvas: clock, tiredness text and gauge, ruler, labels.
// The tiredness unit (`Tired`, 2 px, the 49-wide gauge: 82) is right-aligned to the ruler's end,
// on the clock's last text row (inline) or on its own row: one gauge length at every size
// (critique r3, fix 4).
function dayParts(d, x, y) {
    const ch = clockH(d.m), clock = box(x, y, clockW(d.m), ch);
    const tiredY = d.inline ? y + ch - 8 : y + ch + 4;
    const tiredX = x + d.cw - K.TIRED_W;
    const rulerY = y + ch + 4 + (d.inline ? 0 : 12);
    return {
        clock, tired: box(tiredX, tiredY, 31, 8),
        gauge: box(tiredX + K.TIRED_TXT, tiredY + 2, K.GAUGE, 4),
        ruler: box(x, rulerY, 24 * d.p, 8), labels: box(x, rulerY + 10, 24 * d.p, 8),
        box: box(x - K.OVERHANG, y, d.w, d.h),
    };
}

// Each form returns its blocks for content c, or null when it does not fit (force: place anyway).
// Vertical rule (2026-12-09, with Simon's 3x clock; it replaces critique r2, defect 1): the clock
// has already taken its size. The height the blocks leave is split evenly, in whole rows, over the
// flexible gaps (under the HUD, between the ruler and the lower block) and the bottom margin; the
// remainder goes to the bottom. Every gap stays at least G: when the even share is under G the
// gaps take G and the margin the rest. Gaps inside the lower block (fixed) stay at G. Only a
// forced plan, short of G gaps, shrinks every gap evenly to keep MARGIN_MIN. share: the even
// share in whole rows rounded up (or G), the most any gap or the margin may be, plus 1 row (A16).
function spread(free, nG, G, fixed = 0) {
    const n = nG + 1, rest = free - fixed * G, share = Math.floor(rest / n);
    if (share >= G) return { g: share, f: G, margin: rest - nG * share, share: Math.ceil(rest / n) };
    if (rest - nG * G >= K.MARGIN_MIN) return { g: G, f: G, margin: rest - nG * G, share: G };
    const g = clamp(Math.floor((free - K.MARGIN_MIN) / (nG + fixed)), 0, G);
    return { g, f: g, margin: free - (nG + fixed) * g, share: g };
}
function rowForm(d, W, H, hud, c, G, force) {
    const cw = Math.max(d.cw, K.WIN_W + G + K.QUIET_MIN);
    if (!force && (cw + 2 * K.OVERHANG + 2 * K.SIDE_MIN > W || (hud && 2 * K.SIDE + K.HUD_L + K.HUD_R + G > W))) return null;
    const qw = Math.max(K.QUIET_MIN, cw - K.WIN_W - K.QUIET_GAP);
    const q = quietRows(c, 'row');
    const lowerOf = k => Math.max(winH(k), q.rows ? K.QUIET_PAD + q.h : 0);
    const top = K.TOP + (hud ? K.HUD_H + G : 0);
    const k = pickK(c.perish, k => top + d.h + G + lowerOf(k) + K.MARGIN_MIN <= H, force);
    if (k == null) return null;
    const lower = lowerOf(k), nG = hud ? 2 : 1;
    const free = H - (K.TOP + (hud ? K.HUD_H : 0) + d.h + lower);
    const { g, margin, share } = spread(free, nG, G);
    const x = Math.floor((W - cw) / 2);
    const dayY = hud ? K.TOP + K.HUD_H + g : K.TOP, lowY = dayY + d.h + g;
    return {
        k, margin, share, col: { x, right: x + cw }, quietL: q,
        hudL: box(K.SIDE, K.TOP, K.HUD_L, K.HUD_H), hudR: box(W - K.SIDE - K.HUD_R, K.TOP, K.HUD_R, K.HUD_H),
        day: dayParts(d, x, dayY), window: box(x, lowY, K.WIN_W, winH(k)),
        quiet: box(x + cw - qw, lowY + K.QUIET_PAD, qw, q.h),
    };
}

function stackForm(d, W, H, hud, c, G, force, pages) {
    const cw = Math.max(d.cw, K.WIN_W, K.QUIET_MIN, hud ? Math.max(K.HUD_L, K.HUD_R) : 0);
    if (!force && Math.max(cw, d.w) + 2 * K.SIDE_MIN > W) return null;
    const q = quietRows(c, 'stack');
    const band = hud ? 2 * K.HUD_H + K.HUD_PAIR : 0;
    // The lower part: the window, then the quiet tier (stack), or one page behind tabs (pages).
    const pageH = k => Math.max(winH(k, false), q.h);
    const lowerOf = k => (pages ? K.TAB_H + 4 + pageH(k) : winH(k) + q.h);
    const nG = (hud ? 1 : 0) + 1 + (!pages && q.rows ? 1 : 0);
    const k = pickK(c.perish, k => K.TOP + band + d.h + lowerOf(k) + nG * G + K.MARGIN_MIN <= H, force);
    if (k == null) return null;
    const free = H - (K.TOP + band + d.h + lowerOf(k));
    const fixed = !pages && q.rows ? 1 : 0;    // window to quiet tier: inside the lower block
    const { g, f, margin, share } = spread(free, nG - fixed, G, fixed);
    const x = Math.max(K.SIDE_MIN, Math.floor((W - cw) / 2));
    const out = { k, margin, share, col: { x, right: x + cw }, quietL: q, tabs: [] };
    out.hudL = box(x, K.TOP, K.HUD_L, K.HUD_H);
    out.hudR = box(x + cw - K.HUD_R, K.TOP + K.HUD_H + K.HUD_PAIR, K.HUD_R, K.HUD_H);
    let y = K.TOP + band;
    if (hud) y += g;
    out.day = dayParts(d, clamp(x, K.OVERHANG, W - K.OVERHANG - d.cw), y);
    y += d.h + g;
    if (pages) {
        out.tabsY = y;
        y += K.TAB_H + 4;
        out.window = box(x, y, cw, winH(k, false));
        out.quiet = box(x, y, cw, q.h);
    } else {
        out.window = box(x, y, cw, winH(k));
        y += winH(k) + (q.rows ? f : 0);
        out.quiet = box(x, y, cw, q.h);
    }
    return out;
}

function stripForm(d, W, H, hud, c, G, force) {
    const qw = Math.max(d.cw, 2 * K.FIND_MIN + K.FIND_GAP);   // the quiet tier never passes the ruler's end
    const dw = qw + 2 * K.OVERHANG;
    const used = 2 * K.SIDE + (hud ? K.HUD_L + K.HUD_R : 0) + dw + K.WIN_W, nG = hud ? 3 : 1;
    const q = quietRows(c, 'strip');
    const dayNeed = K.TOP + d.h + (q.rows ? G + q.h : 0) + K.MARGIN_MIN;
    if (!force && (used + nG * G > W || dayNeed > H || (hud && K.TOP + K.HUD_H + K.MARGIN_MIN > H))) return null;
    const k = pickK(c.perish, k => K.TOP + winH(k) + K.MARGIN_MIN <= H, force);
    if (k == null) return null;
    const g = Math.max(G, Math.floor((W - used) / nG));
    const dayX = K.SIDE + (hud ? K.HUD_L + g : 0) + K.OVERHANG;
    // The day column: the ruler, the even share, the quiet tier, the even share (the window and
    // the HUD clusters stand beside it, from the top).
    const sp = q.rows ? spread(H - (K.TOP + d.h + q.h), 1, G) : { g: 0, margin: H - (K.TOP + d.h), share: H - (K.TOP + d.h) };
    const qg = sp.g, margin = sp.margin, share = sp.share;
    return {
        k, margin, share, col: { x: dayX, right: dayX + qw }, quietL: q,
        hudL: box(K.SIDE, K.TOP, K.HUD_L, K.HUD_H), hudR: box(W - K.SIDE - K.HUD_R, K.TOP, K.HUD_R, K.HUD_H),
        day: dayParts(d, dayX, K.TOP), window: box(dayX - K.OVERHANG + dw + g, K.TOP, K.WIN_W, winH(k)),
        quiet: box(dayX, K.TOP + d.h + qg, qw, q.h),
    };
}

function layout(form, d, W, H, hud, c, G, force = false) {
    if (form === 'row') return rowForm(d, W, H, hud, c, G, force);
    if (form === 'strip') return stripForm(d, W, H, hud, c, G, force);
    return stackForm(d, W, H, hud, c, G, force, form === 'pages');
}

function fit(form, W, H, hud, G = K.GAP) {
    for (const d of ladder()) if (layout(form, d, W, H, hud, REF, G)) return d;
    return null;
}

const frameCache = new Map();
// The frame at a size (critique r3, decision 1): S, the native canvas, the form, the pitch, the
// tiredness place and the clock (picked against REF), and every block's box in native px, laid
// out for FULL. kMax: the caption rows the frame holds with every gap at 8 or more. Pure.
function frame(w, h, hud) {
    const key = `${w}x${h}${hud}`;
    if (frameCache.has(key)) return frameCache.get(key);
    let pick = null;
    for (let S = K.S_MAX; S >= 1 && !pick; S--) {
        const W = Math.floor(w / S), H = Math.floor(h / S);
        const fits = {};
        for (const f of ['row', 'stack', 'strip']) fits[f] = fit(f, W, H, hud);
        let form = null;
        if (fits.strip && w >= K.STRIP_ASPECT * h) form = 'strip';
        else if (fits.row) form = 'row';
        else if (fits.stack) form = 'stack';
        else if (fits.strip) form = 'strip';
        if (form) pick = { form, d: fits[form], S, G: K.GAP };
    }
    // The last rung (§5): two pages at S = 1, behind a tab bar under the day. Below every
    // target size, the gaps may then go under 8 (to 2) before anything leaves the window.
    for (const G of [K.GAP, 2]) {
        for (const form of G === K.GAP ? ['pages'] : ['row', 'strip', 'stack', 'pages']) {
            if (pick) break;
            const d = fit(form, Math.floor(w), Math.floor(h), hud, G);
            if (d) pick = { form, d, S: 1, G };
        }
    }
    // Smaller still: below the floor, the pages rung is drawn as is and the window cuts it.
    const cut = !pick;
    if (cut) pick = { form: 'pages', d: dayBlock(2, 5, false), S: 1, G: 2 };
    const out = place(pick, w, h, hud, FULL, cut);
    out.kMax = out.k;
    frameCache.set(key, out);
    return out;
}

// plan(w, h, hud, c): the frame, with the window sized to c's caption rows (at most kMax; a row
// that comes grows the window down into black kept for it) and the quiet tier to c's rows,
// which fill down from its fixed first row. No position depends on c. Pure.
function plan(w, h, hud = true, c = FULL) {
    const f = frame(w, h, hud);
    const perish = Math.min(c.perish, K.CAP_MAX), k = perish > 0 ? Math.min(perish, f.kMax) : 0;
    const q = quietRows({ finds: c.finds, equipped: !!c.equipped, others: c.others }, f.form);
    return { ...f, k, window: { ...f.window, h: winH(k, f.form !== 'pages') },
        quietL: { ...f.quietL, ...q }, quiet: { ...f.quiet, h: q.h } };
}

// The quiet tier's grid (critique r3, fixes 2 and 3): the finds columns (one; two on the strip,
// 104 + 32 + 104 there, the gutter yielding to 6 when narrower), and two scroll columns in each:
// the column's start and its middle (on one column, the middle of two halves 6 apart).
function quietGrid(x, w, findCols) {
    const two = findCols > 1;
    const fw = two ? Math.max(K.FIND_MIN, Math.floor((w - K.FIND_GUTTER) / 2)) : w;
    const finds = two ? [x, x + w - fw] : [x];
    const half = two ? Math.floor(fw / 2) : Math.floor((fw + K.FIND_GAP) / 2);
    return { fw, finds, scrolls: finds.flatMap(fx => [fx, fx + half]) };
}

function place({ form, d, S, G }, w, h, hud, c, cut) {
    const W = Math.floor(w / S), H = Math.floor(h / S);
    const ox = Math.floor((w - W * S) / 2), oy = Math.floor((h - H * S) / 2);
    const L = layout(form, d, W, H, hud, c, G, true);
    const p = { S, W, H, ox, oy, form, hud, G, m: d.m, pitch: d.p, inline: d.inline, tabs: [], ...L };
    if (cut) p.cut = true;
    p.grid = quietGrid(p.quiet.x, p.quiet.w, p.quietL.findCols);
    const titled = form !== 'pages';
    p.wells = { x: p.window.x + Math.floor((p.window.w - K.WELLS_W) / 2), y: p.window.y + (titled ? 21 : 8), pitch: K.WELL_PITCH };
    if (form === 'pages') {
        const half = Math.floor(p.col.right - p.col.x) >> 1;
        const hitH = Math.max(K.TAB_H, Math.ceil(K.HIT / S));
        const hy = clamp(p.tabsY + K.TAB_H / 2 - hitH / 2, 0, H - hitH);
        p.tabs = [['items', 'ITEMS'], ['found', 'FOUND']].map(([id, label], i) => ({
            id, label, ...box(p.col.x + i * half, p.tabsY, half - (i ? 0 : 2), K.TAB_H),
            hit: box(p.col.x + i * half, hy, half - (i ? 0 : 2), hitH),
        }));
        delete p.tabsY;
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
    const bag = (Array.isArray(s.bag) ? s.bag : []).slice(0, 12).map(it => (
        { key: `${it.id}|${it.name}`, name: it.name, art: ITEM_ART(it), next: it.next_min ?? null }));
    // Perishable foods, soonest rename first (the caption rows; critique r2, defect 4).
    const perish = bag.filter(b => b.next != null).sort((a, b) => a.next - b.next);
    const sc = s.scrolls ?? {};
    const found = (Array.isArray(sc) ? sc : sc.found ?? []).filter(k => SCROLLS[k]);
    const equipped = found.includes(sc.equipped) ? sc.equipped : null;
    return {
        hp: hud3(s.hp), bp: hud3(s.bp), money: clamp(Math.floor(s.drans ?? 0), 0, 9999999),
        skill: held ? held.name : 'Fusion',
        day: c ? c.day : null, dow: c ? c.dow : '', min: c ? clamp(Math.floor(c.min), 0, 1439) : null,
        tired: c && typeof s.sleep === 'number' ? clamp(s.sleep, 0, 1) : null,
        bag, perish, hasBag: Array.isArray(s.bag),
        scrolls: equipped ? [equipped, ...found.filter(k => k !== equipped)] : found, equipped,
        finds: FINDS.filter(([k]) => (s[k] ?? 0) >= 1).map(([k, word]) => ({ k, word, n: Math.min(99, s[k]) })),
    };
}
// What the lower tiers must hold (plan's c).
const content = m => ({ perish: m.perish.length, finds: m.finds.length, equipped: !!m.equipped,
    others: m.scrolls.length - (m.equipped ? 1 : 0) });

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
// The clock: the first glyph's empty lead columns move left of x, so the first ink column
// (its outline included) sits on x, the content column's edge (critique r2, defect 6).
function clockRun(out, str, x, y, ink, m) {
    const cell = 6 * m + 2;
    x -= m * (CLOCK_LEAD[str[0]] ?? 0);
    for (const ch of str) {
        const k = CLOCK.indexOf(ch), colon = ch === ':';
        const sx = k * cell + (colon ? 2 * m : 0), sw = colon ? 2 * m + 2 : cell;
        out.push({ x, y, w: sw, h: cell, sx, sy: 0, sw, sh: cell, src: `img:art/clock-${ink}-${m}.png` });
        x += sw - 1;
    }
    return out;
}
// A glyph run: one sprite per glyph from the ink's sheet. adv 8: the HUD and menu face (9-wide
// cells); adv 6: the narrow face of the Day line and the quiet tier (a 7-wide clip). Neighbours
// overlap only on outline pixels.
function run(out, str, x, y, ink, adv = ADV, own = OWN_ADV) {
    const wide = adv === ADV, cw = wide ? 9 : 8, clip = wide ? 9 : 7;
    let at = x;
    for (const ch of str) {
        const k = GLYPHS.indexOf(ch);
        if (k > 0) out.push({ x: at, y, w: clip, h: CELL_H, sx: (k % 16) * cw, sy: Math.floor(k / 16) * CELL_H,
            sw: clip, sh: CELL_H, src: `img:art/font-${ink}${wide ? '' : '-n'}.png` });
        at += step(ch, adv, own);
    }
    return out;
}
// The run's drawn width, to its last outline column.
function runW(str, adv = ADV, own = OWN_ADV) {
    let w = 0;
    for (const ch of str.slice(0, -1)) w += step(ch, adv, own);
    return w + (adv === ADV ? RIGHT : RIGHT_N)(str[str.length - 1]) + 1;
}
const sprite = (out, name, x, y, w, h) => out.push({ x, y, w, h, sx: 0, sy: 0, sw: w, sh: h, src: `img:art/${name}.png` });
// A bar in the HUD's construction: a 1 px black frame round a 2 px fill (§6.1).
function bar(out, x, y, w, parts) {
    out.push({ x, y, w, h: 4, c: col(T.frame) });
    let at = x + 1;
    for (const [len, c] of parts) if (len > 0) { out.push({ x: at, y: y + 1, w: len, h: 2, c: col(c) }); at += len; }
}
// Text, recorded for the checks: the visible strings, and each run's box and block (A11, A19).
function txt(o, block, s, x, y, ink, adv = ADV, own = OWN_ADV) {
    run(o.text, s, x, y, ink, adv, own);
    o.strings.push(s);
    o.runs.push({ s, block, x, y, w: runW(s, adv, own), h: 8 });
}
const txtRight = (o, block, s, right, y, ink, adv = ADV, own = OWN_ADV) => txt(o, block, s, right - runW(s, adv, own), y, ink, adv, own);
// A mark (icon, bar, gauge, glyph-icon) and why it may stand without a word (A19).
const mark = (o, block, kind, b, exempt = null) => o.marks.push({ block, kind, x: b.x, y: b.y, w: b.w, h: b.h, exempt });
function icon(o, block, name, x, y, w, h, exempt = null) {
    sprite(o.art, name, x, y, w, h);
    mark(o, block, name, box(x, y, w, h), exempt);
}

// ---- The static layer: frames, wells, dials, icons and text --------------------------------
function drawHud(p, m, o) {
    if (!p.hudL) return;
    const L = p.hudL, R = p.hudR;
    icon(o, 'hudL', 'dial', L.x, L.y, 39, 39, 'the HUD dial');
    txt(o, 'hudL', `HP·${m.hp[0]}/${m.hp[1]}`, L.x + 42, L.y + 12, 'pale');
    txt(o, 'hudL', `BP·${m.bp[0]}/${m.bp[1]}`, L.x + 42, L.y + 32, 'green');
    mark(o, 'hudL', 'hp bar', box(L.x + 43, L.y + 21, 49, 4), 'the HUD bar');
    mark(o, 'hudL', 'bp bar', box(L.x + 43, L.y + 27, 49, 4), 'the HUD bar');
    run(o.text, '¤', R.x, R.y + 12, 'pale');
    mark(o, 'hudR', 'money glyph', box(R.x, R.y + 12, 8, 8));
    txtRight(o, 'hudR', String(m.money), R.x + 80, R.y + 12, 'pale');
    txt(o, 'hudR', cut(m.skill, 10), R.x, R.y + 22, 'blue');
    // The Day row stays without a clock: `--` in ink.quiet, the clock's sentinel (critique r3, fix 6).
    // The value and `--` end on one last ink column, R.x + 80 (critique r4, finding 3). A value that
    // comes within DAY_GAP of the label closes its word space to 4 (critique r4, finding 2).
    const dayEnd = R.x + 82, labelEnd = R.x + runW('Day:', NARROW);   // g1: 3 px past the money digits
    txt(o, 'hudR', 'Day:', R.x, R.y + 32, 'gold', NARROW);
    if (m.day != null) {
        const v = `${m.day} ${m.dow}`, crowded = dayEnd - runW(v, NARROW) - labelEnd < K.DAY_GAP;
        txtRight(o, 'hudR', v, dayEnd, R.y + 32, 'gold', NARROW, crowded ? TIGHT : OWN_ADV);
    } else txtRight(o, 'hudR', '--', dayEnd, R.y + 32, 'quiet', NARROW);
    icon(o, 'hudR', 'portrait', R.x + 84, R.y, 39, 39, 'the HUD dial');
}

function drawDay(p, m, o) {
    const r = p.day.ruler, P = p.pitch;
    if (m.tired != null) {
        txt(o, 'day', 'Tired', p.day.tired.x, p.day.tired.y, 'pale', NARROW);
        mark(o, 'day', 'tiredness gauge', p.day.gauge);
    }
    if (m.min != null) mark(o, 'day', 'now marker', box(r.x, r.y - 1, r.w, 9), 'named by the clock');
    o.base.push({ ...r, c: col(T.gold[1]) });
    o.base.push({ x: r.x + 1, y: r.y + 1, w: r.w - 2, h: 6, c: col(T.gold[3]) });
    o.base.push({ x: r.x + 1, y: r.y + 1, w: r.w - 2, h: 1, c: col(T.gold[5]) });
    o.base.push({ x: r.x + 1, y: r.y + 1, w: 1, h: 5, c: col(T.gold[5]) });
    o.base.push({ x: r.x + 2, y: r.y + 2, w: r.w - 4, h: 4, c: col(T.well) });
    for (const x of [r.x, r.x + r.w - 2]) o.base.push({ x, y: r.y + 3, w: 2, h: 2, c: col(T.rivet) });
    mark(o, 'day', 'ruler', r);
    for (const hr of [6, 12, 18]) {
        const s = String(hr);
        txt(o, 'day', s, r.x + hr * P - 4 * s.length + 1, p.day.labels.y, 'quiet');
    }
}

function drawWindow(p, m, o) {
    const b = p.window, titled = p.form !== 'pages', h = b.h;
    o.base.push({ x: b.x, y: b.y, w: b.w, h, c: col(T.rim) });
    o.base.push({ x: b.x + 1, y: b.y + 1, w: b.w - 2, h: h - 2, c: col(T.rimIn) });
    if (titled) {   // on the pages rung the tab names the window (critique r2, defect 10)
        gradient(o.base, b.x + 2, b.y + 15, b.w - 4, h - 17, T.fill, FILL_STEPS);
        gradient(o.base, b.x + 2, b.y + 2, b.w - 4, 13, T.title, TITLE_STEPS);
        txt(o, 'window', 'ITEMS', b.x + Math.floor((b.w - runW('ITEMS')) / 2), b.y + 4, 'blue');
    } else gradient(o.base, b.x + 2, b.y + 2, b.w - 4, h - 4, T.fill, FILL_STEPS);
    const W0 = p.wells, wx = W0.x - b.x;
    for (let i = 0; i < 12; i++) {
        const x = W0.x + (i % 6) * W0.pitch, y = W0.y + Math.floor(i / 6) * W0.pitch;
        o.base.push({ x, y, w: 18, h: 18, c: col(T.slot) });
        const it = m.bag[i];
        if (it) icon(o, 'window', it.art, x + 1, y + 1, 16, 16, 'an item in its well');
    }
    // Caption rows: one per perishable food, soonest first; the game's name, then the game
    // time to its rename in gold, right-aligned (critique r2, defect 4).
    for (let i = 0; i < p.k; i++) {
        const food = m.perish[i], y = W0.y + 2 * W0.pitch + 2 + i * K.ROW;
        const t = gameTime(food.next), right = b.x + b.w - wx;
        const cells = Math.floor((b.w - 2 * wx - runW(t) - 8 + 1) / ADV);
        txt(o, 'window', cut(food.name, cells), b.x + wx, y, 'blue');
        txtRight(o, 'window', t, right, y, 'gold');
    }
}

// The quiet tier, on its grid (p.grid; critique r3, fixes 2 and 3): `Lumina:` on scroll column
// 1 and the equipped scroll's glyph-icon and name in ink.pale on scroll column 2; the other
// scrolls by name in ink.quiet, one a scroll column; then the finds (glyph-icon, word, gold count
// right-aligned to the finds column's end). Rows fill down from the tier's fixed first row. The
// narrow face throughout.
function drawQuiet(p, m, o) {
    const b = p.quiet, q = p.quietL, g = p.grid;
    if (!q.rows) return;
    let y = b.y, rest = m.scrolls;
    const named = (k, x, yy, ink) => {
        icon(o, 'quiet', `scroll-${k}`, x, yy, 8, 8);
        txt(o, 'quiet', SCROLLS[k], x + 8 + K.ICON_GAP, yy, ink, NARROW);
    };
    if (m.equipped) {
        txt(o, 'quiet', 'Lumina:', g.scrolls[0], y, 'pale', NARROW);
        named(m.equipped, g.scrolls[1], y, 'pale');
        rest = m.scrolls.slice(1);
        y += K.ROW;
    }
    rest.forEach((k, i) => named(k, g.scrolls[i % q.perRow], y + Math.floor(i / q.perRow) * K.ROW, 'quiet'));
    y += Math.ceil(rest.length / q.perRow) * K.ROW;
    const rows = Math.ceil(m.finds.length / q.findCols);
    m.finds.forEach((f, i) => {
        const c = Math.floor(i / rows), x = g.finds[c], fy = y + (i - c * rows) * K.ROW;
        icon(o, 'quiet', `find-${FIND_ART[f.k]}`, x, fy, 8, 8);
        txt(o, 'quiet', f.word, x + 8 + K.ICON_GAP, fy, 'pale', NARROW);
        txtRight(o, 'quiet', String(f.n), x + g.fw, fy, 'gold');
    });
}

function drawTabs(p, page, o) {
    for (const t of p.tabs) {
        const sel = t.id === page;
        if (sel) gradient(o.base, t.x, t.y, t.w, t.h, T.title, TITLE_STEPS);
        txt(o, 'tabs', t.label, t.x + Math.floor((t.w - runW(t.label)) / 2), t.y + 3, sel ? 'blue' : 'quiet');
    }
}

function drawStatic(p, m, page) {
    const o = { base: [], art: [], text: [], strings: [], runs: [], marks: [] };
    drawHud(p, m, o);
    drawDay(p, m, o);
    const showItems = p.form !== 'pages' || page === 'items';
    const showFound = p.form !== 'pages' || page === 'found';
    if (showItems) drawWindow(p, m, o);
    if (showFound) drawQuiet(p, m, o);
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
        bar(out, L.x + 43, L.y + 27, 49, [[bp, T.bp], [47 - bp, T.well]]);   // BP's empty part on black (r2, defect 8)
    }
    if (mo.tired != null) {
        const g = p.day.gauge, n = g.w - 2, len = Math.round(n * mo.tired);
        bar(out, g.x, g.y, g.w, [[len, mo.tired >= 0.7 ? T.miss : T.tired], [n - len, T.well]]);
        out.push({ x: g.x + 1 + Math.round(n * 0.7), y: g.y, w: 1, h: 4, c: col(T.frame) });  // the 70 % notch
    }
    const r = p.day.ruler, P = p.pitch;
    for (let hr = 1; hr < 24; hr++) {
        const long = hr % 6 === 0;
        out.push({ x: r.x + hr * P, y: r.y + (long ? 2 : 4), w: 1, h: long ? 4 : 2, c: col(mo.ticksLit ? T.flash : T.gold[0]) });
    }
    if (p.form !== 'pages' || mo.page === 'items') {
        const W0 = p.wells;
        for (const i of mo.wells) {
            const x = W0.x + (i % 6) * W0.pitch, y = W0.y + Math.floor(i / 6) * W0.pitch;
            for (const e of [[x, y, 18, 1], [x, y + 17, 18, 1], [x, y, 1, 18], [x + 17, y, 1, 18]])
                out.push({ x: e[0], y: e[1], w: e[2], h: e[3], c: col(T.rim) });
        }
    }
    return out;
}

// The marker steps with the clock: 15 game minutes are 3 native px at the Thor's pitch of 12.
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

    const p = plan(env.w, env.h, HUD, content(m));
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
    const m = model(state), p = plan(w, h, HUD, content(m)), o = drawStatic(p, m, page);
    const clock = m.min == null ? '--:--' : clockText(m.min);
    return { plan: p, model: m, strings: [clock, ...o.strings], static: o };
}
const palette = () => [
    ...Array.from({ length: FILL_STEPS }, (_, i) => band(T.fill, i, FILL_STEPS)),
    ...Array.from({ length: TITLE_STEPS }, (_, i) => band(T.title, i, TITLE_STEPS)),
    T.hp, T.miss, T.bp, T.frame, ...T.gold, T.rivet, T.well, T.rim, T.rimIn, T.slot, T.tired, T.flash,
];

if (typeof module !== 'undefined') module.exports = { plan, model, content, tick, on, reset, inspect, palette, K, T, REF, FULL, markerX, runW, RIGHT, RIGHT_N, OWN_ADV, CLOCK_LEAD };
