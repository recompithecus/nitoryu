// Brave Fencer Musashi second screen: MOCK-UP view logic (docs/UI-DIRECTION.md, as changed by
// docs/UI-CRITIQUE.md rounds 2-5). tick(state, env) gets the newest feed line (docs/FEED.md)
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
    night: '#181838',   // the night span in the ruler's well: ink.pale's outline colour (critique r5, item 2)
    fill: [[0x00, 0x04, 0x5c], [0x00, 0x04, 0xcd]],   // window body, top to bottom
    title: [[0x00, 0x08, 0xc0], [0x00, 0x00, 0xb0]],  // window title bar
};
const FILL_STEPS = 15, TITLE_STEPS = 3;  // the gradients in bands (15-bit colour, as the PS1)

// The 8 px face: 9-wide sheet cells (a 7 px capital's outline reaches column 8, which the next
// glyph's column 0 shares). The narrow face (6 px advance): 8-wide cells drawn through a 7 clip.
const CELL_H = 9;
// The layout (view/layout.js): the measures K, the text metrics and plan().
const makeLayout = typeof module !== 'undefined' ? require('./layout.js') : (0, eval)(host.readJson('layout.js'));
const { K, ADV, NARROW, RIGHT, RIGHT_N, OWN_ADV, TIGHT, step, runW, clockW, clamp, box, REF, FULL, plan,
    SKILLS, SKILL_NAME, paragraph } = makeLayout({ clockMax: CLOCK_MAX_M });
const GLYPHS = ' !"#$%&\'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~\x7f·¤';
const CLOCK = '0123456789:-';  // the clock sheets' order (tools/make-font.py)
const CLOCK_LEAD = { '-': 1 };  // empty glyph columns before the ink (font.json clock_lead)
const FINDS = [['bincho', 'Bincho'], ['minku', 'Minku'], ['figures', 'Figures'], ['armor', 'Armor'], ['techniques', 'Techniques']];
const FIND_ART = { bincho: 'bincho', minku: 'minku', figures: 'figure', armor: 'armor', techniques: 'technique' };
const SCROLLS = { earth: 'Earth', water: 'Water', fire: 'Fire', wind: 'Wind', sky: 'Sky' };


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
    // Learned skills (docs/FEED.md, critique r5): ids, drawn in the game's id order; the held one
    // (`fusion.active`) is named by the HUD and drawn pale in the list.
    const f = s.fusion ?? {};
    const learned = new Set((Array.isArray(f.learned) ? f.learned : []).map(x => (typeof x === 'string' ? x : x?.id)));
    const skills = SKILLS.map(([id]) => id).filter(id => learned.has(id));
    const held = skills.includes(f.active) ? f.active : null;
    const bag = (Array.isArray(s.bag) ? s.bag : []).slice(0, 12).map(it => (
        { key: `${it.id}|${it.name}`, name: it.name, art: ITEM_ART(it), next: it.next_min ?? null }));
    // Perishable foods, soonest rename first (the caption rows; critique r2, defect 4).
    const perish = bag.filter(b => b.next != null).sort((a, b) => a.next - b.next);
    const sc = s.scrolls ?? {};
    const found = (Array.isArray(sc) ? sc : sc.found ?? []).filter(k => SCROLLS[k]);
    const equipped = found.includes(sc.equipped) ? sc.equipped : null;
    return {
        hp: hud3(s.hp), bp: hud3(s.bp), money: clamp(Math.floor(s.drans ?? 0), 0, 9999999),
        skill: held ? SKILL_NAME[held] : 'Fusion', skills, held,
        day: c ? c.day : null, dow: c ? c.dow : '', min: c ? clamp(Math.floor(c.min), 0, 1439) : null,
        tired: c && typeof s.sleep === 'number' ? clamp(s.sleep, 0, 1) : null,
        bag, perish, hasBag: Array.isArray(s.bag),
        scrolls: equipped ? [equipped, ...found.filter(k => k !== equipped)] : found, equipped,
        finds: FINDS.filter(([k]) => (s[k] ?? 0) >= 1).map(([k, word]) => ({ k, word, n: Math.min(99, s[k]) })),
    };
}
// What the lower tiers must hold (plan's c).
const content = m => ({ perish: m.perish.length, finds: m.finds.length, equipped: !!m.equipped,
    others: m.scrolls.length - (m.equipped ? 1 : 0), skills: m.skills });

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

