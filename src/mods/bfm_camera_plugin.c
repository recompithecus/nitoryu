/*
 * Brave Fencer Musashi: right-stick camera.
 *
 * Backs the default-off package "brave-fencer-musashi.enhancement.camera".
 * With the package off nothing here runs and the camera is the original one.
 *
 * Where it works. The game lets the player turn the camera only in the town
 * areas whose camera handler runs an "8-direction step" function: each frame
 * it reads the pad, moves a direction index (camera +0xA0, 0..7) one step on
 * L2 (bit 0) or R2 (bit 1), and sets the camera's yaw target (+0x22) to
 * (index + 1) * 0x200. Areas without it ignore L2/R2 or use them to toggle the
 * zoom. This plugin wraps exactly that function, so it runs only where and
 * when the game itself would honour L2/R2: the condition is the game's own.
 * Everywhere else the stick does nothing.
 *
 * The function sits at one of nine addresses, by overlay (all area overlays
 * load at one slot, 0x80128158). Each wrap is guarded by the function's first
 * four words, which no other code binary holds at these addresses, and checks
 * five more words of the function before it acts.
 *
 * Camera record (0x80126948 for the field camera; the wrap uses a0):
 *   +0x18 pitch, +0x1A yaw, +0x20 pitch target, +0x22 yaw target
 *   (12-bit angles, 0x1000 = 360 degrees). The area's follow function, which
 *   runs right after the step, turns +0x1A toward +0x22 and eases +0x18 toward
 *   +0x20, then builds the view from them.
 *
 * Control. Right stick X turns the view (right = right, like R2) at a speed
 * that follows the deflection, up to 180 degrees per second; right stick Y
 * tilts it, up = look up (lower camera), unless "invert vertical" is on.
 * A 15 % radial dead zone, a 1.5 power response curve and a short ramp on the
 * speed keep small moves fine and starts and stops smooth. The stick writes
 * the yaw and its target together, so nothing eases back while it is held.
 *
 * After the stick is released the camera stays where it was left, as the
 * game's own camera does after an L2/R2 step: it never returns to a default
 * by itself. The direction index follows the stick's yaw (nearest of the
 * eight), so L2/R2 still step from wherever the camera points; a step hands
 * the yaw back to the game. A game write to the camera (an area change, a
 * scene) also hands it back, and resets the tilt.
 *
 * Tilt range: 0xE4 (20 degrees down) to 0x3A0 (82 degrees); the towns
 * start at 0x238 (50 degrees). The floor comes from the projection: the
 * game's GTE projection distance H is 500 for a 240-line screen, so the top
 * screen edge looks 13.5 degrees above the view axis; at 20 degrees it still
 * looks 6.5 degrees below the horizon (5.7 at 21:9), so no picture shows the
 * empty space above the town. Near 90 degrees the view and reference points
 * coincide on the ground plane and the game's camera-relative movement loses
 * its heading; at 82 degrees and full distance they are 167 units apart.
 *
 * Lower angle, closer camera. The game has no camera collision, and at its
 * own distance a lower camera sits inside the roofs next to Musashi. Below
 * the town pitch the plugin pulls the camera in on the distance target
 * (+0x14; the follow eases the distance +0x10 toward it by 1/4 per frame):
 *   distance = town distance * g(pitch),
 *   g = 1 - 0.55 * (1 - (1 - t)^3),  t = (0x238 - pitch) / (0x238 - floor),
 * t clamped to 0..1: an ease-out, so the camera drops under the eaves early
 * in the tilt. In the village 1200 at 50 degrees, 925 at 45, 736 at 40, 564
 * at 30, 540 at 20. 0x238 is the pitch every town camera of the family starts
 * at (its set-up stores it in all ten overlays); the town distance differs
 * (0x4B0, 0x3B6 in SC04_015), so it is read from RAM as distance / g(pitch)
 * whenever the record no longer holds what the plugin last wrote (first call,
 * a pause, a savestate load, a game write): pitch and distance are written
 * together, and the game's distances are multiples of 50, so the division
 * gives the town distance back exactly; a cached copy is used while the
 * record is unchanged. (Taking the record's distance itself as the base
 * after a pause shrank the camera step by step: a soak reached 85.)
 *
 * State is host-side and presentation-only: the stick is read with
 * psx_mod_read_local_pad_sticks, which is centred under netplay and rollback,
 * and then the wrap changes nothing.
 */
#include "mod_plugins.h"
#include "cpu_state.h"
#include "func_override.h"

#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

#define CAM_PITCH 0x18u
#define CAM_YAW 0x1Au
#define CAM_PITCH_TARGET 0x20u
#define CAM_YAW_TARGET 0x22u

#define ANGLE_ONE 4096.0
#define STEP_YAW 0x200 /* one direction step: 45 degrees */

