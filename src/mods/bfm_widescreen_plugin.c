/*
 * Brave Fencer Musashi widescreen (Hor+).
 *
 * psxrecomp keeps widescreen out of the generic Settings: a title opts in
 * through its own mod catalog. This plugin backs the default-off package
 * "brave-fencer-musashi.enhancement.widescreen" and selects the view before
 * the game window opens. With the package off nothing here runs and the
 * game keeps its original 4:3 picture.
 *
 * The rest of the widening is per-game config in game.toml [widescreen] and
 * three plugin pieces below: an entry hook on the object visibility test, a
 * wrap of the field overlay's terrain footprint function, and a VBlank pass
 * that docks the HUD. Each is identity while the display aspect is 4:3: the
 * live widescreen margin is then 0.
 */
#include "mod_plugins.h"
#include "cpu_state.h"
#include "func_override.h"

#include <stdio.h>
#include <string.h>

/*
 * 0x80021174: the game's screen-window visibility test for an object (map
 * blocks, props, actors). a0 packs the object's half-window, X in the low
 * halfword and Y in the high one (0x7FFF7FFF = always visible); a1 points at
 * the object's reference point. The function projects the point (RTPS, the
 * projection centre is screen X 0) and returns 1 when -X < SX <= X and
 * -Y < SY <= Y. Its three callers (0x8001F180, 0x8001FE34, 0x8002232C) pass
 * the object's own window from obj+0x28 and skip the whole object on 0.
 *
 * On a wide view the visible screen reaches m native pixels further on each
 * side, so the X half-window grows by m. The Y half-window, the projection
 * and the game's own flag test stay as they are. m is 0 at 4:3.
 */
#define BFM_VISIBLE_TEST 0x80021174u
#define BFM_ALWAYS_VISIBLE 0x7FFF7FFFu

static void bfm_visible_test_entry(CPUState* cpu, uint32_t address) {
    (void)address;
    const int32_t margin = psx_mod_widescreen_x_margin();
    const uint32_t window = cpu->gpr[4];
    if (margin <= 0) return;
    if (window == BFM_ALWAYS_VISIBLE) {
        psx_mod_counter_add("bfm.widescreen.visible_test_always", 1);
        return;
    }
    const int32_t half_x = (int16_t)(window & 0xFFFFu);
    if (half_x <= 0) return;
    int32_t wide_x = half_x + margin;
    if (wide_x > 0x7FFF) wide_x = 0x7FFF;
    cpu->gpr[4] = (window & 0xFFFF0000u) | (uint32_t)wide_x;
    psx_mod_counter_add("bfm.widescreen.visible_test_widened", 1);
}

/*
 * 0x8017C294 in the field overlay (Chapter 1 forest; not in the main EXE):
 * the terrain renderer (0x8017C974) asks it for the ground footprint of the
 * view. a0 points at the view's screen rectangle, signed halfwords
 * {x, y, w, h} = {-160, -120, 320, 240} at 0x801DA9A0; the function casts
 * the four corners onto the ground and returns the footprint's world
 * rectangle, and the renderer walks only the map cells inside it. A wide
 * view needs the footprint of the wide screen.
 *
 * The override wraps the original: it widens x and w by m pixels per side,
 * runs the original function, and puts the game's values back before it
 * returns, so no guest state changes outside the call (snapshots wait until
 * the override has returned). The residency guard declines the call when
 * another overlay holds other code at this address.
 */
#define BFM_FOOTPRINT 0x8017C294u
static const uint32_t k_footprint_words[3] = {
    0x27BDFEC8u, /* addiu sp,sp,-0x138 */
    0xAFBE0130u, /* sw fp,0x130(sp) */
    0x00C0F021u, /* move fp,a2 */
};

