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
 * Lower angle, closer camera: below the town pitch the camera moves in
 * toward Musashi and looks a little higher, toward his shoulders, so the
 * floor is an over-the-shoulder view. The game has no camera collision; at
 * its own distance a low camera also sits inside the roofs next to him.
 * With h = 0.4 t + 0.6 t^2, t = (0x238 - pitch) / (0x238 - floor) clamped
 * to 0..1 (it starts at once below the town pitch and speeds up toward the
 * floor):
 *   distance target (+0x14) = town distance * (1 - (1 - low) * h),
 *   look-at height (+0x30 and +0x2A, reference offset Y; negative is up)
 *     = town offset - 60 * h,
 * where low is the option "low-angle distance" (percent of the town distance
 * at the floor, default 25). The follow eases the distance +0x10 toward
 * +0x14 by 1/4 per frame. Village at the default: 1200 at 50 degrees, 1126
 * at 45, 1021 at 40, 822 at 33, 719 at 30, 477 at 24, 300 at 20; look-at 0,
 * 5, 12, 25, 32, 48, 60 units up.
 *
 * Near plane: the game drops a model's polygons once they come too close to
 * the camera. At 20 degrees beside the fountain Musashi is whole at a
 * distance of 270 and loses his body at 240 (pictures of the vanilla build
 * with the record written). The distance therefore never goes below 280
 * (NEAR_MIN), whatever the option says; a town distance below that is left
 * as it is.
 *
 * 0x238 is the pitch every town camera of the family starts at (all ten
 * overlays store it). Their distance (0x4B0; 0x3B6 in SC04_015) and look-at
 * offset (0; -0x50 in SC04_015) differ, so they are kept while the record
 * holds what the plugin last wrote (also across a pause), and worked out
 * from the record otherwise (a savestate load, a game write): offset =
 * record - lift(pitch) exactly; distance = record / factor(pitch), snapped to
 * the multiple of 50 among the candidates (every distance the game sets is
 * one), which is exact unless the near limit cut the distance, where the
 * town distance 0x4B0 is assumed. (Taking the record's distance itself as
 * the base after a pause shrank the camera step by step: a soak reached 85.)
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
#include <stdlib.h>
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
#define CAM_REF_Y 0x2Au
#define CAM_REF_Y_TARGET 0x30u
#define LOW_DEFAULT 25   /* percent of the town distance at the floor */
#define NEAR_MIN 280     /* below this the near plane cuts Musashi */
#define LIFT_MAX 60      /* look-at raised this much at the floor */
#define TOWN_DISTANCE 0x4B0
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
    int ref_base;          /* the town look-at offset Y */
    int ref_written;       /* last look-at offset written */
} BfmCamState;

static BfmCamState s_cam;
static volatile uint32_t s_vblanks;
static int s_invert_y;
static int s_low_pct = LOW_DEFAULT;

static void bfm_camera_vblank(void) { s_vblanks++; }

static void bfm_camera_reset(void) {
    memset(&s_cam, 0, sizeof s_cam);
    s_cam.pitch_written = -1;
    s_cam.dist_written = NO_DISTANCE;
}

/* After a gap (a pause, a menu) only the motion starts again; what the
 * plugin wrote stays valid while the record still holds it. */
