/*
 * kof2003_hooks.c — Native C Dispatch Hooks for the imported slot $30 (Hugo)
 *
 * Implements ADR 0004: character-specific gameplay for imported fighters runs
 * as C code with typed Work RAM and NEO-PVC accessors, calling KOF 2003's
 * shared 68000 engine subroutines. See kof2003_hooks.h for the calling
 * protocol every hook follows.
 *
 * Zero ROM data, zero copyright material.
 *
 * [DEPRECATED / ARCHIVED PROTOTYPE PATTERN]:
 * The tag sniffing (is_guile(), inspecting RAM tags or name lengths) and dual
 * Guile/Hugo routing within a single slot ($30) in this file represents legacy
 * prototype scaffolding. Under ADR 0005, every fighter in the Curated Tier
 * receives their own dedicated module in src/fighters/, and slot ID strictly
 * dictates fighter identity. See docs/legacy/guile-hugo-prototypes-archival.md.
 */

#include "kof2003_hooks.h"
#include <neogeorecomp/bus.h>
#include <neogeorecomp/cpu.h>
#include <stdio.h>
#include <string.h>

#define HUGO_ID              0x30u
#define HUGO_CLOSE_RANGE_PX  48   /* close/far split for standing normals (to tune in the Rehearsal) */
#define GUILE_CLOSE_RANGE_PX 36
#define HOOK_CYCLES          16   /* cycles charged per native hook entry */

static int is_guile(void) {
    uint32_t tag = ng_r32(0x0555F4u);
    if (tag == 0x4755494Cu) return 1; /* 'GUIL' */
    if (tag == 0x4855474Fu) return 0; /* 'HUGO' */
    return ng_r8(0x053540u) == 5;      /* 5 letters = GUILE */
}

static ng_func_t *s_tab = NULL;
static ng_func_t s_orig_command_check = NULL;

/* ---- protocol helpers ---- */

/* Run a 68000 subroutine to completion (never call a recompiled routine directly). */
static void kof_call_68k(uint32_t addr) { exec_call_68k(addr); }

static void kof_call_with_d0(uint32_t addr, uint16_t d0) {
    CPU.d[0] = (CPU.d[0] & 0xFFFF0000u) | d0;
    kof_call_68k(addr);
}

/* Leave the hook like an RTS. */
static void kof_return(void) {
    ng_cycles += HOOK_CYCLES;
    CPU.pc = ng_pop32();
}

int kof2003_is_native_hook_pc(uint32_t pc) {
    pc &= 0xFFFFFEu;
    return (pc >= KOF_SLOT30_HOOK_BASE_ROM && pc < KOF_SLOT30_HOOK_END_ROM) || pc == KOF_ENGINE_COMMAND_CHECK;
}

static int is_p1_object(uint32_t a4) { return (ng_r16(a4 + KOF_OBJ_TEAM_FLAGS) & 5u) != 0; }

/* ---- input reading (facing-normalised descriptor and input-change history) ---- */

#define DIRS (KOF_IN_UP | KOF_IN_DOWN | KOF_IN_BACK | KOF_IN_FWD)

/* Looks for the motion's directions, in order, in the input segments of the last `window`
 * frames: the one in progress (held now), then the completed ones from the history ring,
 * newest first. Segments with other directions in between are skipped. */
static int motion_in_history(int is_p1, int window, const uint8_t *steps, int nsteps) {
    uint32_t desc = is_p1 ? KOF_WRAM_P1_INPUT_DESC : KOF_WRAM_P2_INPUT_DESC;
    uint32_t ring = is_p1 ? KOF_WRAM_P1_INPUT_RING : KOF_WRAM_P2_INPUT_RING;
    uint16_t cursor = ng_r16(ring);
    int k = nsteps - 1, frames = 0;
    if ((ng_r8(desc + KOF_INPUT_DESC_HELD) & DIRS) == steps[k]) k--;
    for (int i = 0; i < (int)(KOF_INPUT_RING_BYTES / 2u) && k >= 0 && frames <= window; i++) {
        uint32_t at = ring + 2u + ((uint32_t)(cursor - 2 * i) & (KOF_INPUT_RING_BYTES - 1u));
        uint8_t dir = ng_r8(at + 1u) & DIRS;
        if (dir == steps[k]) k--;
        frames += ng_r8(at);
    }
    return k < 0;
}

