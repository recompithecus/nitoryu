// Brave Fencer Musashi second screen: MOCK-UP layout (docs/UI-DIRECTION.md, as changed by
// docs/UI-CRITIQUE.md rounds 2-5). Split out of view/logic.js, which loads it: node with
// require, the companion's QuickJS with host.readJson and an indirect eval (the companion loads
// one file). makeLayout({ clockMax }) returns the measures, the text metrics and plan(w, h, hud,
// c), which picks S, the form, the ladder step and every position from the size alone. Pure.

var MUSASHI_LAYOUT = function makeLayout(opts) {
const CLOCK_MAX_M = opts.clockMax;   // the largest clock multiple the ladder may pick; null: no cap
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
    TIRED_GAP: 11,                    // empty columns between the clock and the stacked tiredness unit (r5, item 1)
    PARA: 10, WORD_GAP: 6,            // the Fusion paragraph: line pitch (the HUD's), empty columns between names (r5, item 3)
    PAGE_S: 10, STANDBY_S: 1,         // the Fusion page closes by itself after 10 s; standby shows after 1 s (r5, items 3, 4)
};
const ADV = 8, NARROW = 6;   // the advance of the 8 px face and of the narrow face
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
const box = (x, y, w, h) => ({ x, y, w, h });
const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));

// The run's drawn width, to its last outline column.
function runW(str, adv = ADV, own = OWN_ADV) {
    let w = 0;
    for (const ch of str.slice(0, -1)) w += step(ch, adv, own);
    return w + (adv === ADV ? RIGHT : RIGHT_N)(str[str.length - 1]) + 1;
}

// ---- Layout --------------------------------------------------------------------------------
// The content that sizes the lower tiers: perishable foods (caption rows, at most 3), finds,
// an equipped scroll (the Lumina row) and the other found scrolls. REF is the fullest content
// with one caption row: S, the form, the pitch and the clock are chosen against it (critique r2,
// departure 7; caption rows yield to 1 before the clock shrinks). FULL is the fullest content:
// its layout is the frame, and every position of every state comes from it (critique r3,
// decision 1). No content needs more rows than FULL: 5 scrolls fill as many rows unequipped.
// The learned Fusion skills (critique r5, item 3) count too: all 27, in the game's id order.
// The names are the research's words (docs/research.md row 3, AP-World fusion.py), placeholders
// until the game's own words are read; inferred: the id order is the game's own order.
const SKILLS = [['depress', 'Depress'], ['mint', 'Mint'], ['satiate', 'Satiate'], ['antidote', 'Antidote'],
    ['perfume', 'Perfume'], ['stun', 'Stun'], ['gunshot', 'Gunshot'], ['dkick', 'D-kick'], ['hurl', 'Hurl'],
    ['fence', 'Fence'], ['hop', 'Hop'], ['shrink', 'Shrink'], ['bowl', 'Bowl'], ['steel', 'Steel'],
    ['sleepy', 'Sleepy'], ['toxin', 'Toxin'], ['ripoff', 'Rip-off'], ['bo', 'B.O.'], ['firefly', 'Firefly'],
    ['clone', 'Clone'], ['sublime', 'Sublime'], ['acid', 'Acid'], ['map', 'Map'], ['threeway', '3-Way'],
    ['homing', 'Homing'], ['grenade', 'Grenade'], ['javelin', 'Javelin']];
const SKILL_NAME = Object.fromEntries(SKILLS);
const ALL = SKILLS.map(([id]) => id);
const REF = { perish: 1, finds: 5, equipped: true, others: 4, skills: ALL };
const FULL = { perish: K.CAP_MAX, finds: 5, equipped: true, others: 4, skills: ALL };

// The Fusion paragraph (critique r5, item 3): `Fusion:` runs in, then the learned names in id
// order, WORD_GAP empty columns apart (outline to outline), wrapping whole (a name never breaks)
// at `right`; lines pitch PARA. Words at x relative to x0. No names: no paragraph (0 rows).
function paragraph(ids, x0, right) {
    if (!ids || !ids.length) return { words: [], rows: 0, h: 0 };
    const words = [];
    let x = x0, line = 0;
    for (const [s, id] of [['Fusion:', null], ...ids.map(id => [SKILL_NAME[id], id])]) {
        const w = runW(s, NARROW);
        if (x > x0 && x + w > right) { x = x0; line++; }
        words.push({ s, id, x, line, w });
        x += w + K.WORD_GAP;
    }
    return { words, rows: line + 1, h: K.PARA * line + 8 };
}
const winH = (k, titled = true) => (k > 0 ? K.WIN_BASE + K.ROW * k : K.WIN_BARE) - (titled ? 0 : K.TITLE);

