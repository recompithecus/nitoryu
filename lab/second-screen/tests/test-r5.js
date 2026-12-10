// Round 5 of UI-CRITIQUE.md ("Round 5 (spec)"): the A10 extensions that are not plain layout
// invariants. Run by tests/run-plan.sh after test-plan.js (on aka). Exits 1 on a failure.
//  - the frame keeps the rows of all 27 names (Thor tier, the page off the row form), and no
//    subset of the names needs more rows (greedy wrapping is monotone; checked on every single
//    name, every prefix and suffix, and 3000 seeded random subsets);
//  - the stacked tiredness unit's rule (clockW + 11 + 49 <= the ruler), `Standby`'s slot;
//  - the night word ends on the ruler's end; an hour label gives way only under 6 empty columns,
//    and at the target sizes only on the 480 column;
//  - the `Fusion >` tap target is >= 48 screen px tall and inside the canvas; the page's rows fit;
//  - tick: standby under 1 s changes nothing, after 1 s the clock is quiet and `Standby` shows;
//    the change ring rings only the arrival (a count, a middle skill, the equipped scroll, the
//    `Fusion >` row), never a moved row, the held skill or the first line; the page opens on a
//    tap and closes on a tap, after 10 s, and at once when a well changes (the well rings then).
const { plan, inspect, model, content, tick, on, reset, K, runW, SKILLS, paragraph } = require('../view/logic.js');
const fs = require('fs');

let fail = 0;
const check = (ok, msg) => { if (!ok) { fail++; console.log('  FAIL ' + msg); } };
const states = JSON.parse(fs.readFileSync(process.env.STATES, 'utf8'));
const ALL = SKILLS.map(([id]) => id);
const SIZES = [[1240, 1080], [480, 1080], [1320, 260], [620, 540], [1080, 1240], [412, 915], [400, 300], [180, 320], [1320, 140], [1920, 1080], [360, 640]];
const TARGET = { '1240x1080': 'thor', '480x1080': 'beside', '1320x260': 'strip' };

let seed = 12345;
const rnd = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;
const subsets = [...ALL.map(id => [id]), ...ALL.map((_, i) => ALL.slice(0, i + 1)), ...ALL.map((_, i) => ALL.slice(i))];
for (let i = 0; i < 3000; i++) subsets.push(ALL.filter(() => rnd() < 0.5));