#define DF (KOF_IN_DOWN | KOF_IN_FWD)
#define DB (KOF_IN_DOWN | KOF_IN_BACK)
static const uint8_t M_QCF[] = {KOF_IN_DOWN, DF, KOF_IN_FWD};
static const uint8_t M_QCB[] = {KOF_IN_DOWN, DB, KOF_IN_BACK};
static const uint8_t M_HCB[] = {KOF_IN_FWD, KOF_IN_DOWN, KOF_IN_BACK};
static const uint8_t M_DP[]  = {KOF_IN_FWD, KOF_IN_DOWN, DF};
static const uint8_t M_QCF2[] = {KOF_IN_DOWN, DF, KOF_IN_FWD, KOF_IN_DOWN, DF, KOF_IN_FWD};
#define MOTION(p, w, m) motion_in_history((p), (w), (m), (int)sizeof(m))

/* Checks for a charged direction held for at least min_charge_frames before releasing to release_mask within max_window frames. */
static int charge_in_history(int is_p1, uint8_t charge_mask, int min_charge_frames, uint8_t release_mask, int max_window) {
    uint32_t desc = is_p1 ? KOF_WRAM_P1_INPUT_DESC : KOF_WRAM_P2_INPUT_DESC;
    uint32_t ring = is_p1 ? KOF_WRAM_P1_INPUT_RING : KOF_WRAM_P2_INPUT_RING;
    uint16_t cursor = ng_r16(ring);
    uint8_t held = ng_r8(desc + KOF_INPUT_DESC_HELD) & DIRS;
    int release_found = (held & release_mask) == release_mask;
    int charge_frames = 0, total_frames = 0;
    for (int i = 0; i < (int)(KOF_INPUT_RING_BYTES / 2u) && total_frames <= max_window; i++) {
        uint32_t at = ring + 2u + ((uint32_t)(cursor - 2 * i) & (KOF_INPUT_RING_BYTES - 1u));
        uint8_t dir = ng_r8(at + 1u) & DIRS;
        uint8_t dur = ng_r8(at);
        total_frames += dur;
        if (!release_found) {
            if ((dir & release_mask) == release_mask) {
                release_found = 1;
            }
        } else {
            if ((dir & charge_mask) == charge_mask) {
                charge_frames += dur;
                if (charge_frames >= min_charge_frames) return 1;
            } else if (charge_frames > 0) {
                break;
            }
        }
    }
    return 0;
}

/* ---- Hugo's command evaluation (called from the per-frame command check) ---- */

static int spend_stocks(int stocks) {
    kof_call_with_d0(KOF_FN_SPEND_STOCKS, (uint16_t)stocks);
    return (int16_t)(CPU.d[0] & 0xFFFFu) == -1;
}

static int32_t pos_y(uint32_t a4) { return (int32_t)ng_r32(a4 + KOF_OBJ_POS_Y); }

/* Spawns the super freeze and flash (TOOLTASK $002C for super, $002D for leader super). */
static void spawn_super_flash(uint32_t a4, int is_leader) {
    uint32_t saved_d0 = CPU.d[0];
    uint32_t saved_d1 = CPU.d[1];
    uint32_t saved_d2 = CPU.d[2];
    uint32_t saved_a4 = CPU.a[4];
    CPU.d[0] = (CPU.d[0] & 0xFFFF0000u) | (is_leader ? 0x002Du : 0x002Cu);
    CPU.d[1] = (CPU.d[1] & 0xFFFF0000u) | 0;
    CPU.d[2] = (CPU.d[2] & 0xFFFF0000u) | 0;
    CPU.a[4] = a4;
    kof_call_68k(KOF_FN_SPAWN_EFFECT);
    CPU.d[0] = saved_d0;
    CPU.d[1] = saved_d1;
    CPU.d[2] = saved_d2;
    CPU.a[4] = saved_a4;
}

static int opponent_distance_px(uint32_t a4) {
    uint32_t a3 = CPU.a[3];
    kof_call_68k(KOF_FN_LOAD_OPPONENT);
    uint32_t opp = CPU.a[3];
    CPU.a[3] = a3;
    if (opp == 0xFFFFFFFFu) return 9999;
    int32_t dx = ((int32_t)ng_r32(opp + KOF_OBJ_POS_X) - (int32_t)ng_r32(a4 + KOF_OBJ_POS_X)) >> 16;
    return dx < 0 ? -dx : dx;
}

