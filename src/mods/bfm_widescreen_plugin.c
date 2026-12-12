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
 * the plugin piece below: an entry hook on the object visibility test. It is
 * identity while the display aspect is 4:3: the live widescreen margin is
 * then 0.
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
}