#define PITCH_MIN 0xE4
#define TOWN_PITCH 0x238 /* every town camera of the family starts here */
#define CAM_DISTANCE_TARGET 0x14u
#define PULL_IN 0.55 /* distance at the floor: 45 % of the game's */
#define NO_DISTANCE INT32_MIN
#define PITCH_MAX 0x3A0

#define DEAD_ZONE 0.15
#define CURVE 1.5
#define YAW_SPEED (ANGLE_ONE / 2.0)   /* 180 degrees per second */
#define PITCH_SPEED (ANGLE_ONE / 4.0) /* 90 degrees per second */
#define RAMP_UP_S 0.10
#define RAMP_DOWN_S 0.06
#define VBLANK_HZ 59.94
#define RESET_GAP 30u /* vblanks without a step call: a new scene */

/* The step function's first four words (the override's residency guard). */
static const uint32_t k_guard[4] = {
    0x27BDFFC8u, /* addiu sp,sp,-0x38 */
    0xAFB1001Cu, /* sw s1,0x1c(sp) */
    0x00808821u, /* move s1,a0 */
    0xAFB5002Cu, /* sw s5,0x2c(sp) */
};

/* More of the same function, checked before the wrap acts. */
static const struct {
    uint32_t offset, word;
} k_body[] = {
    {0x34u, 0x0C0521FDu},  /* jal 0x801487F4 (pad held) */
    {0x40u, 0x0C052200u},  /* jal 0x80148800 (pad pressed) */
    {0x48u, 0x2403005Bu},  /* li v1,0x5b (turn speed) */
    {0x60u, 0x24100555u},  /* li s0,0x555 (step limit) */
    {0x114u, 0xA6220022u}, /* sh v0,0x22(s1) (yaw target) */
};

typedef struct {
    int live;           /* the step ran within RESET_GAP vblanks */
    uint32_t cam;       /* camera record of the last call */
    uint32_t last_vb;   /* vblank count at the last call */
    int engaged;        /* the stick owns the yaw */
    double yaw;         /* stick yaw, 0..4096 */
    uint16_t yaw_written;
    double yaw_rate;    /* angle units per second, ramped */
    double pitch_rate;
    double pitch;          /* stick pitch (fractional) */
    int pitch_written;     /* last pitch target written, -1 = none */
    double dist_base;      /* the town distance (distance at g = 1) */
    int32_t dist_written;  /* last distance target written, NO_DISTANCE = none */
} BfmCamState;

static BfmCamState s_cam;
static volatile uint32_t s_vblanks;
static int s_invert_y;

static void bfm_camera_vblank(void) { s_vblanks++; }

static void bfm_camera_reset(void) {
    memset(&s_cam, 0, sizeof s_cam);
    s_cam.pitch_written = -1;
    s_cam.dist_written = NO_DISTANCE;
}

static int bfm_camera_body_ok(uint32_t site) {
    for (unsigned i = 0; i < sizeof k_body / sizeof k_body[0]; ++i)
        if (psx_mod_read_word(site + k_body[i].offset) != k_body[i].word) return 0;
    return 1;
}

/* Stick byte (0..255, centre 128) pair to a deflection with a radial dead
 * zone and the response curve; each component in -1..1. */
static void bfm_camera_deflection(uint8_t sx, uint8_t sy, double* out_x, double* out_y) {
    double x = ((double)sx - 128.0) / 127.0;
    double y = ((double)sy - 128.0) / 127.0;
    if (x > 1.0) x = 1.0;
    if (x < -1.0) x = -1.0;
    if (y > 1.0) y = 1.0;
    if (y < -1.0) y = -1.0;
    const double m = sqrt(x * x + y * y);
    *out_x = *out_y = 0.0;
    if (m <= DEAD_ZONE) return;
    const double n = ((m > 1.0 ? 1.0 : m) - DEAD_ZONE) / (1.0 - DEAD_ZONE);
    const double scale = pow(n, CURVE) / m;
    *out_x = x * scale;
    *out_y = y * scale;
}

static double bfm_camera_ramp(double rate, double target, double dt) {
    const double tau = fabs(target) > fabs(rate) ? RAMP_UP_S : RAMP_DOWN_S;
    const double k = 1.0 - exp(-dt / tau);
    const double next = rate + (target - rate) * k;
    return fabs(next) < 1.0 && target == 0.0 ? 0.0 : next;
}

static uint16_t bfm_wrap_angle(double a) {
    long v = lround(a);
    return (uint16_t)(v & 0xFFF);
}