/* Returns the state Hugo's input asks for, or -1. Specials first, then normals. */
static int hugo_command(uint32_t a4) {
    int p1 = is_p1_object(a4);
    uint32_t desc = p1 ? KOF_WRAM_P1_INPUT_DESC : KOF_WRAM_P2_INPUT_DESC;
    uint8_t held = ng_r8(desc + KOF_INPUT_DESC_HELD), edge = ng_r8(desc + KOF_INPUT_DESC_PRESSED);
    uint8_t punch = edge & (KOF_IN_A | KOF_IN_C), kick = edge & (KOF_IN_B | KOF_IN_D);
    if (!(edge & (KOF_IN_A | KOF_IN_B | KOF_IN_C | KOF_IN_D))) return -1;

    int air = (ng_r8(a4 + KOF_OBJ_COMBAT_FLAGS_D8) & 4u) != 0 || pos_y(a4) > 0;

    /* Ground specials and supers (Hugo has no airborne specials). */
    if (!air) {
        if ((edge & (KOF_IN_B | KOF_IN_D)) == (KOF_IN_B | KOF_IN_D) && MOTION(p1, 30, M_QCF2) && spend_stocks(2)) return 0x7C; /* Hammer Mountain (Leader Super) */
        if (punch && MOTION(p1, 30, M_QCF2) && spend_stocks(1)) return 0x7A;  /* Hammer Frenzy */
        if (kick && MOTION(p1, 30, M_QCF2) && spend_stocks(1)) return 0x7B;   /* Megaton Press */
        if (punch && MOTION(p1, 22, M_HCB)) return (edge & KOF_IN_C) ? 0x75 : 0x74; /* Moonsault Press */
        if (kick && MOTION(p1, 18, M_DP)) return (edge & KOF_IN_D) ? 0x77 : 0x76;   /* Shootdown Backbreaker */
        if (kick && MOTION(p1, 22, M_HCB)) return (edge & KOF_IN_D) ? 0x79 : 0x78;  /* Meat Squasher */
        if (kick && MOTION(p1, 16, M_QCF)) return (edge & KOF_IN_D) ? 0x73 : 0x72;  /* Monster Lariat */
        if (punch && MOTION(p1, 16, M_QCB)) return (edge & KOF_IN_C) ? 0x71 : 0x70; /* Giant Palm Bomber */
    }

    /* Normals: the universal states, whose action tables Hugo's actions follow. */
    if ((edge & (KOF_IN_C | KOF_IN_D)) == (KOF_IN_C | KOF_IN_D)) return -1; /* C+D: the universal list handles it */
    int low = (held & KOF_IN_DOWN) != 0 || air; /* crouching or airborne */
    if (low) {
        if (edge & KOF_IN_A) return 0x4C;
        if (edge & KOF_IN_B) return 0x4F;
        if (edge & KOF_IN_C) return 0x52;
        return 0x55;
    }
    int close = opponent_distance_px(a4) <= HUGO_CLOSE_RANGE_PX;
    if (edge & KOF_IN_A) return close ? 0x41 : 0x40;
    if (edge & KOF_IN_B) return close ? 0x43 : 0x42;
    if (edge & KOF_IN_C) return close ? 0x46 : 0x45;
    return close ? 0x49 : 0x48;
}

/* Returns the state Guile's input asks for, or -1. Specials first, then normals. */
static int guile_command(uint32_t a4) {
    int p1 = is_p1_object(a4);
    uint32_t desc = p1 ? KOF_WRAM_P1_INPUT_DESC : KOF_WRAM_P2_INPUT_DESC;
    uint8_t held = ng_r8(desc + KOF_INPUT_DESC_HELD), edge = ng_r8(desc + KOF_INPUT_DESC_PRESSED);
    uint8_t punch = edge & (KOF_IN_A | KOF_IN_C), kick = edge & (KOF_IN_B | KOF_IN_D);
    if (!(edge & (KOF_IN_A | KOF_IN_B | KOF_IN_C | KOF_IN_D))) return -1;

    int air = (ng_r8(a4 + KOF_OBJ_COMBAT_FLAGS_D8) & 4u) != 0 || pos_y(a4) > 0;

    /* Ground specials, supers and crouch normals (Guile has no airborne specials). */
    if (!air) {
        /* Leader Super: Sonic Hurricane (2 stocks, red flash) */
        if ((edge & (KOF_IN_A | KOF_IN_C)) == (KOF_IN_A | KOF_IN_C) &&
            (MOTION(p1, 30, M_QCF2) || charge_in_history(p1, KOF_IN_BACK, 24, KOF_IN_FWD, 45)) &&
            spend_stocks(2)) {
            return 0x7A;
        }

        /* Supers (1 stock, blue flash) */
        /* Somersault Strike: QCF2 + kick or Charge DB/D then U/UF + kick */
        if (kick && (MOTION(p1, 30, M_QCF2) || charge_in_history(p1, KOF_IN_DOWN, 24, KOF_IN_UP, 45)) && spend_stocks(1)) {
            return 0x78;
        }
        /* Somersault Slash: QCF2 + punch */
        if (punch && MOTION(p1, 30, M_QCF2) && spend_stocks(1)) {
            return 0x79;
        }

        /* Specials */
        /* Somersault Kick: Charge Down then Up + kick, or DP + kick, or QCF + kick */
        if (kick && (charge_in_history(p1, KOF_IN_DOWN, 24, KOF_IN_UP, 45) || MOTION(p1, 18, M_DP) || MOTION(p1, 16, M_QCF))) {
            return (edge & KOF_IN_D) ? 0x73 : 0x72;
        }
        /* Sonic Boom: Charge Back then Forward + punch, or QCF + punch */
        if (punch && (charge_in_history(p1, KOF_IN_BACK, 24, KOF_IN_FWD, 45) || MOTION(p1, 16, M_QCF))) {
            return (edge & KOF_IN_C) ? 0x71 : 0x70;
        }

        /* Ground Crouch Normals: states 0x74-0x77 (isolates from airborne short-hop states $4C..$55) */
        if (held & KOF_IN_DOWN) {
            if (edge & KOF_IN_A) return 0x74;
            if (edge & KOF_IN_B) return 0x75;
            if (edge & KOF_IN_C) return 0x76;
            if (edge & KOF_IN_D) return 0x77;
        }
    }

    /* Multi-Shift Tag / CD check: C+D is unhandled here, engine handles tag */
    if ((edge & (KOF_IN_C | KOF_IN_D)) == (KOF_IN_C | KOF_IN_D)) return -1;

    /* Airborne Normals: Universal states $4C, $4F, $52, $55 */
    if (air) {
        if (edge & KOF_IN_A) return 0x4C;
        if (edge & KOF_IN_B) return 0x4F;
        if (edge & KOF_IN_C) return 0x52;
        return 0x55;
    }

    /* Standing Normals: Close vs Far */
    int close = opponent_distance_px(a4) <= GUILE_CLOSE_RANGE_PX;
    if (edge & KOF_IN_A) return close ? 0x41 : 0x40;
    if (edge & KOF_IN_B) return close ? 0x43 : 0x42;
    if (edge & KOF_IN_C) return close ? 0x46 : 0x45;
    return close ? 0x49 : 0x48;
}

