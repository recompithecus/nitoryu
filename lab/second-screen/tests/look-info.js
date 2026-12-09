// What tests/check-look.py needs from view/logic.js, as JSON on stdout.
// Input on stdin: {"sizes": [[w, h], ...], "states": {name: state}}.
// Output: {"plans": {"WxH": plan}, "palette": [...], "views": {"name@WxH": {strings, counts, cuts}},
//          "hud": {"WxH": glyph runs of the HUD band (x positions per string)}}.
const { plan, inspect, palette } = require('../view/logic.js');

const input = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const out = { plans: {}, palette: palette(), views: {} };
for (const [w, h] of input.sizes) out.plans[`${w}x${h}`] = plan(w, h);
for (const [w, h] of input.sizes) {
    for (const [name, st] of Object.entries(input.states)) {
        const pages = plan(w, h).form === 'pages' ? ['items', 'found'] : ['items'];
        const strings = [], sprites = [];
        let glyphs = [];
        for (const page of pages) {
            const r = inspect(st, w, h, page);
            const fresh = page === 'items' ? r.strings : r.strings.filter(s => !strings.includes(s));
            strings.push(...fresh);
            sprites.push(...r.static.art.map(a => a.src));
            glyphs = glyphs.concat(r.static.text);
            out.views[`${name}@${w}x${h}`] = {
                strings: [...strings], model: r.model,
                items: sprites.filter(s => s.includes('art/item-')).length,
                scrolls: sprites.filter(s => s.includes('art/scroll-')).length,
                finds: sprites.filter(s => s.includes('art/find-')).length,
                glyphs,
            };
        }
    }
}
process.stdout.write(JSON.stringify(out));