function drawDay(p, m, o, standby) {
    const r = p.day.ruler, P = p.pitch;
    if (m.tired != null) {
        txt(o, 'day', 'Tired', p.day.tired.x, p.day.tired.y, 'pale', NARROW);
        mark(o, 'day', 'tiredness gauge', p.day.gauge);
    }
    // Standby (critique r5, item 4): the word in the clock line's free run, beside the quiet clock.
    if (standby && p.day.standby) txt(o, 'day', 'Standby', p.day.standby.x, p.day.standby.y, 'quiet', NARROW);
    if (m.min != null) mark(o, 'day', 'now marker', box(r.x, r.y - 1, r.w, 9), 'named by the clock');
    o.base.push({ ...r, c: col(T.gold[1]) });
    o.base.push({ x: r.x + 1, y: r.y + 1, w: r.w - 2, h: 6, c: col(T.gold[3]) });
    o.base.push({ x: r.x + 1, y: r.y + 1, w: r.w - 2, h: 1, c: col(T.gold[5]) });
    o.base.push({ x: r.x + 1, y: r.y + 1, w: 1, h: 5, c: col(T.gold[5]) });
    o.base.push({ x: r.x + 2, y: r.y + 2, w: r.w - 4, h: 4, c: col(T.well) });
    for (const x of [r.x, r.x + r.w - 2]) o.base.push({ x, y: r.y + 3, w: 2, h: 2, c: col(T.rivet) });
    mark(o, 'day', 'ruler', r);
    // The night (critique r5, item 2, a labelled guess): two spans in the well, 00-06 and 18-24,
    // each one column short of the 6 h and 18 h ticks; `Night?` right-aligned to the ruler's end
    // on the label row. A label gives way when under DAY_GAP empty columns would part them.
    for (const [x0, x1] of [[r.x + 2, r.x + 6 * P - 1], [r.x + 18 * P + 1, r.x + r.w - 3]]) {
        o.base.push({ x: x0, y: r.y + 2, w: x1 - x0 + 1, h: 4, c: col(T.night) });
        mark(o, 'day', 'night span', box(x0, r.y + 2, x1 - x0 + 1, 4));
    }
    const nightX = r.x + r.w - runW('Night?', NARROW);
    txt(o, 'day', 'Night?', nightX, p.day.labels.y, 'quiet', NARROW);
    for (const hr of [6, 12, 18]) {
        const s = String(hr), x = r.x + hr * P - 4 * s.length + 1;
        if (nightX - (x + runW(s)) >= K.DAY_GAP) txt(o, 'day', s, x, p.day.labels.y, 'quiet');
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
    const named = (k, x, yy, ink, unit) => {
        icon(o, 'quiet', `scroll-${k}`, x, yy, 8, 8);
        txt(o, 'quiet', SCROLLS[k], x + 8 + K.ICON_GAP, yy, ink, NARROW);
        o.units[unit] = box(x, yy, 8 + K.ICON_GAP + runW(SCROLLS[k], NARROW), 8);   // the ring's unit (r5, item 5)
    };
    if (m.equipped) {
        txt(o, 'quiet', 'Lumina:', g.scrolls[0], y, 'pale', NARROW);
        named(m.equipped, g.scrolls[1], y, 'pale', 'lumina');
        rest = m.scrolls.slice(1);
        y += K.ROW;
    }
    rest.forEach((k, i) => named(k, g.scrolls[i % q.perRow], y + Math.floor(i / q.perRow) * K.ROW, 'quiet', `scroll:${k}`));
    y += Math.ceil(rest.length / q.perRow) * K.ROW;
    const entries = m.finds.length + (q.count ? 1 : 0), rows = Math.ceil(entries / q.findCols);
    const at = i => { const c = Math.floor(i / rows); return [g.finds[c], y + (i - c * rows) * K.ROW]; };
    m.finds.forEach((f, i) => {
        const [x, fy] = at(i);
        icon(o, 'quiet', `find-${FIND_ART[f.k]}`, x, fy, 8, 8);
        txt(o, 'quiet', f.word, x + 8 + K.ICON_GAP, fy, 'pale', NARROW);
        txtRight(o, 'quiet', String(f.n), x + g.fw, fy, 'gold');
        o.units[`find:${f.k}`] = box(x, fy, g.fw, 8);
    });
    // The `Fusion >` count row (critique r5, item 3), last: off the row form the names are one
    // tap away. The icon cell stays empty; the whole row is the tap target, K.HIT tall at least.
    // The chevron is the row's trailing mark (r5 review, finding 2): `>` in ink.pale on the finds
    // column's end, the count ending 6 empty columns before it. The row is a control, not a find:
    // its own block, so its count's different end is the one exemption from the counts' column.
    if (q.count) {
        const [x, fy] = at(m.finds.length), wx = x + 8 + K.ICON_GAP;
        const chevX = x + g.fw - runW('>', NARROW);
        txt(o, 'fusionrow', 'Fusion', wx, fy, 'pale', NARROW);
        txtRight(o, 'fusionrow', String(m.skills.length), chevX - 6, fy, 'gold');
        txt(o, 'fusionrow', '>', chevX, fy, 'pale', NARROW);
        mark(o, 'fusionrow', 'chevron', box(chevX, fy, runW('>', NARROW), 8));
        o.units.fusionrow = box(wx, fy, x + g.fw - wx, 8);
        const hh = Math.max(K.ROW, Math.ceil(K.HIT / p.S));
        o.hits.push({ id: 'fusion', ...box(x, clamp(fy + 4 - Math.floor(hh / 2), 0, p.H - hh), g.fw, hh) });
    }
}

// The Fusion names (critique r5, item 3): the run-in paragraph in a box (the Thor's tier, or the
// page on the other forms). `Fusion:` and the held name in ink.pale, the others in ink.quiet. The
// held skill is marked by the brighter ink only (the parent's override of the spec's red hand: on
// a touch panel the menu cursor looks tappable, and the HUD already names the held skill).
function drawFusion(p, m, o, b) {
    for (const wd of paragraph(m.skills, b.x, b.x + b.w).words) {
        const y = b.y + wd.line * K.PARA;
        txt(o, 'fusion', wd.s, wd.x, y, wd.id == null || wd.id === m.held ? 'pale' : 'quiet', NARROW);
        if (wd.id) o.units[`skill:${wd.id}`] = box(wd.x, y, wd.w, 8);
    }
}

function drawTabs(p, page, o) {
    for (const t of p.tabs) {
        const sel = t.id === page;
        if (sel) gradient(o.base, t.x, t.y, t.w, t.h, T.title, TITLE_STEPS);
        txt(o, 'tabs', t.label, t.x + Math.floor((t.w - runW(t.label)) / 2), t.y + 3, sel ? 'blue' : 'quiet');
    }
}

// fusion: the Fusion page is open (off the row form, with names learned); standby: the
// standby signal shows (critique r5, items 3 and 4).
function drawStatic(p, m, page, fusion = false, standby = false) {
    const o = { base: [], art: [], text: [], strings: [], runs: [], marks: [], units: {}, hits: [] };
    drawHud(p, m, o);
    drawDay(p, m, o, standby);
    const open = fusion && p.names !== 'tier' && m.skills.length > 0;
    const showItems = !(open && p.form !== 'strip') && (p.form !== 'pages' || page === 'items');
    const showFound = !open && (p.form !== 'pages' || page === 'found');
    if (showItems) drawWindow(p, m, o);
    if (showFound) drawQuiet(p, m, o);
    if (open) {
        drawFusion(p, m, o, p.page);
        o.hits.push({ id: 'close', ...p.page });   // a tap anywhere in the page closes it
    }
    if (p.names === 'tier' && p.fusion.h) drawFusion(p, m, o, p.fusion);
    if (p.form === 'pages') drawTabs(p, page, o);
    return o;
}

// ---- The live layer: values that move (bars, ticks, flashes) -------------------------------
function drawLive(p, m, mo, o) {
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
        const night = hr < 6 || hr > 18;   // a gold.0 tick cannot be seen on the night span (r5, item 2)
        out.push({ x: r.x + hr * P, y: r.y + (long ? 2 : 4), w: 1, h: long ? 4 : 2,
            c: col(mo.ticksLit ? T.flash : night ? T.well : T.gold[0]) });
    }
    // The change ring (critique r5, item 5): 1 px of T.flash one pixel outside the changed unit.
    for (const key of mo.rings) {
        const u = o.units[key];
        if (!u) continue;
        for (const e of [[u.x - 1, u.y - 1, u.w + 2, 1], [u.x - 1, u.y + u.h, u.w + 2, 1], [u.x - 1, u.y, 1, u.h], [u.x + u.w, u.y, 1, u.h]])
            out.push({ x: e[0], y: e[1], w: e[2], h: e[3], c: col(T.flash) });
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
            page: 'items', discAt: null, cache: { key: null, o: null },
            ring: {}, fusion: null, standbyAt: null, gap: false };
}
reset();