/* Native replacement of the per-frame command check $029436 (entered by JSR,
 * A4 = fighter, A1 = command object; returns D7 != 0 and D0 = state when a
 * command matched, and the caller then commits +$140). Other fighters run
 * the original routine untouched. */
static void hook_command_check(void) {
    uint32_t a4 = CPU.a[4], a1 = CPU.a[1];
    if (ng_r16(a4 + KOF_OBJ_FIGHTER_ID) != HUGO_ID) {
        s_orig_command_check();
        return;
    }
    if (ng_r8(a4 + KOF_OBJ_CANCEL_WINDOW_DC) & 0x80u) { kof_return(); return; }
    if (ng_r8(a4 + KOF_OBJ_VULN_FLAGS_DB) & 0x0Bu) {
        ng_w16(a1 + 0x08u, 0xFFFFu);
        ng_w16(a1 + 0x0Au, 0xFFFFu);
        ng_w16(a1 + 0x14u, 0x0000u);
        kof_return();
        return;
    }
    uint32_t saved_a2 = CPU.a[2];
    if (ng_r16(a1 + 0x0Au) != 0xFFFFu) {
        /* Template motion lists are not inherited: let the shared matcher take its no-match path. */
        CPU.a[2] = KOF_SLOT30_CMD_EMPTY_LIST;
        kof_call_68k(KOF_FN_COMMAND_MATCHER);
        if (CPU.d[7] & 0xFFFFu) { CPU.a[2] = saved_a2; kof_return(); return; }
    }
    uint32_t keep[16];
    memcpy(keep, CPU.d, sizeof(CPU.d));
    memcpy(keep + 8, CPU.a, sizeof(CPU.a));
    int state = is_guile() ? guile_command(a4) : hugo_command(a4);
    memcpy(CPU.d, keep, sizeof(CPU.d));
    memcpy(CPU.a, keep + 8, sizeof(CPU.a));
    if (state >= 0) {
        kof_call_with_d0(KOF_FN_SET_WANTED_STATE, (uint16_t)state);
        CPU.d[0] = (CPU.d[0] & 0xFFFF0000u) | ng_r16(a4 + KOF_OBJ_WANTED_STATE);
        CPU.d[7] = 1;
    } else {
        /* Universal records only (walk/idle fallbacks, crouch, C+D blowback). */
        CPU.a[2] = KOF_SLOT30_CMD_MAIN_LIST;
        kof_call_68k(KOF_FN_COMMAND_MATCHER);
    }
    CPU.a[2] = saved_a2;
    kof_return();
}