const giveWay = [];
for (const [w, h] of SIZES) {
    const p = plan(w, h), tag = `${w}x${h}`, d = p.day, r = d.ruler;
    if (p.cut) continue;
    // The names' room: the Thor tier (row form) or the page (the other forms).
    const tier = p.names === 'tier', room = tier ? p.fusion : p.page;
    check(room && room.w > 0, `${tag}: no room for the names`);
    const full = paragraph(ALL, room.x, room.x + room.w);
    check(full.h <= room.h, `${tag}: 27 names need ${full.h} rows, the ${tier ? 'tier' : 'page'} keeps ${room.h}`);
    let worst = 0;
    for (const sub of subsets) worst = Math.max(worst, paragraph(sub, room.x, room.x + room.w).rows);
    check(worst <= full.rows, `${tag}: a subset needs ${worst} rows, all 27 need ${full.rows}`);
    // The stacked unit (r5, item 1) and the Standby slot (item 4).
    const fits = d.clock.w + K.TIRED_GAP + K.GAUGE <= r.w;
    check(p.inline === fits, `${tag}: tiredness inline ${p.inline}, the rule says ${fits}`);
    if (p.inline) check(d.tired.x === d.clock.x + d.clock.w + K.TIRED_GAP && d.gauge.y + 4 === d.clock.y + d.clock.h
        && d.tired.y + 9 === d.gauge.y, `${tag}: stacked unit ${JSON.stringify([d.tired, d.gauge])}`);
    if (d.standby) check(d.standby.x + d.standby.w <= r.x + r.w && d.standby.y + 8 === d.clock.y + d.clock.h, `${tag}: Standby slot`);
    // The night word and the hour labels (item 2).
    const o = inspect(states.ideal, w, h, p.form === 'pages' ? 'found' : 'items').static;
    const night = o.runs.find(x => x.s === 'Night?');
    check(night && night.x + night.w === r.x + r.w && night.y === d.labels.y, `${tag}: Night? at ${JSON.stringify(night)}`);
    for (const lb of o.runs.filter(x => x.block === 'day' && /^\d+$/.test(x.s))) check(night.x - (lb.x + lb.w) >= K.DAY_GAP, `${tag}: ${lb.s} too near Night?`);
    const shown = o.runs.filter(x => x.block === 'day' && /^\d+$/.test(x.s)).map(x => x.s);
    if (shown.length < 3) giveWay.push(`${tag} (${['6', '12', '18'].filter(s => !shown.includes(s)).join(' ')})`);
    if (TARGET[tag]) check((TARGET[tag] === 'beside') === !shown.includes('18'), `${tag}: the 18 label ${shown.includes('18') ? 'drawn' : 'gives way'}`);
    // The Fusion > row and its tap target (item 3).
    const hit = o.hits.find(x => x.id === 'fusion');
    if (tier) check(!hit, `${tag}: a Fusion > target beside the names' tier`);
    else check(hit && hit.h * p.S >= K.HIT && hit.y >= 0 && hit.y + hit.h <= p.H, `${tag}: Fusion > target ${JSON.stringify(hit)} at S ${p.S}`);
    if (!tier) {
        const pg = inspect(states.full, w, h, 'items', true).static;
        const rows = new Set(pg.runs.filter(x => x.block === 'fusion').map(x => x.y));
        check(rows.size === full.rows && Math.min(...rows) === p.page.y, `${tag}: page rows ${rows.size}, first at ${Math.min(...rows)}`);
        check(pg.hits.some(x => x.id === 'close') && !pg.runs.some(x => x.block === 'quiet' || x.block === 'fusionrow'), `${tag}: page open shows the quiet tier or has no close target`);
    }
    if (TARGET[tag]) console.log(`${tag}: names ${full.rows} rows in ${room.h} (${tier ? 'tier' : 'page'}), subsets <= ${worst}; inline ${p.inline}; Standby ${d.standby ? d.standby.x : '-'}`);
}
console.log(`hour labels that give way to Night?: ${giveWay.join(', ') || 'none'}`);

// ---- Tick: standby, the ring, the page ----------------------------------------------------
const env = (t, w = 1240, h = 1080) => ({ w, h, t, present_t: t, connected: true });
const lit = (out, c = '#f8f8f8') => out.live.filter(x => x.c === `color:${c}`);
const clockInk = out => out.clock[0].src.includes('quiet') ? 'quiet' : 'pale';
const words = out => out.text.length;
function run(seq, w = 1240, h = 1080) {   // [[t, state, action?]] -> outputs
    reset();
    return seq.map(([t, st, act]) => { if (act) on('page', [act]); return tick(st, env(t, w, h)); });
}
const field = states.ideal, standby = { ...field, scene: 'standby' };
let o = run([[0, field], [0.3, field], [1, standby], [1.5, standby], [1.9, standby], [2.2, standby], [2.5, field]]);
check(clockInk(o[3]) === 'pale' && clockInk(o[4]) === 'pale' && words(o[3]) === words(o[1]), 'standby under 1 s changed the panel');
check(clockInk(o[5]) === 'quiet' && words(o[5]) === words(o[1]) + 7, `standby after 1 s: clock ${clockInk(o[5])}, ${words(o[5]) - words(o[1])} glyphs more (Standby: 7)`);
check(clockInk(o[6]) === 'pale' && words(o[6]) === words(o[1]), 'standby exit');
check(JSON.stringify(o[5].live) === JSON.stringify(o[1].live) && JSON.stringify(o[5].base) === JSON.stringify(o[1].base), 'standby touched the live or base layer');

