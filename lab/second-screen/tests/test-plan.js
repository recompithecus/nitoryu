// Layout invariants of plan(w, h, hud) (intrinsic-design; UI-DIRECTION.md §5, A10).
// Run on aka: tools/aka.sh tests/run-plan.sh. Prints one line per size; exits 1 on a failure.
// Sizes: every size in §5, the capture ladder, and 1 px either side of each switch of S, form
// or ladder step found by scanning widths and heights.
const { plan, inspect, model, content, K, RIGHT, RIGHT_N, OWN_ADV, CLOCK_LEAD } = require('../view/logic.js');
const fs = require('fs');
const path = require('path');
const font = JSON.parse(fs.readFileSync(path.join(__dirname, '../view/art/font.json'), 'utf8'));

let fail = 0;
const check = (ok, msg) => { if (!ok) { fail++; console.log('  FAIL ' + msg); } };
const inside = (b, W, H) => b.x >= 0 && b.y >= 0 && b.x + b.w <= W && b.y + b.h <= H && b.w > 0 && b.h > 0;
const overlap = (a, b) => a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h;
const whole = b => [b.x, b.y, b.w, b.h].every(Number.isInteger);
const box = (x, y, w, h) => ({ x, y, w, h });
const sig = p => `${p.S}|${p.form}|${p.m}|${p.pitch}|${p.inline}`;

const SECTION5 = [[1240, 1080], [480, 1080], [1320, 260], [620, 540], [1080, 1240], [412, 915], [400, 300]];
const LADDER = [[180, 320], [1320, 140], [1920, 1080], [360, 640]];
const sizes = new Map();
for (const s of [...SECTION5, ...LADDER]) sizes.set(s.join('x'), s);
// Scan for switches along lines through the target shapes; test each switch at -1, 0, +1.
const lines = [...[1080, 540, 260, 140, 915].map(h => ({ fix: 'h', v: h, from: 140, to: 2000 })),
               ...[1240, 480, 412, 1320].map(w => ({ fix: 'w', v: w, from: 140, to: 1600 }))];
let switches = 0;
for (const l of lines) {
    let prev = null;
    for (let x = l.from; x <= l.to; x++) {
        const [w, h] = l.fix === 'h' ? [x, l.v] : [l.v, x];
        const s = sig(plan(w, h));
        if (prev != null && s !== prev) {
            switches++;
            for (const d of [-1, 0, 1]) {
                const sz = l.fix === 'h' ? [x + d - 1, h] : [w, x + d - 1];
                sizes.set(sz.join('x'), sz);
            }
        }
        prev = s;
    }
}

let floor = 0;
const EMPTY_AND_ONE = [{ perish: 0, finds: 0, equipped: false, others: 0 }, { perish: 3, finds: 1, equipped: true, others: 0 },
    { perish: 12, finds: 5, equipped: false, others: 5 }];
// The frame (critique r3, decision 1): every position comes from the size alone. These parts of
// a plan must equal the frame's (plan(w, h, hud), the layout of the fullest content), 0 px.
const framed = p => JSON.stringify({ S: p.S, W: p.W, H: p.H, ox: p.ox, oy: p.oy, form: p.form, m: p.m, pitch: p.pitch,
    hudL: p.hudL, hudR: p.hudR, day: p.day, col: p.col, grid: p.grid, wells: p.wells, tabs: p.tabs, kMax: p.kMax,
    window: [p.window.x, p.window.y, p.window.w], quiet: [p.quiet.x, p.quiet.y, p.quiet.w] });