/* ---- Hugo's special states: entry slot (runs once, on commit) + continuation slot ----
 *
 * Positions are 16.16 with Y = 0 on the ground and +Y up (+$28), velocities +$34/+$38,
 * vertical acceleration +$40. The step scripts' own velocity commands run in the frame
 * epilogue, so a special writes its velocities after the epilogue of its first frame; it
 * only touches the vertical axis when it leaves the ground, keeps gravity while airborne,
 * and never returns to neutral off the ground. */

#define GRAVITY ((int32_t)0xFFFFA000)

static int32_t vel_y(uint32_t a4) { return (int32_t)ng_r32(a4 + KOF_OBJ_VEL_Y); }

static void special_begin(uint32_t a4, uint8_t state, uint16_t action, int32_t vx, int32_t vy) {
    kof_call_68k(KOF_FN_ATTACK_PROLOGUE);
    kof_call_with_d0(KOF_FN_INIT_ACTION, action);
    ng_w32(a4 + KOF_OBJ_HANDLER_PC, KOF_SLOT30_HOOK_CONT(state));
    kof_call_68k(KOF_FN_FRAME_EPILOGUE);
    if (vx) ng_w32(a4 + KOF_OBJ_VEL_X, (uint32_t)vx);
    if (vy) {
        ng_w32(a4 + KOF_OBJ_VEL_Y, (uint32_t)vy);
        ng_w32(a4 + KOF_OBJ_ACC_Y, (uint32_t)GRAVITY);
    }
}

static void start_action(uint32_t a4, uint16_t action, int32_t vx) {
    kof_call_with_d0(KOF_FN_INIT_ACTION, action);
    ng_w32(a4 + KOF_OBJ_VEL_X, (uint32_t)vx);
}

static int step_finished(void) {
    kof_call_68k(KOF_FN_STEP_FINISHED);
    return (CPU.d[0] & 0xFFFFu) != 0;
}

static void stop_motion(uint32_t a4) {
    ng_w32(a4 + KOF_OBJ_VEL_X, 0);
    ng_w32(a4 + KOF_OBJ_VEL_Y, 0);
    ng_w32(a4 + KOF_OBJ_ACC_Y, 0);
}

/* Came down: on or below the ground while falling (or resting). */
static int landed(uint32_t a4) { return pos_y(a4) <= 0 && vel_y(a4) <= 0; }

/* Ends the special: back to neutral on the ground, otherwise fall first. */
static void finish(uint32_t a4) {
    if (pos_y(a4) > 0) {
        if ((int32_t)ng_r32(a4 + KOF_OBJ_ACC_Y) >= 0) ng_w32(a4 + KOF_OBJ_ACC_Y, (uint32_t)GRAVITY);
        return;
    }
    stop_motion(a4);
    kof_call_with_d0(KOF_FN_SET_WANTED_STATE, 0x0000u);
    kof_call_with_d0(KOF_FN_COMMIT_STATE, 0x0000u);
}

static void special_frame_end(void) {
    kof_call_68k(KOF_FN_FRAME_EPILOGUE);
    kof_return();
}

/* $070/$071 Giant Palm Bomber, $072/$073 Monster Lariat: one action, then neutral. */
#define SIMPLE_SPECIAL(st, action, vx)                                                         \
    static void hugo_##st##_entry(void) { special_begin(CPU.a[4], st, action, vx, 0); kof_return(); } \
    static void hugo_##st##_cont(void) {                                                       \
        kof_call_68k(KOF_FN_ATTACK_PROLOGUE);                                                  \
        if (step_finished()) finish(CPU.a[4]);                                                 \
        special_frame_end();                                                                   \
    }
SIMPLE_SPECIAL(0x70, 0x00A0u, 0x00018000)
SIMPLE_SPECIAL(0x71, 0x00A1u, 0x00028000)
SIMPLE_SPECIAL(0x72, 0x00A2u, 0x00048000)
SIMPLE_SPECIAL(0x73, 0x00A3u, 0x00060000)

static uint32_t opponent(void) {
    uint32_t a3 = CPU.a[3];
    kof_call_68k(KOF_FN_LOAD_OPPONENT);
    uint32_t opp = CPU.a[3];
    CPU.a[3] = a3;
    return opp;
}

/* Moonsault Press ($074/$075): grab check on the first frame, leap, slam on landing. */
static void moonsault_entry(uint8_t st) {
    uint32_t a4 = CPU.a[4], opp = opponent();
    int grabbed = 0;
    if (opp != 0xFFFFFFFFu) {
        int32_t dx = ((int32_t)ng_r32(opp + KOF_OBJ_POS_X) - (int32_t)ng_r32(a4 + KOF_OBJ_POS_X)) >> 16;
        if (!(ng_r8(a4 + KOF_OBJ_FACING_FLAGS) & 2u)) dx = -dx;
        grabbed = dx >= -10 && dx <= 56 && pos_y(opp) <= 0x00040000;
    }
    if (grabbed) special_begin(a4, st, 0x00A5u, 0x00010000, 0x00068000);
    else special_begin(a4, st, 0x00A4u, 0, 0);
    kof_return();
}