// Rings: a count on its own, a skill in the middle, the held skill, the equipped scroll.
const set = (st, more) => ({ ...st, ...more });
const ringAt = (a, b) => { const r = run([[0, a], [0.3, a], [1, b], [1.02, b], [1.2, b]]); return r; };
const fx = field.fusion;
o = ringAt(field, set(field, { bincho: field.bincho + 1 }));
const unit = (st, key) => inspect(st, 1240, 1080).static.units[key];
const ringBox = out => { const xs = lit(out).filter(x => x.w === 1 || x.h === 1); if (!xs.length) return null;
    const x0 = Math.min(...xs.map(e => e.x)), y0 = Math.min(...xs.map(e => e.y));
    return { x: x0 + 1, y: y0 + 1, w: Math.max(...xs.map(e => e.x + e.w)) - x0 - 2, h: Math.max(...xs.map(e => e.y + e.h)) - y0 - 2 }; };
check(!lit(o[1]).length, 'a ring on the first lines');
check(JSON.stringify(ringBox(o[2])) === JSON.stringify(unit(set(field, { bincho: field.bincho + 1 }), 'find:bincho')) && !lit(o[4]).length,
      `count ring ${JSON.stringify(ringBox(o[2]))} vs ${JSON.stringify(unit(field, 'find:bincho'))}`);
const mid = set(field, { fusion: { active: fx.active, learned: [...fx.learned, 'antidote'] } });
o = ringAt(field, mid);
check(JSON.stringify(ringBox(o[2])) === JSON.stringify(unit(mid, 'skill:antidote')), `middle skill ring ${JSON.stringify(ringBox(o[2]))}`);
o = ringAt(field, set(field, { fusion: { active: 'mint', learned: fx.learned } }));
check(!lit(o[2]).length, 'a ring on a held-skill change');
const eq = set(field, { scrolls: { found: field.scrolls.found, equipped: field.scrolls.found.find(k => k !== field.scrolls.equipped) } });
o = ringAt(field, eq);
check(JSON.stringify(ringBox(o[2])) === JSON.stringify(unit(eq, 'lumina')), `equipped ring ${JSON.stringify(ringBox(o[2]))}`);
o = run([[0, field], [0.3, field], [1, mid], [1.02, mid]], 480, 1080);
check(JSON.stringify(ringBox(o[2])) === JSON.stringify(inspect(mid, 480, 1080).static.units.fusionrow), `480 Fusion > ring ${JSON.stringify(ringBox(o[2]))}`);

// The page (480): opens on a tap, closes on a tap, after 10 s, and when a well changes.
const pageOpen = out => out.hits.some(x => x.id === 'close');
o = run([[0, field], [0.3, field], [0.5, field, 'fusion'], [0.6, field], [0.8, field, 'close'], [0.9, field]], 480, 1080);
check(!pageOpen(o[1]) && pageOpen(o[2]) && pageOpen(o[3]) && !pageOpen(o[5]), 'page tap open / tap close');
o = run([[0, field], [0.3, field, 'fusion'], [5, field], [10.2, field], [10.4, field]], 480, 1080);
check(pageOpen(o[2]) && pageOpen(o[3]) && !pageOpen(o[4]), 'page closes 10 s after it opened');
const bag2 = set(field, { bag: [...field.bag, { id: 'herb', name: 'Herb', stage: null, next_min: null, stage_min: null }] });
o = run([[0, field], [0.3, field, 'fusion'], [1, field], [2, bag2]], 480, 1080);
check(pageOpen(o[2]) && !pageOpen(o[3]) && lit(o[3], '#f8f8f8').length >= 4, 'page closes at once on an item event, and the well rings in the same frame');
console.log(fail ? `${fail} failure(s)` : 'round 5: all pass');
process.exit(fail ? 1 : 0);