function on(name, args) {
    if (name === 'page' && (args[0] === 'items' || args[0] === 'found')) mem.page = args[0];
    if (name === 'page' && args[0] === 'fusion') mem.fusion = { at: null };   // opened: timed from the next tick
    if (name === 'page' && args[0] === 'close') mem.fusion = null;
    return null;
}

// Stepped linear: whole native px from a to b over [at, at + dur].
function stepped(a, b, t, at, dur) {
    if (!MOTION || t >= at + dur) return b;
    if (t < at) return a;
    return Math.round(a + (b - a) * (t - at) / dur);
}

function motion(p, m, t) {
    const mo = { ticksLit: false, wells: [], rings: [], tired: m.tired, markerX: m.min == null ? null : markerX(p, m.min), busy: false };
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
    if (MOTION) for (const [key, at] of Object.entries(mem.ring)) {
        if (t - at < K.FLASH_S) { mo.rings.push(key); mo.busy = true; }
    }
    return mo;
}

// What changed between two shown models: the new day and the wells that changed.
function events(prev, m, prevScene, scene, t) {
    if (!prev) return;
    if (prevScene !== 'field' && scene === 'field' && m.day != null && prev.day != null && m.day > prev.day)
        mem.newDay = { at: t, tired: prev.tired };
    let changed = false;
    for (let i = 0; i < 12; i++) {
        const a = prev.bag[i]?.key ?? '', b = m.bag[i]?.key ?? '';
        if (a !== b && prev.hasBag && m.hasBag) { mem.flash[i] = t; changed = true; }
    }
    // The quiet tier (critique r5, item 5): only an arrival or a changed count rings; a row or a
    // name that moves because something arrived above it does not; the held skill does not.
    const ring = key => { mem.ring[key] = t; changed = true; };
    const was = Object.fromEntries(prev.finds.map(f => [f.k, f.n]));
    for (const f of m.finds) if (was[f.k] !== f.n) ring(`find:${f.k}`);
    for (const k of m.scrolls) if (!prev.scrolls.includes(k) && k !== m.equipped) ring(`scroll:${k}`);
    if (m.equipped && m.equipped !== prev.equipped) ring('lumina');
    const fresh = m.skills.filter(id => !prev.skills.includes(id));
    for (const id of fresh) ring(`skill:${id}`);
    if (fresh.length) ring('fusionrow');
    if (changed) mem.fusion = null;   // the page closes, so the change is seen (r5, item 3)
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
        mem.shown = null; mem.newDay = null; mem.flash = {}; mem.ring = {}; mem.fusion = null; mem.standbyAt = null;
        return { ready: false, busy: false };
    }
    // Standby (sleep, load, cutscene): the values freeze at the last field state (§8). After
    // STANDBY_S of standby the clock turns quiet and `Standby` shows (critique r5, item 4).
    const scene = state.scene === 'field' ? 'field' : 'standby';
    if (scene === 'standby' && mem.standbyAt == null) mem.standbyAt = t;
    if (scene === 'field') mem.standbyAt = null;
    const standby = mem.standbyAt != null && t - mem.standbyAt >= K.STANDBY_S;
    if (scene === 'field' || !mem.shown) {
        const m = model(state);
        // No change signal on the first line after a feed gap (as the wells' hasBag guard).
        if (mem.shown && !mem.gap) events(mem.shown.m, m, mem.shown.scene, scene, t);
        mem.shown = { m, scene };
        mem.gap = false;
    } else mem.shown.scene = scene;
    const m = mem.shown.m;
    // The feed stopped (§11 error): the last values stay; after 5 s the clock turns quiet.
    if (env.connected !== false) mem.discAt = null;
    else { if (mem.discAt == null) mem.discAt = t; mem.gap = true; }
    const stale = mem.discAt != null && t - mem.discAt >= K.STALE_S;

    const p = plan(env.w, env.h, HUD, content(m));
    // The Fusion page (critique r5, item 3): off the row form, with names; closes after PAGE_S.
    if (mem.fusion && (p.names === 'tier' || !m.skills.length)) mem.fusion = null;
    if (mem.fusion && mem.fusion.at == null) mem.fusion.at = t;
    if (mem.fusion && t - mem.fusion.at >= K.PAGE_S) mem.fusion = null;
    const key = `${size}|${mem.page}|${!!mem.fusion}|${standby}|${JSON.stringify(m)}`;
    if (mem.cache.key !== key) mem.cache = { key, o: drawStatic(p, m, mem.page, !!mem.fusion, standby) };
    const o = mem.cache.o;
    const mo = motion(p, m, t);
    mo.page = mem.page;
    if (mem.fusion && p.form !== 'strip') mo.wells = [];   // the window is hidden behind the page
    const clock = [];
    const c = p.day.clock;
    const quiet = m.min == null || stale || standby;
    clockRun(clock, m.min == null ? '--:--' : clockText(m.min), c.x, c.y, quiet ? 'quiet' : 'pale', p.m);
    const r = p.day.ruler;
    return {
        ready: true,
        // Keep ticking while a timer runs: the stale clock, the standby hold, the open page.
        busy: mo.busy || (mem.discAt != null && !stale) || (mem.standbyAt != null && !standby) || !!mem.fusion,
        s: p.S, ox: p.ox, oy: p.oy, cw: p.W, ch: p.H,
        base: o.base, art: o.art, text: o.text, clock, live: drawLive(p, m, mo, o),
        // The marker is a one-item list, so it moves in the same frame as the other lists
        // (Slint shows a changed list one frame after a scalar set with it).
        marker: mo.markerX == null ? [] : [{ x: r.x + mo.markerX - 4, y: r.y - 1, w: 9, h: 9, sx: 0, sy: 0, sw: 9, sh: 9, src: 'img:art/marker.png' }],
        hits: [...p.tabs.map(tb => ({ id: tb.id, ...tb.hit })), ...o.hits],
    };
}

const clockText = min => `${two(Math.floor(min / 60))}:${two(min % 60)}`;

// For tests (node): the visible strings at rest, and the drawing, for one state and size.
function inspect(state, w, h, page = 'items', fusion = false, standby = false) {
    const m = model(state), p = plan(w, h, HUD, content(m)), o = drawStatic(p, m, page, fusion, standby);
    const clock = m.min == null ? '--:--' : clockText(m.min);
    return { plan: p, model: m, strings: [clock, ...o.strings], static: o };
}
const palette = () => [
    ...Array.from({ length: FILL_STEPS }, (_, i) => band(T.fill, i, FILL_STEPS)),
    ...Array.from({ length: TITLE_STEPS }, (_, i) => band(T.title, i, TITLE_STEPS)),
    T.hp, T.miss, T.bp, T.frame, ...T.gold, T.rivet, T.well, T.rim, T.rimIn, T.slot, T.tired, T.flash, T.night,
];

if (typeof module !== 'undefined') module.exports = { plan, model, content, tick, on, reset, inspect, palette, K, T, REF, FULL, markerX, runW, RIGHT, RIGHT_N, OWN_ADV, CLOCK_LEAD,
    SKILLS, paragraph };