static void moonsault_cont(int heavy) {
    uint32_t a4 = CPU.a[4];
    kof_call_68k(KOF_FN_ATTACK_PROLOGUE);
    if (ng_r16(a4 + KOF_OBJ_ACTION) == 0x00A5u) {
        if (landed(a4)) {
            start_action(a4, 0x00A6u, 0);
            stop_motion(a4);
            /* Prototype damage only: the opponent gets no thrown reaction yet (follow-up). */
            uint32_t opp = opponent();
            if (opp != 0xFFFFFFFFu) {
                uint32_t vitals = is_p1_object(opp) ? KOF_PVC_P1_MEMBER_BASE : KOF_PVC_P2_MEMBER_BASE;
                int16_t hp = (int16_t)ng_r16(vitals + KOF_PVC_MEM_HP), dmg = heavy ? 42 : 36;
                ng_w16(vitals + KOF_PVC_MEM_HP, (uint16_t)(hp > dmg ? hp - dmg : 1));
            }
        }
    } else if (step_finished()) {
        finish(a4);
    }
    special_frame_end();
}
static void hugo_0x74_entry(void) { moonsault_entry(0x74); }
static void hugo_0x75_entry(void) { moonsault_entry(0x75); }
static void hugo_0x74_cont(void) { moonsault_cont(0); }
static void hugo_0x75_cont(void) { moonsault_cont(1); }

/* Shootdown Backbreaker ($076/$077): leap, land, recover. */
static void shootdown_cont(void) {
    uint32_t a4 = CPU.a[4];
    kof_call_68k(KOF_FN_ATTACK_PROLOGUE);
    if (ng_r16(a4 + KOF_OBJ_ACTION) == 0x00A7u) {
        if (landed(a4)) {
            start_action(a4, 0x00A8u, 0);
            stop_motion(a4);
        }
    } else if (step_finished()) {
        finish(a4);
    }
    special_frame_end();
}
static void hugo_0x76_entry(void) { special_begin(CPU.a[4], 0x76, 0x00A7u, 0x0001C000, 0x0005C000); kof_return(); }
static void hugo_0x77_entry(void) { special_begin(CPU.a[4], 0x77, 0x00A7u, 0x00028000, 0x00074000); kof_return(); }
static void hugo_0x76_cont(void) { shootdown_cont(); }
static void hugo_0x77_cont(void) { shootdown_cont(); }

/* Meat Squasher ($078/$079): run until wall contact or the run ends, slam, recover. */
static void squasher_cont(void) {
    uint32_t a4 = CPU.a[4];
    kof_call_68k(KOF_FN_ATTACK_PROLOGUE);
    if (ng_r16(a4 + KOF_OBJ_ACTION) == 0x00A9u) {
        if ((ng_r8(a4 + KOF_OBJ_PHYS_CONTACT_FLAGS) & 0x20u) || step_finished()) start_action(a4, 0x00AAu, 0);
    } else if (step_finished()) {
        finish(a4);
    }
    special_frame_end();
}
static void hugo_0x78_entry(void) { special_begin(CPU.a[4], 0x78, 0x00A9u, 0x0005C000, 0); kof_return(); }
static void hugo_0x79_entry(void) { special_begin(CPU.a[4], 0x79, 0x00A9u, 0x00078000, 0); kof_return(); }
static void hugo_0x78_cont(void) { squasher_cont(); }
static void hugo_0x79_cont(void) { squasher_cont(); }

/* Hammer Frenzy ($07A): punch flurry, then finisher. The stock is spent by the command check. */
static void hugo_0x7A_entry(void) {
    spawn_super_flash(CPU.a[4], 0);
    special_begin(CPU.a[4], 0x7A, 0x00ABu, 0x00030000, 0);
    kof_return();
}
static void hugo_0x7A_cont(void) {
    uint32_t a4 = CPU.a[4];
    kof_call_68k(KOF_FN_ATTACK_PROLOGUE);
    if (step_finished()) {
        if (ng_r16(a4 + KOF_OBJ_ACTION) == 0x00ABu) start_action(a4, 0x00ACu, 0);
        else finish(a4);
    }
    special_frame_end();
}

/* Megaton Press ($07B): body press arc, recover on landing. */
static void hugo_0x7B_entry(void) {
    spawn_super_flash(CPU.a[4], 0);
    special_begin(CPU.a[4], 0x7B, 0x00ADu, 0x00038000, 0x00088000);
    kof_return();
}
static void hugo_0x7B_cont(void) {
    uint32_t a4 = CPU.a[4];
    kof_call_68k(KOF_FN_ATTACK_PROLOGUE);
    if (landed(a4)) stop_motion(a4);
    if (step_finished()) finish(a4);
    special_frame_end();
}