function checkPlan(w, h, hud, c, name = '') {
    const p = plan(w, h, hud, c);
    const tag = `${w}x${h}${hud ? '' : ' (no HUD)'}${name ? ' ' + name : ''}`;
    if (c) {
        const f = plan(w, h, hud);
        check(framed(p) === framed(f), `${tag}: a position differs from the frame's`);
        check(p.k <= f.kMax && p.window.h <= f.window.h && p.quiet.h <= f.quiet.h, `${tag}: the content outgrows the frame`);
    }
    if (p.cut) { floor++; return p; }   // below the floor: nothing can fit at S = 1 (logic.js)
    check(Number.isInteger(p.S) && p.S >= 1, `${tag}: integer S`);
    check(p.W === Math.floor(w / p.S) && p.H === Math.floor(h / p.S), `${tag}: canvas is the window at S`);
    check(p.ox >= 0 && p.oy >= 0 && p.ox + p.W * p.S <= w && p.oy + p.H * p.S <= h, `${tag}: canvas inside the window`);
    const groups = { hudL: p.hudL, hudR: p.hudR, day: p.day.box, window: p.window, quiet: p.quietL.rows ? p.quiet : null };
    for (const t of p.tabs) groups['tab-' + t.id] = t;
    for (const [k, b] of Object.entries(groups)) {
        if (!b) { check((!hud && k.startsWith('hud')) || k === 'quiet', `${tag}: ${k} missing`); continue; }
        check(inside(b, p.W, p.H), `${tag}: ${k} inside the canvas ${JSON.stringify(b)}`);
        check(whole(b), `${tag}: ${k} on the native grid`);
    }
    const ks = Object.keys(groups).filter(k => groups[k]);
    for (let i = 0; i < ks.length; i++) for (let j = i + 1; j < ks.length; j++) {
        const pair = [ks[i], ks[j]].sort().join('/');
        if (p.form === 'pages' && pair === 'quiet/window') continue;   // one page at a time
        check(!overlap(groups[ks[i]], groups[ks[j]]), `${tag}: ${pair} overlap`);
    }
    // The day tier's parts: inside its box, apart from each other.
    const d = p.day;
    for (const k of ['clock', 'tired', 'gauge', 'ruler', 'labels']) check(inside({ ...d[k], x: d[k].x - d.box.x, y: d[k].y - d.box.y }, d.box.w, d.box.h), `${tag}: day ${k} inside the day box`);
    check(!overlap(d.clock, d.tired) && !overlap(d.clock, d.gauge) && !overlap(d.clock, d.ruler) && !overlap(d.tired, d.ruler), `${tag}: day parts overlap`);
    // Nothing unreachable: both pages one tap away through targets of 48 px or more.
    if (p.form === 'pages') {
        check(p.tabs.length === 2, `${tag}: a tab per page`);
        for (const t of p.tabs) check(t.hit.h * p.S >= K.HIT && inside(t.hit, p.W, p.H), `${tag}: tab ${t.id} hit area`);
        check(!overlap(p.tabs[0].hit, p.tabs[1].hit), `${tag}: tab hit areas overlap`);
    } else check(p.tabs.length === 0 && p.window && p.quiet, `${tag}: every block inline`);
    // The vertical rule (2026-12-09, with the 3x clock; logic.js spread), on the frame: the last
    // tier ends `margin` (1 or more) above the bottom edge; every tier gap is 8 or more (in every
    // state: the positions are the frame's, the blocks no taller); the spare is split evenly, so
    // no gap and not the margin passes the even share by more than 1 row.
    // The row form's lower block is the window and the quiet tier side by side; the Fusion tier
    // (critique r5) stands under it.
    const lowBottom = Math.max(p.window.y + p.window.h, p.quietL.rows ? p.quiet.y + p.quiet.h : 0);
    const tierF = p.names === 'tier' && p.fusion.h ? p.fusion : null;
    const lastBottom = p.form === 'strip' ? p.quiet.y + p.quiet.h : tierF ? tierF.y + tierF.h : lowBottom;
    if (p.G !== 2) {
        // The remainder of the split goes to the bottom: with three flexible gaps (the Thor's Fusion
        // tier, round 5) it can be 3 rows, so the margin may pass the rounded-up share by flex - 1.
        if (!c) check(p.margin >= K.MARGIN_MIN && p.margin <= p.share + Math.max(1, (p.flex ?? 2) - 1) && lastBottom === p.H - p.margin, `${tag}: last tier ends ${p.H - lastBottom} above the edge (margin ${p.margin}, share ${p.share})`);
        const q = p.quietL.rows ? p.quiet : null;
        const lower = box(p.window.x, p.window.y, p.window.w, lowBottom - p.window.y);
        const tiers = ({ row: [p.hudL, p.day.box, lower, tierF], stack: [p.hudR, p.day.box, p.window, q],
            pages: [p.hudR, p.day.box, p.tabs[0]], strip: [p.day.box, q] })[p.form].filter(Boolean);
        for (let i = 1; i < tiers.length; i++) {
            const gap = tiers[i].y - (tiers[i - 1].y + tiers[i - 1].h);
            check(gap >= K.GAP && (c || gap <= p.share + 1), `${tag}: tier gap ${i} is ${gap} (share ${p.share})`);
        }
    }
    check(JSON.stringify(plan(w, h, hud, c)) === JSON.stringify(p), `${tag}: plan is pure`);
    return p;
}

