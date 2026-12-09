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
 * one function-entry hook (below). Everything is identity while the display
 * aspect is 4:3: the live widescreen margin is then 0.
 */
#include "mod_plugins.h"
#include "cpu_state.h"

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
 * view needs the footprint of the wide screen, so a0 is pointed at a copy
 * of the rectangle that is m pixels wider on each side. The game's own
 * rectangle is not written. Another overlay can hold other code at this
 * address, so the hook acts only on this function's words and on a centred
 * rectangle.
 */
#define BFM_FOOTPRINT 0x8017C294u
static uint32_t s_wide_view_rect; /* guest address of the widened copy */

static int bfm_footprint_is_forest_function(void) {
    return psx_mod_read_word(BFM_FOOTPRINT) == 0x27BDFEC8u &&        /* addiu sp,sp,-0x138 */
           psx_mod_read_word(BFM_FOOTPRINT + 0x34u) == 0x84820004u && /* lh v0,4(a0) */
           psx_mod_read_word(BFM_FOOTPRINT + 0x38u) == 0x84950000u;  /* lh s5,0(a0) */
}

static void bfm_footprint_entry(CPUState* cpu, uint32_t address) {
    (void)address;
    const int32_t margin = psx_mod_widescreen_x_margin();
    if (margin <= 0 || s_wide_view_rect == 0 || !bfm_footprint_is_forest_function())
        return;
    const uint32_t rect = cpu->gpr[4];
    const int32_t x = (int16_t)psx_mod_read_half(rect);
    const int32_t w = (int16_t)psx_mod_read_half(rect + 4u);
    if (w <= 0 || x != -(w / 2)) return;
    int32_t wide_w = w + 2 * margin;
    if (wide_w > 0x7FFF) wide_w = 0x7FFF;
    psx_mod_write_half(s_wide_view_rect, (uint16_t)(int16_t)(-(wide_w / 2)));
    psx_mod_write_half(s_wide_view_rect + 2u, psx_mod_read_half(rect + 2u));
    psx_mod_write_half(s_wide_view_rect + 4u, (uint16_t)wide_w);
    psx_mod_write_half(s_wide_view_rect + 6u, psx_mod_read_half(rect + 6u));
    cpu->gpr[4] = s_wide_view_rect;
    psx_mod_counter_add("bfm.widescreen.footprint_widened", 1);
}

static void bfm_widescreen_activate(void) {
    if (s_wide_view_rect == 0)
        s_wide_view_rect = psx_mod_alloc_guest_memory(8u, 8u);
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
    (void)psx_mod_register_function_entry_plugin(
        "bfm.widescreen", BFM_FOOTPRINT, bfm_footprint_entry);
}