/* Hammer Mountain ($07C): Leader Super (one action, then neutral) */
static void hugo_0x7C_entry(void) {
    spawn_super_flash(CPU.a[4], 1);
    special_begin(CPU.a[4], 0x7C, 0x00AEu, 0x00078000, 0);
    kof_return();
}
static void hugo_0x7C_cont(void) {
    kof_call_68k(KOF_FN_ATTACK_PROLOGUE);
    if (step_finished()) finish(CPU.a[4]);
    special_frame_end();
}

/* ---- Guile's state handlers ---- */

/* Sonic Boom ($070 Light A, $071 Heavy C): projectile toss */
static void guile_boom_cont(void) {
    kof_call_68k(KOF_FN_ATTACK_PROLOGUE);
    if (step_finished()) finish(CPU.a[4]);
    special_frame_end();
}
static void guile_0x70_entry(void) { special_begin(CPU.a[4], 0x70, 0x00A0u, 0, 0); kof_return(); }
static void guile_0x71_entry(void) { special_begin(CPU.a[4], 0x71, 0x00A1u, 0, 0); kof_return(); }
static void guile_0x70_cont(void)  { guile_boom_cont(); }
static void guile_0x71_cont(void)  { guile_boom_cont(); }

/* Somersault Kick ($072 Light B, $073 Heavy D): rising flash kick, landing recovery */
static void guile_somersault_cont(uint16_t land_action) {
    uint32_t a4 = CPU.a[4];
    kof_call_68k(KOF_FN_ATTACK_PROLOGUE);
    uint16_t act = ng_r16(a4 + KOF_OBJ_ACTION);
    if (act == 0x00A7u || act == 0x00A9u) {
        if (landed(a4)) {
            start_action(a4, land_action, 0);
            stop_motion(a4);
        }
    } else if (step_finished()) {
        finish(a4);
    }
    special_frame_end();
}
static void guile_0x72_entry(void) { special_begin(CPU.a[4], 0x72, 0x00A7u, 0x00010000, 0x00068000); kof_return(); }
static void guile_0x73_entry(void) { special_begin(CPU.a[4], 0x73, 0x00A9u, 0x00018000, 0x00080000); kof_return(); }
static void guile_0x72_cont(void)  { guile_somersault_cont(0x00A8u); }
static void guile_0x73_cont(void)  { guile_somersault_cont(0x00AAu); }

/* Ground Crouch Normals ($074 Crouch A, $075 Crouch B, $076 Crouch C, $077 Crouch D)
 * Dispatched to dedicated C states to isolate from airborne short-hop states $4C..$55.
 * On completion: returns to State 5 (Crouch Idle) if Down is held, else State 0 (Standing Idle). */
static void guile_crouch_entry(uint8_t st, uint16_t action) {
    special_begin(CPU.a[4], st, action, 0, 0);
    kof_return();
}
static void guile_crouch_cont(void) {
    uint32_t a4 = CPU.a[4];
    kof_call_68k(KOF_FN_ATTACK_PROLOGUE);
    if (step_finished()) {
        int p1 = is_p1_object(a4);
        uint32_t desc = p1 ? KOF_WRAM_P1_INPUT_DESC : KOF_WRAM_P2_INPUT_DESC;
        uint8_t held = ng_r8(desc + KOF_INPUT_DESC_HELD);
        uint16_t return_state = (held & KOF_IN_DOWN) ? 0x0005u : 0x0000u;
        stop_motion(a4);
        kof_call_with_d0(KOF_FN_SET_WANTED_STATE, return_state);
        kof_call_with_d0(KOF_FN_COMMIT_STATE, return_state);
    }
    special_frame_end();
}
static void guile_0x74_entry(void) { guile_crouch_entry(0x74, 0x0074u); }
static void guile_0x75_entry(void) { guile_crouch_entry(0x75, 0x0075u); }
static void guile_0x76_entry(void) { guile_crouch_entry(0x76, 0x0076u); }
static void guile_0x77_entry(void) { guile_crouch_entry(0x77, 0x0077u); }
static void guile_0x74_cont(void)  { guile_crouch_cont(); }
static void guile_0x75_cont(void)  { guile_crouch_cont(); }
static void guile_0x76_cont(void)  { guile_crouch_cont(); }
static void guile_0x77_cont(void)  { guile_crouch_cont(); }

