# Handoff: fix round 2 (the direction's round-2 review)

Agent: fix2 (child). Started 2026-12-09 from `c45fbab` on `lab/second-screen`.
Spec: `docs/UI-CRITIQUE.md`, section "Round 2 (direction review)". Where it disagrees with
`docs/UI-DIRECTION.md`, the critique wins.

## State: in progress

- [ ] 1. Font: capitals at the game's widths (8 px face); a narrow sheet (6 px advance); bold `1` centred; clock sheets m 2–6
- [ ] 2. Art: scroll glyph-icons 8×8; the 16×16 scroll art goes
- [ ] 3. Layout: hero first (m 6–2), bottom tier pinned 11 from the edge, one content column, window `63 + 14k`
- [ ] 4. Drawing: `Lumina:` row and named scrolls, no spoil bars, caption rows, BP empty in `well`, untitled window on the pages rung
- [ ] 5. Feed: game time in 15-minute steps
- [ ] 6. Capture: no pointer (Xvfb `-nocursor`)
- [ ] 7. Checks: A5, A6, A11 tightened; A16–A19 new; A15, A20 pending
- [ ] 8. Renders, take, reduced clip, filmstrips; `docs/mockup/`; `DIRECTION.md`
- [ ] 9. test-plan and check-look on the final committed tree

## Measured on the game captures (zao, `/tmp/musashi-evidence/`, native px; widths only)

Capital ink widths, 8 px advance face:

| Source | Glyph widths |
|---|---|
| `menu-config` `CONFIG` | C 5, O 6, N 6, F 6, I 5, G 6 |
| `menu-config` `VE`, `BGM`, `SE`, `Sound` | V 7, E 6, B 5, G 6, M 7, S 6, E 6, S 6 |
| `g1` `HP·`, `BP·`, `Fusion` | H 7, P 6, B 5, P 6, F 6 |
| `g1` placement | a 7-wide capital starts in the cell's first ink column; a 5- or 6-wide one starts one column later (H at 47, P at 56; B at 48) |

The other capitals are ours, drawn to the same family of widths (5 to 7).

## Departures from the review, with the reason

(filled in as the work goes)