static int bfm_footprint_wrap(CPUState* cpu) {
    const int32_t margin = psx_mod_widescreen_x_margin();
    if (margin <= 0) return 0;
    const uint32_t rect = cpu->gpr[4];
    const uint16_t x = psx_mod_read_half(rect);
    const uint16_t w = psx_mod_read_half(rect + 4u);
    const int32_t sx = (int16_t)x, sw = (int16_t)w;
    if (sw <= 0 || sx != -(sw / 2)) return 0;
    int32_t wide_w = sw + 2 * margin;
    if (wide_w > 0x7FFE) wide_w = 0x7FFE;
    psx_mod_write_half(rect, (uint16_t)(int16_t)(-(wide_w / 2)));
    psx_mod_write_half(rect + 4u, (uint16_t)wide_w);
    func_override_call_original(cpu);
    psx_mod_write_half(rect, x);
    psx_mod_write_half(rect + 4u, w);
    psx_mod_counter_add("bfm.widescreen.footprint_widened", 1);
    return 1;
}

/*
 * The field HUD (HP/BP gauge and digits bottom left; money, Fusion, day and
 * the portrait bottom right) is persistent GPU packets in two fixed slot
 * arrays in main RAM, one per display buffer: 80 slots of 0x14 bytes from
 * 0x800A4F48 and from 0x800A5588 (rects 0x60/0x64 and 8x8 sprites 0x74;
 * screen X is centred on 0, the 4:3 picture spans -160..160). Story scenes
 * park the HUD 55 pixels down and outwards, just past the 4:3 edges, which a
 * wide view would show. Each VBlank the plugin marks every HUD rect/sprite in
 * those arrays as left-edge HUD (X < 0) or right-edge HUD (X >= 0); the
 * native-wide compositor then moves it by the live reveal to the wide
 * picture's edge. The HUD keeps its shape and docks to the wide corners, and
 * a parked HUD stays past the edge at every aspect. The tags change no guest
 * state and are inert at 4:3.
 */
#define BFM_HUD_SLOT_SIZE 0x14u
#define BFM_HUD_SLOTS 80u
static const uint32_t k_hud_arrays[2] = {0x800A4F48u, 0x800A5588u};

static void bfm_tag_hud(void) {
    if (psx_mod_widescreen_view_x_margin() <= 0) return;
    for (unsigned a = 0; a < 2; ++a) {
        for (uint32_t i = 0; i < BFM_HUD_SLOTS; ++i) {
            const uint32_t packet = k_hud_arrays[a] + i * BFM_HUD_SLOT_SIZE;
            const uint32_t words = psx_mod_read_word(packet) >> 24;
            const uint32_t op = psx_mod_read_word(packet + 4u) >> 24;
            if (words < 3u || words > 4u || op < 0x60u || op > 0x7Fu) continue;
            const int32_t x = (int16_t)psx_mod_read_half(packet + 8u);
            if (x < -1024 || x > 1023) continue;
            psx_mod_tag_hud_primitive(packet, x < 0 ? -1 : 1);
        }
    }
}

static void bfm_widescreen_activate(void) {
    char aspect[16] = "";
    (void)psx_mod_current_option_value("aspect", aspect, sizeof aspect);

    if (strcmp(aspect, "fit") == 0) {
        /* Fit to window: follow every resize from 4:3 with no upper limit.
         * The adaptive aspect replaces the fixed one once the window
         * exists, so no fixed aspect is set here. */
        (void)psx_mod_set_adaptive_display_aspect(0, 0);
    } else {
        (void)psx_mod_set_fixed_display_aspect(16, 9);
    }
    fprintf(stdout, "brave-fencer-musashi: widescreen %s\n",
            aspect[0] ? aspect : "16:9");
}

PSX_MOD_CONSTRUCTOR(bfm_register_widescreen_plugin) {
    (void)psx_mod_register_activation_plugin("bfm.widescreen",
                                             bfm_widescreen_activate);
    (void)psx_mod_register_function_entry_plugin(
        "bfm.widescreen", BFM_VISIBLE_TEST, bfm_visible_test_entry);
    (void)psx_mod_register_vblank_plugin("bfm.widescreen", bfm_tag_hud);
    (void)psx_mod_register_function_override(
        "bfm.widescreen:footprint", BFM_FOOTPRINT, bfm_footprint_wrap,
        k_footprint_words, 3, FO_CREDIT_SELF);
}