// The drawing at the main sizes for the ideal and the fullest state: every rect and sprite is
// inside the canvas and on the grid, and no two glyph cells overlap (the narrow Day line's
// cells overlap only in their shared outline column, so its advance is the cell here; the
// apostrophe's cell is its own advance, 4). The Day row (critique r4, findings 2 and 3): the
// value or `--` ends on one last ink column, R.x + 80, at least DAY_GAP after the label.
function checkDrawing(w, h, name, state) {
    for (const page of ['items', 'found']) {
        const r = inspect(state, w, h, page), p = r.plan, o = r.static;
        for (const it of [...o.base, ...o.art, ...o.text]) {
            check(inside(it, p.W, p.H) && whole(it), `${w}x${h} ${name}: drawn item outside or off grid ${JSON.stringify(it).slice(0, 90)}`);
        }
        const glyphOf = g => font.glyphs[Math.floor(g.sy / 9) * 16 + g.sx / (g.sw === 7 ? 8 : 9)];
        const cells = o.text.map(g => ({ x: g.x, y: g.y, w: OWN_ADV[glyphOf(g)] ?? (g.sw === 7 ? 6 : 8), h: 8 }));
        let bad = 0;
        for (let i = 0; i < cells.length; i++) for (let j = i + 1; j < cells.length; j++) if (overlap(cells[i], cells[j])) bad++;
        check(bad === 0, `${w}x${h} ${name}: ${bad} glyph cells overlap`);
        // The quiet tier's grid (critique r3, fixes 2 and 3): every glyph-icon and `Lumina:` start
        // on a scroll or finds column; every count ends on a finds column's end; the rows fill
        // down from the frame's first row in 14 px steps.
        const g = p.grid, starts = new Set([...g.scrolls, ...g.finds]), ends = new Set(g.finds.map(x => x + g.fw));
        for (const mk of o.marks.filter(x => x.block === 'quiet')) {
            check(starts.has(mk.x) && (mk.y - p.quiet.y) % K.ROW === 0, `${w}x${h} ${name}: ${mk.kind} at ${mk.x},${mk.y} off the grid`);
        }
        for (const r of o.runs.filter(x => x.block === 'quiet')) {
            if (r.s === 'Lumina:') check(r.x === g.scrolls[0], `${w}x${h} ${name}: Lumina: at x ${r.x}`);
            if (/^\d+$/.test(r.s)) check(ends.has(r.x + r.w), `${w}x${h} ${name}: count ${r.s} ends at ${r.x + r.w}`);
        }
        // The `Fusion >` row (r5 review, finding 2): `>` ends on a finds column's end; the count
        // ends 6 empty columns before the `>` (the one exemption from the counts' column).
        const fr = o.runs.filter(x => x.block === 'fusionrow');
        if (fr.length) {
            const chev = fr.find(x => x.s === '>'), cnt = fr.find(x => /^\d+$/.test(x.s)), word = fr.find(x => x.s === 'Fusion');
            check(chev && cnt && word && ends.has(chev.x + chev.w) && cnt.x + cnt.w === chev.x - 6 && cnt.y === chev.y && word.y === chev.y,
                  `${w}x${h} ${name}: Fusion row ${JSON.stringify(fr)}`);
        }
        if (p.hudR) {
            const [label, value] = o.runs.filter(x => x.block === 'hudR' && x.y === p.hudR.y + 32);
            check(label.s === 'Day:' && value.x + value.w - 2 === p.hudR.x + 80 && value.x - (label.x + label.w) >= K.DAY_GAP,
                  `${w}x${h} ${name}: Day row ${JSON.stringify([label, value])}`);
        }
        if (p.form !== 'pages') break;
    }
}

for (const [w, h] of [...sizes.values()].sort((a, b) => a[0] - b[0] || a[1] - b[1])) {
    const p = checkPlan(w, h, true);
    checkPlan(w, h, false);
    for (const c of EMPTY_AND_ONE) checkPlan(w, h, true, c, JSON.stringify(c));
    console.log(`${w}x${h}: ${p.cut ? 'below the floor, ' : ''}S ${p.S} ${p.W}x${p.H} ${p.form} clock ${p.m}x pitch ${p.pitch} tired ${p.inline ? 'inline' : 'own row'}`);
}
const states = JSON.parse(fs.readFileSync(process.env.STATES, 'utf8'));
for (const [w, h] of [...SECTION5, ...LADDER]) {
    check(!plan(w, h).cut, `${w}x${h}: a target size is below the floor`);
    const ref = sig(plan(w, h));
    for (const [name, st] of Object.entries(states)) {
        checkDrawing(w, h, name, st);
        const c = content(model(st));
        checkPlan(w, h, true, c, name);
        // The hero and the form come from the size alone: the content never changes them.
        check(sig(plan(w, h, true, c)) === ref, `${w}x${h} ${name}: S, form or clock change with the content`);
    }
}
// Both faces' glyph extents, the own advances and the clock's lead columns match the font script.
for (const [ch, r] of Object.entries(font.right)) check(RIGHT(ch) === r, `font: ${ch} ends at ${r}, logic says ${RIGHT(ch)}`);
for (const [ch, r] of Object.entries(font.narrow_right)) check(RIGHT_N(ch) === r, `narrow font: ${ch} ends at ${r}, logic says ${RIGHT_N(ch)}`);
check(JSON.stringify(font.advances) === JSON.stringify(OWN_ADV), `font: own advances ${JSON.stringify(font.advances)}, logic ${JSON.stringify(OWN_ADV)}`);
for (const [ch, l] of Object.entries(font.clock_lead)) if (ch !== ':') check((CLOCK_LEAD[ch] ?? 0) === l, `clock: ${ch} lead ${l}`);
// The frame at the three target sizes, native px: the round-3 review's columns (UI-CRITIQUE.md,
// decision 1 and fixes 2-4: the scroll and finds columns) with the rows of round 5's frame table
// (the 3x clock, the stacked tiredness unit, the Fusion tier on the Thor, the `Fusion >` row).
const FRAME = { '1240x1080': { clock: 51, ruler: 75, window: 102, quiet: 106, kMax: 3, scrolls: [161, 233], finds: [161], fw: 138,
        tired: [106, 58], gauge: [106, 67], standby: 166, fusion: [221, 38], margin: 11 },
    '480x1080': { clock: 93, ruler: 117, window: 144, quiet: 229, kMax: 1, scrolls: [8, 83], finds: [8], fw: 144,
        tired: [103, 100], gauge: [103, 109], standby: null, fusion: null, margin: 11 },
    '1320x260': { clock: 2, ruler: 26, window: 2, quiet: 55, kMax: 3, scrolls: [138, 190, 274, 326], finds: [138, 274], fw: 104,
        tired: [233, 9], gauge: [233, 18], standby: 293, fusion: null, margin: 11 } };
