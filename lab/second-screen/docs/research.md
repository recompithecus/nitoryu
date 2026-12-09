# Research: Brave Fencer Musashi — Second-Screen Companion Prior Art & HUD Facts

## Summary
Serials confirmed: **NTSC-U `SLUS-00726`** and **NTSC-J `SLPS-01490`** (*Brave Fencer Musashiden*, Disc 1; `SLPS-01491` is Disc 2). Two active open-source projects already provide a near-complete RAM map for `SLUS-00726` (and JP `-0xEA0` offsets): **`Druthulu/BFM-decomp`** (100% matching decomp, `docs/memory-map.md`, AGPL-3.0) and **`AegeusEvander/Brave-Fencer-Musashi-AP-World`** (MIT). Game facts confirm a 24h clock with 7-day weeks including **Skyday** (~30s/game-hour), HP/BP/tiredness (≥70% penalty), 27 Assimilation skills, 35 Bincho Fields (+5 max BP each), 5 Scrolls, 13 Minkus (creatures for +25 max HP, *not* figures), 43 Action Figures, food spoilage via item-name changes, and no general in-game map screen.

---

## (A) Memory Layout Prior Art

### Sources & Licences

| Source | URL | What it gives (addresses, formats, rules) | Version | Licence |
|---|---|---|---|---|
| **Druthulu/BFM-decomp** (`docs/memory-map.md` + C src) | [BFM-decomp README](https://github.com/Druthulu/BFM-decomp/blob/main/README.md), [memory-map.md](https://raw.githubusercontent.com/Druthulu/BFM-decomp/main/docs/memory-map.md) | 100% byte-matching decomp of all 218 binaries. Live-verified RAM ledger: player block (`0x80078E7C–F08`), flags (`0x800AE640–679`), world/inventory (`0x800B99DE–BA286`), resident base (`0x800CEDF8`), overlay slot (`0x80128158`), save-header template (`0x80072DF0`). Corrects swapped HP/BP, gold÷10, tiredness, day/dow. | NTSC-U `SLUS-00726` (notes JP `-0xEA0` deltas) | **AGPL-3.0** (`tools/`, `docs/`); **no licence asserted** (`src/`) |
| **Brave-Fencer-Musashi-AP-World** (Archipelago) | [GitHub repo](https://github.com/AegeusEvander/Brave-Fencer-Musashi-AP-World) | `client.py`, `fusion.py`, `items.py`, `locations.py`, `quest_items.py`, `stats.py`: live BizHawk RAM reads for HP, hour, day-of-week, location ID, 12-byte inventory, 35 Bincho bits, 13 Minku bits, 33 chest bits, 43 toy bytes, 5 scrolls, L-Armor, levels, 27 Assimilation IDs, plus map images under `tracker/images/maps/`. | `SLUS-00726` & `SLPS-01490` (`-0xEA0` main, `-0xE70` zone) | **MIT** |
| **brave-fencer-musashi-recomp** (`psxrecomp`) | [GitHub repo](https://github.com/alexbeavs-ps1-ports/brave-fencer-musashi-recomp) | Static recompilation setup (`psxrecomp` + `recomp-ui`), progressive `symbols.toml` map; requires `SCPH-1001` BIOS. | NTSC-U `SLUS-00726` | **PolyForm Noncommercial 1.0.0** (project files) |
| **brave-fencer-musashi-decomp-port** | [GitHub repo](https://github.com/Blizz127/brave-fencer-musashi-decomp-port) | Experimental Linux x86-64 native port built on `BFM-decomp`. | NTSC-U `SLUS-00726` | Unchecked (search only) |
| **Almar's Guides / GameHacking.org #88529 / libretro `.cht`** | [Almar's CodeBreaker](https://almarsguides.com/retro/walkthroughs/PS1/Games/BraveFencerMusashi/CodeBreaker/), [GameHacking #88529](https://gamehacking.org/game/88529), [PSX DataCenter US](https://psxdatacenter.com/games/SLUS-00726.html) | GameShark/CodeBreaker codes for HP/BP, cash, tiredness, clock, village timer, Body/Mind/FUS/LUM levels & EXP, all techs (`0x800AE658`), L-Armor (`0x800AE64B–4C`), rescues (`0x800BA1F8–21A`), raft logs (`0x800BA286`), joker pad (`0x80078DCA`). | NTSC-U `SLUS-00726` | Unlicensed / site ToS (facts/addresses only) |
| **PS 改造コード集 @ atwiki / PSX DataCenter JP** | [atwiki JP PAR](https://w.atwiki.jp/ps_par/pages/128.html), [PSX DataCenter JP](https://psxdatacenter.com/games/SLPS-01490.html) | JP PAR codes: HP (`0x80078012/14`), BP (`0x80078016/18`), money (`0x80077FEC/EE`), no-sleep (`0x80078004/06`), stats (`0x80078044–5C`), Assimilation duration (`0x80078028 0384`). | NTSC-J `SLPS-01490` (`SCPS-45291`) | Unlicensed / wiki |
| **RetroAchievements (#11290)** | [RA Game 11290](https://retroachievements.org/game/11290), [Code Notes](https://retroachievements.org/game/11290/notes) | 146 achievements (1,175 pts) covering bosses, Binchos, Minkus, techs, figures, endings. Code notes hold RAM specs, but `/notes` returned HTTP 403. | NTSC-U `SLUS-00726` | Proprietary site / RA ToS |
| **LiveSplit Autosplitter (Aalaizah)** | Cited in [BFM-decomp memory-map.md](https://raw.githubusercontent.com/Druthulu/BFM-decomp/main/docs/memory-map.md) | `octoshock.dll` offsets (`addr - 0x30DF90 + 0x80000000`): `storyProgress` (`0x80078E80`), `currentLocationId` (`0x800B9A08`, ~25 room IDs), boss HP slots (`0x80120316–0x801F8714`). Standalone gist URL not indexed. | NTSC-U `SLUS-00726` | Unknown (facts cited in BFM-decomp) |
| **TASVideos Topic #10034** (ALAKTORN, 2015) | [TASVideos #10034](https://tasvideos.org/Forum/Topics/10034?CurrentPage=1&Highlight=411507) | Lua tool & RAM addresses: 4-byte RNG (`0x80078980`), player X/Y/Z (`0x80126BF0/BF2/BF4`), spawn X/Y/Z (`0x80126BF8/BFA/BFC`). | NTSC-U `SLUS-00726` | Forum post (no explicit licence) |
| **Trackers & Save Editors** | [Archipelago Sphere Tracker](https://archipelago.gg/sphere_tracker/9fD4d-ccR4-KVjy1ETblEA) | Archipelago web/sphere tracker tracks 81+ checks (Binchos, Minkus, chests, toys, scrolls). **No** standalone PopTracker/EmoTracker pack or public save editor found. | NTSC-U / JP (via AP) | Archipelago: MIT |

### Consolidated RAM Address Leads (`SLUS-00726`, KSEG0)
*Main-block JP (`SLPS-01490`) delta is `-0xEA0` unless noted. Confidence follows `BFM-decomp` live verification.*

| US Address | Size | Field / Meaning | Status & Notes |
|---|---|---|---|
| `0x80078E7C` | 4 B | `gameClock` (play time / clock) | Reported (Almar's/cht: `80078E7C/7E 0000`). |
| `0x80078E80` | u16/u32 | `storyProgress` / progression state | Reported (AP-world `quest_items.py` u16; autosplitter u32). |
| `0x80078E8C` | u16 (u32) | **Drans (gold) ÷ 10** | **Live-verified** (`BFM-decomp`): stores 145 for 1450 Drans; mirror at `0x8011F804`. Cheat `80078E8E 0001` writes high halfword. |
| `0x80078EA4` | u16 | **Tiredness (raw)** | **Live-verified** (`BFM-decomp`): accumulates, resets to 0 on sleep. Supersedes cheat `80078EA6 00A0` (moved 119→160 on sleep). |
| `0x80078EAC` | u16 | **Day counter** | **Live-verified** (`BFM-decomp`): increments on sleep rollover; wraps to 1 at 366 (`0x16E`). |
| `0x80078EB1` | u8 | **In-game hour** (0–23) | **Live-verified** (`BFM-decomp` & AP-world): 15-min jumps (~7.5 real s each). |
| `0x80078EBA` | u8 | **Day of week** (0–6) | **Code-verified** (`BFM-decomp` & AP-world): `(dow + 1) % 7` on rollover. |
| `0x80078EB2` / `0x80078EB4` | u16 / u16 | **HP max / HP current** | **Live-verified** (`BFM-decomp`). Some cheat sites swap max/cur labels. |
| `0x80078EB6` / `0x80078EB8` | u16 / u16 | **BP max / BP current** | **Live-verified** (`BFM-decomp`). |
| `0x80078EE4–0x80078F00` | u16 pairs | **Body / Mind / Fusion / Lumina** level & EXP | Reported (Almar's/AP-world `stats.py`): levels at `EE4/EEC/EF4/EFC`, EXP at `+4`. |
| `0x800AE64A–0x800AE64C` | 3 B | **Five Scrolls & Legendary Armor** flags | Reported (AP-world `client.py`, Almar's `300AE64B/4C 00FF`). |
| `0x800AE650` | 2 B | **Minku** rescue flags (13 bits) | Reported (AP-world `client.py`). |
| `0x800AE651` | 5 B | **Chest** flags (33 checks) | Reported (AP-world `client.py`). |
| `0x800AE658` | u16 | **Learnable sword techniques** bitfield | Reported (Almar's `800AE658 FFFF`). |
| `0x800AE671` | 9 B | **Bincho Fields** (35 bits) + shop/scroll bits | Reported (AP-world `client.py`: first 35 bits = 35 Binchos). |
| `0x800B99DE` | u8/u16 | `gameMode` (`0x0B` in-game, `0x07` debug) | Reported (TCRF, AP-world, `BFM-decomp`). |
| `0x800B9A08` | u16 | `currentLocationId` | Reported (AP-world, autosplitter, gamehacking). |
| `0x800BA1E7` | 12 B | **Inventory** (12 item-ID slots) | Reported (AP-world `quest_items.py`). |
| `0x800BA21B` | 43 B | **Action Figures (Toys)** collection (1 B/toy) | Reported (AP-world `client.py`: bitmasks for owned/storage/boss cores). |
| *Active Assimilation ID* | — | **Not located in US RAM** | JP PAR lists duration at `0x80078028` (`+0xEA0` → heuristic `0x80078EC8`), unverified in US. AP-world `fusion.py` gives the 27 skill IDs (`0x01–0x1E`). |

---

## (B) Game Mechanics & HUD Claims

| # | Claim | Verdict | Quote / Evidence | Source | Read | Label | Confidence |
|---|---|---|---|---|---|---|---|
| 1a | Real-time 24h clock, 7-day week, day/night; lower-right HUD shows Date & Time. | **Verified** | Manual p.12/22: lower-right HUD shows days since summoning, weekday, and 24-hour clock; week is Mon, Tue, Wed, Thu, **Skyday**, Sat, Sun. | [USA Manual PDF](https://db.hfsplay.fr/files/2020/03/27/Brave_Fencer_Musashi_USA_X7SbnlS.pdf#page=13) | search only | evidence | high |
| 1b | Game hour/day real-time duration. | **Verified** | "time advances in 15-min jumps (~7.5 IRL s each)" ⇒ **~30 real s / game hour**, **~12 real min / 24h day**; sleeping runs time at **~8× speed**. | [BFM-decomp memory-map.md](https://raw.githubusercontent.com/Druthulu/BFM-decomp/main/docs/memory-map.md); [Sky_Render FAQ](https://gamefaqs.gamespot.com/ps/196813-brave-fencer-musashi/faqs/19352); [Manual](https://db.hfsplay.fr/files/2020/03/27/Brave_Fencer_Musashi_USA_X7SbnlS.pdf#page=13) | fetched + search | evidence | high |
| 2 | HP, BP (Bincho Power), and tiredness/sleep meter; consequences of not sleeping. | **Verified** | BP = Bincho Power (drains over time & on skills; at 0, movement/attack drop and Assimilation fails). Tiredness rises over time; **>70%** weakens/slows Musashi and at higher levels he falls asleep; reduced by sleeping or Mint. Manual says tiredness % shows while sleeping (and in HUD/status). | [Manual PDF](https://db.hfsplay.fr/files/2020/03/27/Brave_Fencer_Musashi_USA_X7SbnlS.pdf#page=8); [HJerng Manual Trans.](https://gamefaqs.gamespot.com/ps/196813-brave-fencer-musashi/faqs/3719) | search only | evidence | high |
| 3 | Assimilation/Fusion skills: full list, count, and HUD display. | **Verified** | **27 skills** (exact IDs in `fusion.py`): *Depress, Mint, Satiate, Antidote, Perfume, Stun, Gunshot, D-kick, Hurl, Fence, Hop, Shrink, Bowl, Steel, Sleepy, Toxin, Rip-off, B.O., Firefly, Clone, Sublime, Acid, Map, 3-Way, Homing, Grenade, Javelin*. HUD shows **"Fusion"** when none equipped, or the active assimilated skill name in the lower-right. | [AP-World fusion.py](https://github.com/AegeusEvander/Brave-Fencer-Musashi-AP-World/blob/main/fusion.py); [Fandom Wiki](https://bravefencermusashi.fandom.com/wiki/List_of_Abilities); [Manual](https://db.hfsplay.fr/files/2020/03/27/Brave_Fencer_Musashi_USA_X7SbnlS.pdf#page=13) | fetched (repo) + search | evidence | high |
| 4a | Collectibles: Bincho Fields & Five Scrolls. | **Verified** | **35 Bincho Fields** (palace staff; each gives **+5 max BP**, +175 total, plus castle services/hints/techs/crafting). **5 Scrolls**: **Earth, Water, Fire, Wind, Sky**. | [AP-World locations.py](https://github.com/AegeusEvander/Brave-Fencer-Musashi-AP-World/blob/main/locations.py); [WallsOfEryx FAQ](https://gamefaqs.gamespot.com/ps/196813-brave-fencer-musashi/faqs/61123) | fetched (repo) + search | evidence | high |
| 4b | Collectibles: "Minku figures" vs Action Figures & other tracked sets. | **Contradicted** (Minku ≠ figures) | **13 Minkus** are creatures (not figures), each giving a Longevity Berry (**+25 max HP**, +325 total; 14th berry from Mayor; all 13 unlock Mother Minku). **Action Figures** are separate: **43 total** (36 regular in Series 1–6 + 7 Special, incl. Musashi). Other tracked sets: **Legendary Armor** (8 named, 7 obtainable/run — L-Quilt vs L-Gloves mutually exclusive), **6 sword techniques**, **33 chests**. | [AP-World locations.py](https://github.com/AegeusEvander/Brave-Fencer-Musashi-AP-World/blob/main/locations.py); [WallsOfEryx FAQ](https://gamefaqs.gamespot.com/ps/196813-brave-fencer-musashi/faqs/61123); [YSF Secrets](https://gamefaqs.gamespot.com/ps/196813-brave-fencer-musashi/faqs/3730) | fetched (repo) + search | evidence | high |
| 5 | Food items spoil over time & how spoilage is shown. | **Verified** (partial on UI) | Inventory names change: **Milk → Sour Milk** (~5 days) **→ Yogurt**; **Bread → Ol' Bread → Rot Bread**; **Cheese** does **not** spoil (improves with age); oranges/riceballs also spoil. Spoilage is shown by the item's name changing in inventory; whether an icon/color also changes is unverified. | [Nemesis FAQ](https://gamefaqs.gamespot.com/ps/196813-brave-fencer-musashi/faqs/6392); [YSF Village Guide](https://gamefaqs.gamespot.com/ps/196813-brave-fencer-musashi/faqs/3729); [WallsOfEryx FAQ](https://gamefaqs.gamespot.com/ps/196813-brave-fencer-musashi/faqs/61123) | search only | evidence | medium |
| 6 | In-game map screen & Pause/Sub-Menu pages. | **Verified** | **No conventional area map or minimap** in the pause menu. **Map** is an Assimilation skill (from Mapper, 8 BP) showing the Frozen Palace map; world signs are text signposts (not graphical maps). **Sub-Menu (`Start`)** sections: **Sword** (scrolls), **Command**, **Items** (12-slot cap), **Musashi's Level** (Body/Mind/Fusion/Lumina), **Rescue List**, **Play Time**, **Config**, **Dialogue Box**. | [Manual PDF p.14](https://db.hfsplay.fr/files/2020/03/27/Brave_Fencer_Musashi_USA_X7SbnlS.pdf#page=9); [kidalpha FAQ](https://gamefaqs.gamespot.com/ps/196813-brave-fencer-musashi/faqs/47394) | search only | evidence | high |
| 7 | Other HUD elements (Drans, Lumina, Fusion label, gold dial gauges). | **Verified** (except "gold dial gauges": **Unknown**) | Manual Screen Display lists: Boss gauge, shared R1 Charge gauge, **Lumina Status** (equipped scroll icon), **HP**, **BP**, **Drans**, **Assimilation / "Fusion"** label, **Date and Time**, **Tiredness**, Musashi's status. Clock is digital/text, not an analog dial; "gold dial gauges" styling is **unverified** (manual PDF is grayscale). | [Manual PDF p.12](https://db.hfsplay.fr/files/2020/03/27/Brave_Fencer_Musashi_USA_X7SbnlS.pdf#page=8); [manuals.plus](https://manuals.plus/m/2843284e0dc63d5653a99ae364033956318a33783e4888191816c2293b983228) | search only | evidence | medium |

---

## Contradictions
- **Money address:** Almar's Guides / GameShark lists give `80078E8E 0001` ("Infinite Cash"), whereas `BFM-decomp` live-verified `0x80078E8C` (u16) holds `gold ÷ 10` (and `0x80078E8E` reads `0` under 655,360 Drans — it is the upper halfword).
- **HP/BP & Tiredness addresses:** Several cheat sites swap current/max labels for `0x80078EB2/EB4` and `0x80078EB6/EB8`, and cite `0x80078EA6` for tiredness. `BFM-decomp` live-verified `EB2=hp_max`, `EB4=hp_cur`, `EB6=bp_max`, `EB8=bp_cur`, and `0x80078EA4=tiredness_raw`.
- **Bundled US demo disc (`SLUS-90029`):** PSX DataCenter's manufacturer blurb says *Final Fantasy VII* demo; `BFM-decomp` corrects this to *Final Fantasy VIII* demo.

## Missing Evidence
- **Active Assimilation skill RAM address (US)** and **food spoilage timer RAM addresses**: not confirmed in public docs; locate via RAM watchpoints or `BFM-decomp` C source.
- **Exact HUD visual styling** ("Day: 1 Mon" exact string format, gold dial gauges, inventory spoilage icons): manual PDF (`Brave_Fencer_Musashi_USA_X7SbnlS.pdf`) is a scanned grayscale PDF (direct fetch returned 108 chars of non-OCR text).
- **Blocked fetches (HTTP 403):** `retroachievements.org/game/11290/notes`, `gamehacking.org/game/88529`, `w.atwiki.jp/ps_par/pages/128.html`, `bravefencermusashi.fandom.com/wiki/List_of_Abilities`, `manuals.plus`. `libretro-database` `.cht` raw URL returned HTTP 404.

## Sources
- [BFM-decomp README](https://github.com/Druthulu/BFM-decomp/blob/main/README.md) — 100% matching decomp status, SLUS-00726, AGPL-3.0 / `src/` licence — fetched
- [BFM-decomp THIRD_PARTY.md](https://raw.githubusercontent.com/Druthulu/BFM-decomp/main/THIRD_PARTY.md) — upstream sources & licences — fetched
- [BFM-decomp Memory Map (SLUS-00726)](https://raw.githubusercontent.com/Druthulu/BFM-decomp/main/docs/memory-map.md) — live-verified RAM addresses, JP deltas, autosplitter & TAS citations — fetched
- [AegeusEvander/Brave-Fencer-Musashi-AP-World](https://github.com/AegeusEvander/Brave-Fencer-Musashi-AP-World) — MIT licence, `client.py`, `fusion.py`, `items.py`, `locations.py`, `quest_items.py`, `stats.py` — fetched (cloned)
- [alexbeavs-ps1-ports/brave-fencer-musashi-recomp](https://github.com/alexbeavs-ps1-ports/brave-fencer-musashi-recomp) — `psxrecomp` static recomp, PolyForm Noncommercial 1.0.0 — fetched
- [Almar's Guides — Brave Fencer Musashi CodeBreaker (NTSC-U)](https://almarsguides.com/retro/walkthroughs/PS1/Games/BraveFencerMusashi/CodeBreaker/) — NTSC-U CodeBreaker addresses — fetched
- [PSX DataCenter — SLUS-00726 (NTSC-U)](https://psxdatacenter.com/games/SLUS-00726.html) — US serial & game overview — fetched
- [PSX DataCenter — SLPS-01490 (NTSC-J)](https://psxdatacenter.com/games/SLPS-01490.html) — JP serials `SLPS-01490`/`01491` — fetched
- [Brave Fencer Musashi (USA) Official Manual PDF](https://db.hfsplay.fr/files/2020/03/27/Brave_Fencer_Musashi_USA_X7SbnlS.pdf) — Screen Display, Sub-Menu, Skyday, Tiredness, 8× sleep speed — search only (PDF scan)
- [RetroAchievements — Brave Fencer Musashi (#11290)](https://retroachievements.org/game/11290) — 146 achievements, 1,175 pts (`/notes` 403) — failed/search only
- [GameHacking.org #88529](https://gamehacking.org/game/88529) — NTSC-U GameShark database — failed (403)
- [PS 改造コード集 @ atwiki (JP PAR)](https://w.atwiki.jp/ps_par/pages/128.html) — JP `SLPS-01490` PAR codes — failed (403) / search only
- [GameFAQs — WallsOfEryx Walkthrough](https://gamefaqs.gamespot.com/ps/196813-brave-fencer-musashi/faqs/61123) — 35 Binchos, 13 Minkus, 5 Scrolls, figures, cheese aging — search only
- [GameFAQs — kidalpha Walkthrough](https://gamefaqs.gamespot.com/ps/196813-brave-fencer-musashi/faqs/47394) — Pause/Sub-Menu, 12-item cap, no map screen — search only
- [GameFAQs — Nemesis Walkthrough](https://gamefaqs.gamespot.com/ps/196813-brave-fencer-musashi/faqs/6392) — Milk → Sour Milk → Yogurt; Ol' Bread → Rot Bread — search only
- [GameFAQs — Sky_Render Walkthrough](https://gamefaqs.gamespot.com/ps/196813-brave-fencer-musashi/faqs/19352) — ~30s per game hour — search only
- [TASVideos Forum Topic #10034](https://tasvideos.org/Forum/Topics/10034?CurrentPage=1&Highlight=411507) — RNG & player/spawn XYZ addresses — search only