static void bfm_camera_restart_motion(void) {
    s_cam.engaged = 0;
    s_cam.yaw_rate = 0.0;
    s_cam.pitch_rate = 0.0;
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

/* How far a pitch is into the low range: 0 at the town pitch and above,
 * 1 at the floor, starting at once and speeding up (header comment). */
static double bfm_camera_low(double pitch) {
    double t = (double)(TOWN_PITCH - pitch) / (double)(TOWN_PITCH - PITCH_MIN);
    if (t < 0.0) t = 0.0;
    if (t > 1.0) t = 1.0;
    return 0.4 * t + 0.6 * t * t;
}

static double bfm_camera_pull(double pitch) {
    return 1.0 - (1.0 - s_low_pct / 100.0) * bfm_camera_low(pitch);
}

static int bfm_camera_lift(int pitch) {
    return (int)lround(LIFT_MAX * bfm_camera_low((double)pitch));
}

static int32_t bfm_camera_distance_for(double base, int pitch) {
    int32_t d = (int32_t)lround(base * bfm_camera_pull((double)pitch));
    const int32_t floor = base < NEAR_MIN ? (int32_t)lround(base) : NEAR_MIN;
    return d < floor ? floor : d;
}

/* The town distance that gives the record's distance at this pitch (header
 * comment): the multiple of 50 among the candidates when there is one. */
static double bfm_camera_town_distance(int32_t dist, int pitch) {
    if (dist <= NEAR_MIN && pitch < TOWN_PITCH) return TOWN_DISTANCE;
    const double g = bfm_camera_pull((double)pitch);
    const double lo = ((double)dist - 0.5) / g, hi = ((double)dist + 0.5) / g;
    const double m = ceil(lo / 50.0) * 50.0;
    return m < hi ? m : (double)dist / g;
}

/* Tilt from the stick, and the distance and look-at height that go with it. */
static void bfm_camera_pitch(uint32_t cam, double y, double dt) {
    BfmCamState* s = &s_cam;
    const int target = (int16_t)psx_mod_read_half(cam + CAM_PITCH_TARGET);
    const int32_t dist = (int32_t)psx_mod_read_word(cam + CAM_DISTANCE_TARGET);
    const int ref = (int16_t)psx_mod_read_half(cam + CAM_REF_Y_TARGET);
    if (target != s->pitch_written || dist != s->dist_written || ref != s->ref_written) {
        /* First call, lost state, or the game wrote: start from the record. */
        s->pitch = (double)target;
        s->dist_base = bfm_camera_town_distance(dist, target);
        s->ref_base = ref + bfm_camera_lift(target);
        s->pitch_written = -1;
        s->dist_written = NO_DISTANCE;
        s->ref_written = INT32_MIN;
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
    const int32_t d = bfm_camera_distance_for(s->dist_base, pitch);
    const int r = s->ref_base - bfm_camera_lift(pitch);
    psx_mod_write_half(cam + CAM_PITCH_TARGET, (uint16_t)pitch);
    psx_mod_write_half(cam + CAM_PITCH, (uint16_t)pitch);
    psx_mod_write_word(cam + CAM_DISTANCE_TARGET, (uint32_t)d);
    psx_mod_write_half(cam + CAM_REF_Y_TARGET, (uint16_t)r);
    psx_mod_write_half(cam + CAM_REF_Y, (uint16_t)r);
    s->pitch_written = pitch;
    s->dist_written = d;
    s->ref_written = r;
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
    if (!s->live || cam != s->cam) {
        bfm_camera_reset();
        s->live = 1;
        s->cam = cam;
    } else if (gap > RESET_GAP) {
        bfm_camera_restart_motion();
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

static int bfm_camera_parse_low(const char* value) {
    int v = LOW_DEFAULT;
    if (value && *value) v = atoi(value);
    if (v < 10) v = 10;
    if (v > 100) v = 100;
    return v;
}

static void bfm_camera_read_options(void) {
    char invert[8] = "", low[8] = "";
    (void)psx_mod_current_option_value("invert_vertical", invert, sizeof invert);
    s_invert_y = strcmp(invert, "true") == 0;
    (void)psx_mod_current_option_value("low_angle_distance", low, sizeof low);
    s_low_pct = bfm_camera_parse_low(low);
}

static void bfm_camera_activate(void) {
    bfm_camera_reset();
    bfm_camera_read_options();
    fprintf(stdout,
            "brave-fencer-musashi: right-stick camera (invert vertical: %s, low-angle distance: %d%%)\n",
            s_invert_y ? "yes" : "no", s_low_pct);
}

static int bfm_camera_option_changed(const char* option_id, const char* value) {
    if (strcmp(option_id, "invert_vertical") == 0) {
        s_invert_y = value && strcmp(value, "true") == 0;
        return 1;
    }
    if (strcmp(option_id, "low_angle_distance") == 0) {
        s_low_pct = bfm_camera_parse_low(value);
        return 1;
    }
    return 0;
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
