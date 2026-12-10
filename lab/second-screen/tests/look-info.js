// What tests/check-look.py needs from view/logic.js, as JSON on stdout.
// Input on stdin: {"sizes": [[w, h], ...], "states": {name: state}, "session": [[seconds, state], ...]}.
// Output: {"plans": {"WxH": the frame (the layout of the fullest content)}, "palette": [...],
//          "views": {"name@WxH": {strings, model, plan, items, scrolls, finds, glyphs, runs, marks, marker}},
//          "session": [[seconds, plan at 1240x1080], ...]}.
// Every position comes from the size (UI-CRITIQUE.md round 3, decision 1); a view's plan differs
// from the frame only in the window's and the quiet tier's heights. marker: the now marker's box.
const { plan, inspect, palette, model, content, markerX, reset, tick } = require(process.env.VARIANT ? require('path').resolve(process.env.VARIANT, 'view/logic.js') : '../view/logic.js');
// VARIANT: a variant's view copy (tests/capture.py variant).

const input = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const out = { plans: {}, palette: palette(), views: {}, session: [] };
for (const [w, h] of input.sizes) out.plans[`${w}x${h}`] = plan(w, h);
for (const [w, h] of input.sizes) {
    for (const [name, st] of Object.entries(input.states)) {
        const pages = plan(w, h).form === 'pages' ? ['items', 'found'] : ['items'];
        const strings = [], sprites = [], runs = [], marks = [];
        let glyphs = [];
        for (const page of pages) {
            const r = inspect(st, w, h, page);
            const fresh = page === 'items' ? r.strings : r.strings.filter(s => !strings.includes(s));
            strings.push(...fresh);
            sprites.push(...r.static.art.map(a => a.src));
            glyphs = glyphs.concat(r.static.text);
            runs.push(...r.static.runs.map(x => ({ ...x, page })));
            marks.push(...r.static.marks.map(x => ({ ...x, page })));
            out.views[`${name}@${w}x${h}`] = {
                strings: [...strings], model: r.model, plan: r.plan,
                items: sprites.filter(s => s.includes('art/item-')).length,
                scrolls: sprites.filter(s => s.includes('art/scroll-')).length,
                finds: sprites.filter(s => s.includes('art/find-')).length,
                glyphs, runs: [...runs], marks: [...marks], units: r.static.units, hits: r.static.hits,
                marker: r.model.min == null ? null : { x: r.plan.day.ruler.x + markerX(r.plan, r.model.min) - 4,
                    y: r.plan.day.ruler.y - 1, w: 9, h: 9 },
            };
        }
    }
}
for (const [at, st] of input.session ?? []) out.session.push([at, plan(1240, 1080, true, content(model(st)))]);
// Round 5 (A23): the quiet tier's and the Fusion tier's units at each step of the session (the
// ring's boxes), with the scene, at 1240x1080.
out.session_units = (input.session ?? []).map(([at, st]) => [at, st.scene, inspect(st, 1240, 1080).static.units]);
process.stdout.write(JSON.stringify(out));