/* Somersault Strike ($078): Super (1 stock, blue flash), rising somersault barrage */
static void guile_0x78_entry(void) {
    spawn_super_flash(CPU.a[4], 0);
    special_begin(CPU.a[4], 0x78, 0x00ABu, 0x00018000, 0x00078000);
    kof_return();
}
static void guile_0x78_cont(void) {
    uint32_t a4 = CPU.a[4];
    kof_call_68k(KOF_FN_ATTACK_PROLOGUE);
    if (ng_r16(a4 + KOF_OBJ_ACTION) == 0x00ABu) {
        if (landed(a4)) {
            start_action(a4, 0x00ACu, 0);
            stop_motion(a4);
        }
    } else if (step_finished()) {
        finish(a4);
    }
    special_frame_end();
}

/* Somersault Slash ($079): Super (1 stock, blue flash) */
static void guile_0x79_entry(void) {
    spawn_super_flash(CPU.a[4], 0);
    special_begin(CPU.a[4], 0x79, 0x00B1u, 0, 0);
    kof_return();
}
static void guile_0x79_cont(void) {
    kof_call_68k(KOF_FN_ATTACK_PROLOGUE);
    if (step_finished()) finish(CPU.a[4]);
    special_frame_end();
}

/* Sonic Hurricane ($07A): Leader Super (2 stocks, red flash) */
static void guile_0x7A_entry(void) {
    spawn_super_flash(CPU.a[4], 1);
    special_begin(CPU.a[4], 0x7A, 0x00B0u, 0, 0);
    kof_return();
}
static void guile_0x7A_cont(void) {
    kof_call_68k(KOF_FN_ATTACK_PROLOGUE);
    if (step_finished()) finish(CPU.a[4]);
    special_frame_end();
}

/* Combined dispatchers: route to Guile or Hugo based on candidate tag */
#define DISPATCH_HOOK(st) \
    static void hook_##st##_entry(void) { if (is_guile()) guile_##st##_entry(); else hugo_##st##_entry(); } \
    static void hook_##st##_cont(void)  { if (is_guile()) guile_##st##_cont();  else hugo_##st##_cont(); }

DISPATCH_HOOK(0x70)
DISPATCH_HOOK(0x71)
DISPATCH_HOOK(0x72)
DISPATCH_HOOK(0x73)
DISPATCH_HOOK(0x74)
DISPATCH_HOOK(0x75)
DISPATCH_HOOK(0x76)
DISPATCH_HOOK(0x77)
DISPATCH_HOOK(0x78)
DISPATCH_HOOK(0x79)
DISPATCH_HOOK(0x7A)

static void hook_0x7B_entry(void) { hugo_0x7B_entry(); }
static void hook_0x7B_cont(void)  { hugo_0x7B_cont(); }
static void hook_0x7C_entry(void) { hugo_0x7C_entry(); }
static void hook_0x7C_cont(void)  { hugo_0x7C_cont(); }

void kof2003_register_native_hooks(ng_func_t *s_tab_fixed) {
    static const struct { uint8_t state; ng_func_t entry, cont; } specials[] = {
        {0x70, hook_0x70_entry, hook_0x70_cont}, {0x71, hook_0x71_entry, hook_0x71_cont},
        {0x72, hook_0x72_entry, hook_0x72_cont}, {0x73, hook_0x73_entry, hook_0x73_cont},
        {0x74, hook_0x74_entry, hook_0x74_cont}, {0x75, hook_0x75_entry, hook_0x75_cont},
        {0x76, hook_0x76_entry, hook_0x76_cont}, {0x77, hook_0x77_entry, hook_0x77_cont},
        {0x78, hook_0x78_entry, hook_0x78_cont}, {0x79, hook_0x79_entry, hook_0x79_cont},
        {0x7A, hook_0x7A_entry, hook_0x7A_cont}, {0x7B, hook_0x7B_entry, hook_0x7B_cont},
        {0x7C, hook_0x7C_entry, hook_0x7C_cont},
    };
    s_tab = s_tab_fixed;
    if (!s_tab) return;
    for (size_t i = 0; i < sizeof(specials) / sizeof(specials[0]); i++) {
        s_tab[KOF_SLOT30_HOOK_STATE(specials[i].state) >> 1] = specials[i].entry;
        s_tab[KOF_SLOT30_HOOK_CONT(specials[i].state) >> 1] = specials[i].cont;
    }
    s_orig_command_check = s_tab[KOF_ENGINE_COMMAND_CHECK >> 1];
    if (s_orig_command_check) s_tab[KOF_ENGINE_COMMAND_CHECK >> 1] = hook_command_check;
    else fprintf(stderr, "[kof2003-hooks] no native entry at $%06X: slot $30 commands are not hooked\n",
                 KOF_ENGINE_COMMAND_CHECK);
}
