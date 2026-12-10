# Open scope questions (scoping.md), asked one at a time

Each question has the default from the Dread scope (2026-12-07) or the mock-up's current
choice. Answers go into `SCOPE-<date>.md` as they come. The order puts first the questions
that would make later work wasted.

| # | Question | Options | Mock-up today |
|---|---|---|---|
| 1 | Where do you play Musashi, and so where does the companion run? | Thor bottom panel 1240×1080 / a phone over Wi-Fi / a strip or second monitor beside the PC window | Thor bottom panel (assumed) |
| 2 | While the companion is connected, does the game's own HUD hide and move down? | yes, all of it (Dread default; hooks into the Hor+ HUD move, 7faef11) / no, the companion only adds | both HUD clusters are drawn; `plan(w, h, hud)` takes the answer (`hud = false` drops the band) |
| 3 | Show the exact time of day (hh:mm) and the night span, which the field HUD does not show? | yes / day only, as the HUD / only if the game shows it in a menu | hh:mm as the hero, on a 24 h ruler with a now marker; no night shading (rebuild, 2026-12-09) |
| 4 | Show tiredness as a bar? | a bar / the portrait only, as the game / leave it out | one `Tired` gauge with a 70 % notch; the portrait has one state (rebuild) |
| 5 | Food spoil timers: time to the next stage? (derived from state; it can feel like a helper) | yes / stage only / leave it out | a spoil bar under each food's well; the caption names the soonest rename and its time (`Ol' Bread  4h00`) |
| 6 | Keep the game's saturated menu blue for the panel boxes? | the game's blue, as the CONFIG box / a darker box with the blue only in title bars | the game's blue, on one content-sized ITEMS window only (11 % of the Thor panel) |
| 7 | ~~Area map~~: settled, the game has no map screen (docs/research.md, claim 6) | | none |
| 10 | List the Fusion skills learned so far? The HUD shows only the active one, and the game probably has no list (unconfirmed) | a quiet list / active only, as the HUD | **answered: names** (Simon, 2026-12-09): a quiet list of the learned names; on the Thor always visible, on the 480 column and the strip one tap away (UI-CRITIQUE.md "Round 5 (spec)", item 3) |
| 8 | Touch: only switch panels (informs only), as Dread? | informs only / also the game's own menu actions later through the hook | informs only; tabs (ITEMS, FOUND) only at the last rung, below every target size |
| 9 | Found counts without totals ("Bincho ×2", no "/37")? | as drawn / with totals once that area is done / none | counts only |