static void bfm_camera_yaw(uint32_t cam, uint32_t dirp, double x, double dt) {
    BfmCamState* s = &s_cam;
    s->yaw_rate = bfm_camera_ramp(s->yaw_rate, x * YAW_SPEED, dt);
    if (!s->engaged) {
        if (x == 0.0) {
            s->yaw_rate = 0.0;
            return;
        }
        s->engaged = 1;
        s->yaw = (double)(psx_mod_read_half(cam + CAM_YAW) & 0xFFF);
    }
    s->yaw = fmod(s->yaw + s->yaw_rate * dt, ANGLE_ONE);
    if (s->yaw < 0.0) s->yaw += ANGLE_ONE;
    const uint16_t yaw = bfm_wrap_angle(s->yaw);
    psx_mod_write_half(cam + CAM_YAW, yaw);
    psx_mod_write_half(cam + CAM_YAW_TARGET, yaw);
    s->yaw_written = yaw;
    /* Direction index of the nearest step, so L2/R2 step from here. */
    const long step = lround(s->yaw / STEP_YAW);
    psx_mod_write_byte(dirp, (uint8_t)((step - 1) & 7));
    psx_mod_counter_add("bfm.camera.yaw", 1);
}

/* Distance factor for a pitch (header comment): 1 at and above the town
 * pitch, down to 1 - PULL_IN at the floor. */
static double bfm_camera_pull(double pitch) {
    double t = (double)(TOWN_PITCH - pitch) / (double)(TOWN_PITCH - PITCH_MIN);
    if (t < 0.0) t = 0.0;
    if (t > 1.0) t = 1.0;
    const double u = 1.0 - t;
    return 1.0 - PULL_IN * (1.0 - u * u * u);
}

/* The town distance that, pulled in for this pitch and rounded, gives the
 * record's distance. Every distance the game's cameras set is a multiple of
 * 50 (0x4B0, 0x3B6, 0x384, 0x708, ...), so the multiple of 50 among the
 * candidates is taken when there is one: the game's value comes back exactly
 * and no rounding error survives a pause or a savestate load. */
static double bfm_camera_town_distance(int32_t dist, int pitch) {
    const double g = bfm_camera_pull((double)pitch);
    const double lo = ((double)dist - 0.5) / g, hi = ((double)dist + 0.5) / g;
    const double m = ceil(lo / 50.0) * 50.0;
    return m < hi ? m : (double)dist / g;
}

/* Tilt from the stick, and the distance that goes with the tilt. */
static void bfm_camera_pitch(uint32_t cam, double y, double dt) {
    BfmCamState* s = &s_cam;
    const int target = (int16_t)psx_mod_read_half(cam + CAM_PITCH_TARGET);
    const int32_t dist = (int32_t)psx_mod_read_word(cam + CAM_DISTANCE_TARGET);
    if (target != s->pitch_written || dist != s->dist_written) {
        /* First call, lost state, or the game wrote: start from the record. */
        s->pitch = (double)target;
        s->dist_base = bfm_camera_town_distance(dist, target);
        s->pitch_written = -1;
        s->dist_written = NO_DISTANCE;
    }
    /* Stick up is y < 0. A lower pitch lowers the camera, so the view looks
     * up: not inverted, stick up lowers the pitch. */
    const double dir = s_invert_y ? -1.0 : 1.0;
    s->pitch_rate = bfm_camera_ramp(s->pitch_rate, y * dir * PITCH_SPEED, dt);
    if (s->pitch_rate == 0.0) return;
    const double lo = s->pitch < PITCH_MIN ? s->pitch : PITCH_MIN;
    const double hi = s->pitch > PITCH_MAX ? s->pitch : PITCH_MAX;
    double p = s->pitch + s->pitch_rate * dt;
    if (p < lo) p = lo;
    if (p > hi) p = hi;
    s->pitch = p;
    const int pitch = (int)lround(p);
    /* From the written (whole) pitch, so the record alone gives it back. */
    const int32_t d = (int32_t)lround(s->dist_base * bfm_camera_pull((double)pitch));
    psx_mod_write_half(cam + CAM_PITCH_TARGET, (uint16_t)pitch);
    psx_mod_write_half(cam + CAM_PITCH, (uint16_t)pitch);
    psx_mod_write_word(cam + CAM_DISTANCE_TARGET, (uint32_t)d);
    s->pitch_written = pitch;
    s->dist_written = d;
    psx_mod_counter_add("bfm.camera.pitch", 1);
}