// The quiet tier: the Lumina row, the other scrolls 2 a row per finds column, then the finds
// (one column; two on the strip). Rows pitch 14; a row is 8 tall (outline, cap 6, outline).
// Where the names do not stand in a tier (every form but the row form with room for the tier),
// the learned skills are one more finds entry, the `Fusion >` count row, last (critique r5,
// item 3): a ninth row on the 480 column, the sixth cell of the strip's two columns.
function quietRows(c, form, tier = false) {
    const findCols = form === 'strip' ? 2 : 1, perRow = 2 * findCols;
    const count = !tier && c.skills && c.skills.length ? 1 : 0, finds = c.finds + count;
    const rows = (c.equipped ? 1 : 0) + Math.ceil(c.others / perRow) + Math.ceil(finds / findCols);
    return { rows, findCols, perRow, finds, count, h: rows ? K.ROW * (rows - 1) + 8 : 0 };
}

// The largest number of caption rows (at most 3, at least 1 while a perishable food is held)
// for which fits(k) holds; null if none does.
function pickK(perish, fits, force) {
    const lo = perish > 0 ? 1 : 0;
    for (let k = Math.min(perish, K.CAP_MAX); k >= lo; k--) if (fits(k)) return k;
    return force ? lo : null;
}

// The day tier at clock multiple m, ruler pitch p (px per hour), tiredness inline or on its own
// row. cw is the ruler's width: the clock line never passes it (critique r2, defect 1). Inline,
// the tiredness unit is stacked (`Tired` over its gauge, 49 wide) TIRED_GAP after the clock
// (critique r5, item 1).
function dayBlock(m, p, inline) {
    const cw = 24 * p;
    const ok = inline ? clockW(m) + K.TIRED_GAP + K.GAUGE <= cw && clockH(m) >= 13
        : clockW(m) <= cw && K.TIRED_TXT + K.GAUGE <= cw;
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

// The day tier's parts, relative to the canvas: clock, tiredness text and gauge, ruler, labels,
// and the `Standby` word's slot (null when the clock line has no room for it).
// Inline (critique r5, item 1): the stacked unit, `Tired` on its own text row, one empty row,
// the 49x4 gauge, both left-aligned TIRED_GAP after the clock; its bottom row is the clock's.
// `Standby` (r5, item 4) starts TIRED_GAP after the gauge, on the clock's last text row.
// On its own row: `Tired`, 2 px, the gauge, right-aligned to the ruler's end (critique r3, fix 4).
function dayParts(d, x, y) {
    const ch = clockH(d.m), cw = clockW(d.m), clock = box(x, y, cw, ch);
    const tiredX = d.inline ? x + cw + K.TIRED_GAP : x + d.cw - K.TIRED_W;
    const tired = box(tiredX, d.inline ? y + ch - 13 : y + ch + 4, 31, 8);
    const gauge = d.inline ? box(tiredX, y + ch - 4, K.GAUGE, 4) : box(tiredX + K.TIRED_TXT, tired.y + 2, K.GAUGE, 4);
    const rulerY = y + ch + 4 + (d.inline ? 0 : 12);
    const sx = (d.inline ? gauge.x + gauge.w : x + cw) + K.TIRED_GAP, sw = runW('Standby', NARROW);
    return {
        clock, tired, gauge,
        standby: sx + sw <= x + d.cw ? box(sx, y + ch - 8, sw, 8) : null,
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
    if (share >= G) return { g: share, f: G, margin: rest - nG * share, share: Math.ceil(rest / n), flex: nG };
    if (rest - nG * G >= K.MARGIN_MIN) return { g: G, f: G, margin: rest - nG * G, share: G, flex: nG };
    const g = clamp(Math.floor((free - K.MARGIN_MIN) / (nG + fixed)), 0, G);
    return { g, f: g, margin: free - (nG + fixed) * g, share: g, flex: nG };
}
function rowForm(d, W, H, hud, c, G, force) {
    const cw = Math.max(d.cw, K.WIN_W + G + K.QUIET_MIN);
    if (!force && (cw + 2 * K.OVERHANG + 2 * K.SIDE_MIN > W || (hud && 2 * K.SIDE + K.HUD_L + K.HUD_R + G > W))) return null;
    const qw = Math.max(K.QUIET_MIN, cw - K.WIN_W - K.QUIET_GAP);
    // The Fusion tier (critique r5, item 3): every learned name, full width under the lower block.
    // Where it does not fit (below the target sizes), the names go behind the `Fusion >` row, as
    // on the other forms: no capability leaves, and the floor does not rise for it.
    const top = K.TOP + (hud ? K.HUD_H + G : 0);
    const tryTier = tierOn => {
        const q = quietRows(c, 'row', tierOn);
        const lowerOf = k => Math.max(winH(k), q.rows ? K.QUIET_PAD + q.h : 0);
        const para = tierOn ? paragraph(c.skills, 0, cw).h : 0, tier = para ? G + para : 0;
        const k = pickK(c.perish, k => top + d.h + G + lowerOf(k) + tier + K.MARGIN_MIN <= H, false);
        return k == null ? null : { q, lowerOf, para, k };
    };
    let t = tryTier(true) || tryTier(false);
    if (!t && force) {   // placed anyway (below the floor): the names behind the row
        const q2 = quietRows(c, 'row');
        t = { q: q2, para: 0, k: pickK(c.perish, () => false, true), lowerOf: k => Math.max(winH(k), q2.rows ? K.QUIET_PAD + q2.h : 0) };
    }
    if (!t) return null;
    const { q, lowerOf, para, k } = t;
    const lower = lowerOf(k), nG = (hud ? 1 : 0) + 1 + (para ? 1 : 0);
    const free = H - (K.TOP + (hud ? K.HUD_H : 0) + d.h + lower + para);
    const { g, margin, share, flex } = spread(free, nG, G);
    const x = Math.floor((W - cw) / 2);
    const dayY = hud ? K.TOP + K.HUD_H + g : K.TOP, lowY = dayY + d.h + g;
    return {
        k, margin, share, flex, col: { x, right: x + cw }, quietL: q,
        hudL: box(K.SIDE, K.TOP, K.HUD_L, K.HUD_H), hudR: box(W - K.SIDE - K.HUD_R, K.TOP, K.HUD_R, K.HUD_H),
        day: dayParts(d, x, dayY), window: box(x, lowY, K.WIN_W, winH(k)),
        quiet: box(x + cw - qw, lowY + K.QUIET_PAD, qw, q.h),
        fusion: box(x, lowY + lower + g, cw, para), names: para ? 'tier' : 'count',
        page: box(x, lowY, cw, H - margin - lowY),   // the Fusion page, when the names are behind the row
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
    // The Fusion page (critique r5, item 3): from the window's top to the bottom margin.
    out.page = box(x, out.window.y, cw, H - margin - out.window.y);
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
        page: box(dayX, K.TOP + d.h + qg, qw, q.h),   // the Fusion page: the quiet tier's box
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
    const q = quietRows({ finds: c.finds, equipped: !!c.equipped, others: c.others, skills: c.skills }, f.form, f.names === 'tier');
    const out = { ...f, k, window: { ...f.window, h: winH(k, f.form !== 'pages') },
        quietL: { ...f.quietL, ...q }, quiet: { ...f.quiet, h: q.h } };
    if (f.names === 'tier') out.fusion = { ...f.fusion, h: paragraph(c.skills, 0, f.fusion.w).h };
    return out;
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


return { K, ADV, NARROW, RIGHT, RIGHT_N, OWN_ADV, TIGHT, step, runW, clockW, clockH, box, clamp, REF, FULL, winH, plan,
    SKILLS, SKILL_NAME, paragraph };
};
if (typeof module !== 'undefined') module.exports = MUSASHI_LAYOUT;
MUSASHI_LAYOUT;   // the completion value: what the companion's indirect eval returns