for (const [size, e] of Object.entries(FRAME)) {
    const [w, h] = size.split('x').map(Number), f = plan(w, h), d = f.day;
    const got = { clock: d.clock.y, ruler: d.ruler.y, window: f.window.y, quiet: f.quiet.y, kMax: f.kMax, ...f.grid,
        tired: [d.tired.x, d.tired.y], gauge: [d.gauge.x, d.gauge.y], standby: d.standby ? d.standby.x : null,
        fusion: f.fusion ? [f.fusion.y, f.fusion.h] : null, margin: f.margin };
    const bad = Object.keys(e).filter(k => JSON.stringify(got[k]) !== JSON.stringify(e[k]));
    check(!bad.length, `${size} frame: ${bad.map(k => `${k} ${JSON.stringify(got[k])}`).join(', ')}`);
}
const thor = plan(1240, 1080, true, content(model(states.ideal)));
check(thor.m === 3 && thor.window.h === 91 && thor.day.clock.x === 11 && thor.day.ruler.x + thor.day.ruler.w === 299,
      `Thor ideal: m ${thor.m}, window ${JSON.stringify(thor.window)}`);
const beside = plan(480, 1080);   // round 5: the stacked unit ends on the ruler's end
check(beside.inline && beside.day.gauge.x + beside.day.gauge.w === 152 && beside.day.gauge.w === K.GAUGE,
      `480 tiredness: Tired at ${beside.day.tired.x}, gauge ${JSON.stringify(beside.day.gauge)}`);
// The floor (critique r3, decision 3): for each height, the least width that fits a layout (below
// it the pages rung is cut by the window). A change that moves the floor up fails here; the remedy
// for a window below it is HUD = false in view/logic.js (it frees the HUD band's rows).
// Round 5 (the parent's ruling, 2026-12-10): the `Fusion >` row, the learned-skill names Simon
// asked for, needs 14 rows; it raised 200 (255 -> 591), 260 (204 -> 255) and 160 without the HUD
// (244 -> 342).
const FLOOR = { true: { 120: 591, 140: 591, 160: 591, 180: 591, 200: 591, 240: 255, 260: 255, 300: 138, 1080: 138 },
    false: { 120: 342, 140: 342, 160: 342, 180: 138, 200: 138, 240: 138, 260: 138, 300: 138, 1080: 138 } };
const leastWidth = (h, hud) => { for (let w = 40; w <= 2000; w++) if (!plan(w, h, hud).cut) return w; return null; };
const floorRows = [];
for (const hud of [true, false]) for (const [h, most] of Object.entries(FLOOR[hud])) {
    const least = leastWidth(Number(h), hud);
    check(least != null && least <= most, `floor: ${h} high${hud ? '' : ' (no HUD)'} needs ${least} wide (was ${most})`);
    floorRows.push(`${h}${hud ? '' : 'n'}:${least}`);
}
console.log(`floor, height:least width (n: no HUD): ${floorRows.join(' ')}`);
console.log(`${sizes.size} sizes (${switches} switches, each at -1/0/+1 px; ${floor} plans below the floor), drawings of ${Object.keys(states).length} states`);
console.log(fail ? `${fail} failure(s)` : 'all sizes pass');
process.exit(fail ? 1 : 0);