static int bfm_camera_step(CPUState* cpu, uint32_t site) {
    if (!bfm_camera_body_ok(site)) {
        psx_mod_counter_add("bfm.camera.body_mismatch", 1);
        return 0;
    }
    const uint32_t cam = cpu->gpr[4];
    const uint32_t dirp = cpu->gpr[5];
    BfmCamState* s = &s_cam;

    const uint32_t now = s_vblanks;
    const uint32_t gap = now - s->last_vb;
    if (!s->live || gap > RESET_GAP || cam != s->cam) {
        bfm_camera_reset();
        s->live = 1;
        s->cam = cam;
    }
    s->last_vb = now;
    const double dt = (double)(gap == 0 ? 1u : gap > 4u ? 4u : gap) / VBLANK_HZ;

    /* A write to the yaw that is not ours (a scene, an area set-up) hands
     * the camera back to the game. */
    if (s->engaged && (psx_mod_read_half(cam + CAM_YAW) & 0xFFF) != s->yaw_written) {
        s->engaged = 0;
        s->yaw_rate = 0.0;
    }

    uint8_t sticks[4];
    const int local = psx_mod_read_local_pad_sticks(0, sticks);
    const uint8_t dir_before = psx_mod_read_byte(dirp);
    func_override_call_original(cpu);
    if (!local) {
        s->engaged = 0;
        return 1;
    }
    if (psx_mod_read_byte(dirp) != dir_before) {
        /* L2/R2 stepped: the game owns the yaw again. */
        s->engaged = 0;
        s->yaw_rate = 0.0;
    }

    double x, y;
    bfm_camera_deflection(sticks[2], sticks[3], &x, &y);
    bfm_camera_yaw(cam, dirp, x, dt);
    bfm_camera_pitch(cam, y, dt);
    return 1;
}

#define BFM_CAMERA_SITE(name, address) \
    static int name(CPUState* cpu) { return bfm_camera_step(cpu, address); }
/* By overlay: ov_SC03_124; ov_SC04_015; ov_SC04_018 and ov_SC04_019;
 * ov_SC05_017; ov_SC03_001 (Grillin' Village); ov_SC04_020; ov_SC03_125;
 * ov_SC05_018; ov_SC03_002 (village approach). */
BFM_CAMERA_SITE(bfm_camera_site_0, 0x8017DBC4u)
BFM_CAMERA_SITE(bfm_camera_site_1, 0x8017DBECu)
BFM_CAMERA_SITE(bfm_camera_site_2, 0x8017E26Cu)
BFM_CAMERA_SITE(bfm_camera_site_3, 0x8017E284u)
BFM_CAMERA_SITE(bfm_camera_site_4, 0x8017EA58u)
BFM_CAMERA_SITE(bfm_camera_site_5, 0x8017EA7Cu)
BFM_CAMERA_SITE(bfm_camera_site_6, 0x8017EAA4u)
BFM_CAMERA_SITE(bfm_camera_site_7, 0x801800E0u)
BFM_CAMERA_SITE(bfm_camera_site_8, 0x80180AC0u)

static const struct {
    uint32_t address;
    PSXModFunctionOverrideFn fn;
} k_sites[] = {
    {0x8017DBC4u, bfm_camera_site_0}, {0x8017DBECu, bfm_camera_site_1},
    {0x8017E26Cu, bfm_camera_site_2}, {0x8017E284u, bfm_camera_site_3},
    {0x8017EA58u, bfm_camera_site_4}, {0x8017EA7Cu, bfm_camera_site_5},
    {0x8017EAA4u, bfm_camera_site_6}, {0x801800E0u, bfm_camera_site_7},
    {0x80180AC0u, bfm_camera_site_8},
};

static void bfm_camera_read_options(void) {
    char invert[8] = "";
    (void)psx_mod_current_option_value("invert_vertical", invert, sizeof invert);
    s_invert_y = strcmp(invert, "true") == 0;
}

static void bfm_camera_activate(void) {
    bfm_camera_reset();
    bfm_camera_read_options();
    fprintf(stdout, "brave-fencer-musashi: right-stick camera (invert vertical: %s)\n",
            s_invert_y ? "yes" : "no");
}

static int bfm_camera_option_changed(const char* option_id, const char* value) {
    if (strcmp(option_id, "invert_vertical") != 0) return 0;
    s_invert_y = value && strcmp(value, "true") == 0;
    return 1;
}

PSX_MOD_CONSTRUCTOR(bfm_register_camera_plugin) {
    (void)psx_mod_register_activation_plugin("bfm.camera", bfm_camera_activate);
    (void)psx_mod_register_session_reset_plugin("bfm.camera", bfm_camera_reset);
    (void)psx_mod_register_savestate_plugin("bfm.camera", bfm_camera_reset);
    (void)psx_mod_register_vblank_plugin("bfm.camera", bfm_camera_vblank);
    (void)psx_mod_register_option_changed_plugin("bfm.camera", bfm_camera_option_changed);
    unsigned failed = 0;
    for (unsigned i = 0; i < sizeof k_sites / sizeof k_sites[0]; ++i)
        if (!psx_mod_register_function_override("bfm.camera:step", k_sites[i].address,
                                                k_sites[i].fn, k_guard, 4, FO_CREDIT_SELF))
            ++failed;
    if (failed)
        fprintf(stderr, "brave-fencer-musashi: %u camera hooks not registered\n", failed);
}
