// Layout invariants of plan(w, h) at the size ladder (intrinsic-design; view.md).
// Run: node tests/test-plan.js   (on aka). Prints one line per size; exits 1 on a failure.
const { plan, ORDER } = require('../view/logic.js');

const SIZES = [[1240, 1080], [1080, 1240], [620, 540], [480, 1080], [412, 915], [400, 300],
    [180, 320], [1320, 260], [1320, 140], [1920, 1080], [360, 640]];
let fail = 0;
const inside = (b, w, h) => b.x >= 0 && b.y >= 0 && b.x + b.w <= w && b.y + b.h <= h && b.w > 0 && b.h > 0;
const overlap = (a, b) => a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h;
const check = (ok, msg) => { if (!ok) { fail++; console.log('  FAIL ' + msg); } };

for (const [w, h] of SIZES) {
    const p = plan(w, h);
    console.log(`${w}x${h}: F ${p.F} P ${p.P} G ${p.G} hud ${p.form} cols ${p.cols} ${p.tabbed ? 'tabs' : 'inline'}`);
    check(inside(p.left, w, h) && inside(p.right, w, h), 'HUD inside the window');
    check(!overlap(p.left, p.right), 'HUD clusters overlap');
    // Every panel is reachable: inline, or one tap away through a tab.
    for (const k of ORDER) {
        const b = p.panels[k];
        check(b && inside(b, w, h), `${k} inside the window`);
        check(!overlap(b, p.left) && !overlap(b, p.right), `${k} clear of the HUD`);
    }
    if (p.tabbed) {
        check(p.tabs.length === ORDER.length, 'a tab per panel');
        for (const t of p.tabs) check(t.h >= 48 && inside(t, w, h), `tab ${t.kind} hit height / inside`);
    } else {
        const bs = ORDER.map(k => p.panels[k]);
        for (let i = 0; i < bs.length; i++) for (let j = i + 1; j < bs.length; j++) check(!overlap(bs[i], bs[j]), `${ORDER[i]} overlaps ${ORDER[j]}`);
    }
    // Pure: the same size gives the same plan.
    check(JSON.stringify(plan(w, h)) === JSON.stringify(p), 'plan is pure');
}
console.log(fail ? `${fail} failure(s)` : 'all sizes pass');
process.exit(fail ? 1 : 0);
