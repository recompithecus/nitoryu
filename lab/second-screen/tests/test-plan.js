// Layout invariants of plan(w, h, hud) (intrinsic-design; UI-DIRECTION.md §5, A10).
// Run on aka: tools/aka.sh tests/run-plan.sh. Prints one line per size; exits 1 on a failure.
// Sizes: every size in §5, the capture ladder, and 1 px either side of each switch of S, form
// or ladder step found by scanning widths and heights.
const { plan, inspect, model, content, K, RIGHT, CLOCK_LEAD } = require('../view/logic.js');
const fs = require('fs');
const path = require('path');

let fail = 0;
const check = (ok, msg) => { if (!ok) { fail++; console.log('  FAIL ' + msg); } };
const inside = (b, W, H) => b.x >= 0 && b.y >= 0 && b.x + b.w <= W && b.y + b.h <= H && b.w > 0 && b.h > 0;
const overlap = (a, b) => a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h;
const whole = b => [b.x, b.y, b.w, b.h].every(Number.isInteger);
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
function checkPlan(w, h, hud, c, name = '') {
    const p = plan(w, h, hud, c);
    const tag = `${w}x${h}${hud ? '' : ' (no HUD)'}${name ? ' ' + name : ''}`;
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
    // The vertical rule (critique r2, defect 1): the last tier ends `margin` (1..11) above the
    // bottom edge, at 11 while the gaps can stay at 8 or more; every tier gap is 8 or more.
    const lastBottom = Math.max(...(p.form === 'strip' ? [p.quiet.y + p.quiet.h] :
        [p.window.y + p.window.h, p.quietL.rows ? p.quiet.y + p.quiet.h : 0]));
    if (p.G !== 2) {
        check(p.margin >= K.MARGIN_MIN && p.margin <= K.MARGIN && lastBottom === p.H - p.margin, `${tag}: last tier ends ${p.H - lastBottom} above the edge (margin ${p.margin})`);
        const q = p.quietL.rows ? p.quiet : null;
        const tiers = ({ row: [p.hudL, p.day.box, p.window], stack: [p.hudR, p.day.box, p.window, q],
            pages: [p.hudR, p.day.box, p.tabs[0]], strip: [p.day.box, q] })[p.form].filter(Boolean);
        for (let i = 1; i < tiers.length; i++) {
            const gap = tiers[i].y - (tiers[i - 1].y + tiers[i - 1].h);
            check(gap >= K.GAP, `${tag}: tier gap ${i} is ${gap}`);
        }
    }
    check(JSON.stringify(plan(w, h, hud, c)) === JSON.stringify(p), `${tag}: plan is pure`);
    return p;
}

// The drawing at the main sizes for the ideal and the fullest state: every rect and sprite is
// inside the canvas and on the grid, and no two glyph cells overlap (the narrow Day line's
// cells overlap only in their shared outline column, so its advance is the cell here).
function checkDrawing(w, h, name, state) {
    for (const page of ['items', 'found']) {
        const r = inspect(state, w, h, page), p = r.plan, o = r.static;
        for (const it of [...o.base, ...o.art, ...o.text]) {
            check(inside(it, p.W, p.H) && whole(it), `${w}x${h} ${name}: drawn item outside or off grid ${JSON.stringify(it).slice(0, 90)}`);
        }
        const cells = o.text.map(g => ({ x: g.x, y: g.y, w: g.sw === 7 ? 6 : 8, h: 8 }));
        let bad = 0;
        for (let i = 0; i < cells.length; i++) for (let j = i + 1; j < cells.length; j++) if (overlap(cells[i], cells[j])) bad++;
        check(bad === 0, `${w}x${h} ${name}: ${bad} glyph cells overlap`);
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
// The 8 px face's glyph extents and the clock's lead columns match the font script.
const font = JSON.parse(fs.readFileSync(path.join(__dirname, '../view/art/font.json'), 'utf8'));
for (const [ch, r] of Object.entries(font.caps_right)) check(RIGHT(ch) === r, `font: ${ch} ends at ${r}, logic says ${RIGHT(ch)}`);
check(RIGHT('a') === 6 && RIGHT('9') === 6, 'font: lower case and digits end at column 6');
for (const [ch, l] of Object.entries(font.clock_lead)) if (ch !== ':') check((CLOCK_LEAD[ch] ?? 0) === l, `clock: ${ch} lead ${l}`);
// The targets of the round-2 review (UI-CRITIQUE.md): the Thor at 6x, the ideal tiers in place.
const thor = plan(1240, 1080, true, content(model(states.ideal)));
check(thor.m === 6 && thor.day.clock.y === 75 && thor.day.ruler.y === 117 && thor.window.y === 168 && thor.window.h === 91
      && thor.quiet.x === 161 && thor.day.clock.x === 11 && thor.day.ruler.x + thor.day.ruler.w === 299,
      `Thor ideal: m ${thor.m}, clock y ${thor.day.clock.y}, ruler y ${thor.day.ruler.y}, window ${JSON.stringify(thor.window)}`);
console.log(`${sizes.size} sizes (${switches} switches, each at -1/0/+1 px; ${floor} plans below the floor), drawings of ${Object.keys(states).length} states`);
console.log(fail ? `${fail} failure(s)` : 'all sizes pass');
process.exit(fail ? 1 : 0);
