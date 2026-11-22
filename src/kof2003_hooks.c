/*
 * kof2003_hooks.c — Native C Dispatch Hooks implementation for Hugo & Slot $30
 *
 * Implements ADR 0004: Character-specific gameplay logic for imported fighters
 * runs as clean C code with typed Work RAM and NEO-PVC accessors, tail-calling
 * KOF 2003's shared 68000 engine subroutines.
 *
 * Zero ROM data, zero copyright material.
 */

#include "kof2003_hooks.h"
#include <neogeorecomp/bus.h>
#include <neogeorecomp/cpu.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static ng_func_t *s_tab = NULL;

static inline void call_68k(uint32_t addr) {
    if (s_tab) {
        ng_func_t fn = s_tab[(addr & 0xFFFFFE) >> 1];
        if (fn) fn();
    }
}

int kof2003_is_native_hook_pc(uint32_t pc) {
    return (pc >= KOF_SLOT30_HOOK_BASE_ROM && pc < 0x055400u);
}

/* Helper to get normalized input history (t frames ago, 0 = newest) */
static uint8_t get_input_history(int is_p1, int t) {
    uint32_t ring_base = is_p1 ? KOF_WRAM_P1_INPUT_RING : KOF_WRAM_P2_INPUT_RING;
    uint16_t head = ng_r16(ring_base);
    int idx = (head - t) & 63;
    return ng_r8(ring_base + 2 + idx);
}

/* Check motion inputs */
static int check_motion_qcf(int is_p1, int window) {
    /* DOWN -> DOWN_FWD -> FWD */
    int step = 0;
    for (int t = 0; t < window; t++) {
        uint8_t in = get_input_history(is_p1, t);
        if (step == 0 && (in & KOF_IN_FWD)) step = 1;
        else if (step == 1 && (in & (KOF_IN_DOWN | KOF_IN_FWD)) == (KOF_IN_DOWN | KOF_IN_FWD)) step = 2;
        else if (step == 2 && (in & KOF_IN_DOWN)) return 1;
    }
    return 0;
}

static int check_motion_qcb(int is_p1, int window) {
    /* DOWN -> DOWN_BACK -> BACK */
    int step = 0;
    for (int t = 0; t < window; t++) {
        uint8_t in = get_input_history(is_p1, t);
        if (step == 0 && (in & KOF_IN_BACK)) step = 1;
        else if (step == 1 && (in & (KOF_IN_DOWN | KOF_IN_BACK)) == (KOF_IN_DOWN | KOF_IN_BACK)) step = 2;
        else if (step == 2 && (in & KOF_IN_DOWN)) return 1;
    }
    return 0;
}

static int check_motion_hcb(int is_p1, int window) {
    /* FWD -> DOWN -> BACK */
    int step = 0;
    for (int t = 0; t < window; t++) {
        uint8_t in = get_input_history(is_p1, t);
        if (step == 0 && (in & KOF_IN_BACK)) step = 1;
        else if (step == 1 && (in & KOF_IN_DOWN)) step = 2;
        else if (step == 2 && (in & KOF_IN_FWD)) return 1;
    }
    return 0;
}

static int check_motion_dp(int is_p1, int window) {
    /* FWD -> DOWN -> DOWN_FWD */
    int step = 0;
    for (int t = 0; t < window; t++) {
        uint8_t in = get_input_history(is_p1, t);
        if (step == 0 && (in & (KOF_IN_DOWN | KOF_IN_FWD)) == (KOF_IN_DOWN | KOF_IN_FWD)) step = 1;
        else if (step == 1 && (in & KOF_IN_DOWN)) step = 2;
        else if (step == 2 && (in & KOF_IN_FWD)) return 1;
    }
    return 0;
}

static int check_motion_double_qcf(int is_p1, int window) {
    int count = 0;
    int step = 0;
    for (int t = 0; t < window; t++) {
        uint8_t in = get_input_history(is_p1, t);
        if (step == 0 && (in & KOF_IN_FWD)) step = 1;
        else if (step == 1 && (in & KOF_IN_DOWN)) {
            count++;
            if (count >= 2) return 1;
            step = 0;
        }
    }
    return 0;
}

/* Hugo Special Move State Handlers */

/* State $070 / $071 — Giant Palm Bomber (Light A / Heavy C) */
static void hook_hugo_state_gpb(int is_heavy) {
    uint32_t a4 = CPU.a[4];
    uint16_t action = ng_r16(a4 + KOF_OBJ_ACTION);
    uint16_t target_action = is_heavy ? 0x00A1u : 0x00A0u;

    if (action != target_action) {
        CPU.d[0] = target_action;
        call_68k(0x0272FCu); /* init_action_step_script */
        ng_w32(a4 + KOF_OBJ_VEL_X, is_heavy ? 0x00028000u : 0x00018000u);
    }

    call_68k(0x026F50u); /* shared_frame_epilogue */

    call_68k(0x0106D8u); /* is_step_script_finished */
    if ((int16_t)(CPU.d[0] & 0xFFFF) == -1) {
        /* Transition back to Idle $000 */
        CPU.d[0] = 0x0000u;
        call_68k(0x02732Au);
        call_68k(0x026A3Cu);
    }
}

static void hook_hugo_state_070(void) { hook_hugo_state_gpb(0); }
static void hook_hugo_state_071(void) { hook_hugo_state_gpb(1); }

/* State $072 / $073 — Monster Lariat (Light B / Heavy D) */
static void hook_hugo_state_lariat(int is_heavy) {
    uint32_t a4 = CPU.a[4];
    uint16_t action = ng_r16(a4 + KOF_OBJ_ACTION);
    uint16_t target_action = is_heavy ? 0x00A3u : 0x00A2u;

    if (action != target_action) {
        CPU.d[0] = target_action;
        call_68k(0x0272FCu);
        ng_w32(a4 + KOF_OBJ_VEL_X, is_heavy ? 0x00060000u : 0x00048000u);
    }

    call_68k(0x026F50u);

    call_68k(0x0106D8u);
    if ((int16_t)(CPU.d[0] & 0xFFFF) == -1) {
        CPU.d[0] = 0x0000u;
        call_68k(0x02732Au);
        call_68k(0x026A3Cu);
    }
}

static void hook_hugo_state_072(void) { hook_hugo_state_lariat(0); }
static void hook_hugo_state_073(void) { hook_hugo_state_lariat(1); }

/* State $074 / $075 — Moonsault Press (Light A / Heavy C) */
static void hook_hugo_state_moonsault(int is_heavy) {
    uint32_t a4 = CPU.a[4];
    uint16_t action = ng_r16(a4 + KOF_OBJ_ACTION);

    if (action < 0x00A4u || action > 0x00A6u) {
        /* Grab attempt on frame 0 */
        call_68k(0x027420u); /* A3 = opponent */
        uint32_t a3 = CPU.a[3];

        int32_t my_x = (int32_t)ng_r32(a4 + KOF_OBJ_POS_X);
        int32_t opp_x = (int32_t)ng_r32(a3 + KOF_OBJ_POS_X);
        int32_t opp_y = (int32_t)ng_r32(a3 + KOF_OBJ_POS_Y);
        int32_t dx = (opp_x - my_x) >> 16;
        if (!(ng_r8(a4 + KOF_OBJ_FACING_FLAGS) & 2)) dx = -dx;

        if (dx >= -10 && dx <= 56 && opp_y <= 0x00040000) {
            /* Grab Success: leap into air */
            CPU.d[0] = 0x00A5u;
            call_68k(0x0272FCu);
            ng_w32(a4 + KOF_OBJ_VEL_Y, 0x00068000u);
            ng_w32(a4 + KOF_OBJ_ACC_Y, 0xFFFFA000u); /* gravity */
            ng_w32(a4 + KOF_OBJ_VEL_X, 0x00010000u);
            /* Put opponent into reaction state */
            ng_w16(a3 + KOF_OBJ_STATE, 0x01A0u);
        } else {
            /* Whiff */
            CPU.d[0] = 0x00A4u;
            call_68k(0x0272FCu);
        }
    } else if (action == 0x00A5u) {
        /* In air: check landing */
        int32_t y = (int32_t)ng_r32(a4 + KOF_OBJ_POS_Y);
        int32_t vy = (int32_t)ng_r32(a4 + KOF_OBJ_VEL_Y);
        if (y <= 0 && vy <= 0) {
            /* Slam landing! */
            CPU.d[0] = 0x00A6u;
            call_68k(0x0272FCu);
            ng_w32(a4 + KOF_OBJ_VEL_X, 0);
            ng_w32(a4 + KOF_OBJ_VEL_Y, 0);
            ng_w32(a4 + KOF_OBJ_ACC_Y, 0);

            /* Deal throw damage to opponent vitals */
            call_68k(0x027420u);
            uint32_t a3 = CPU.a[3];
            int is_opp_p1 = (ng_r16(a3 + KOF_OBJ_TEAM_FLAGS) & 5) != 0;
            uint32_t opp_vitals = is_opp_p1 ? KOF_PVC_P1_MEMBER_BASE : KOF_PVC_P2_MEMBER_BASE;
            int16_t cur_hp = (int16_t)ng_r16(opp_vitals + KOF_PVC_MEM_HP);
            int16_t dmg = is_heavy ? 42 : 36;
            if (cur_hp > dmg) ng_w16(opp_vitals + KOF_PVC_MEM_HP, cur_hp - dmg);
            else ng_w16(opp_vitals + KOF_PVC_MEM_HP, 1);
        }
    }

    call_68k(0x026F50u);

    call_68k(0x0106D8u);
    if ((int16_t)(CPU.d[0] & 0xFFFF) == -1 && (action == 0x00A4u || action == 0x00A6u)) {
        CPU.d[0] = 0x0000u;
        call_68k(0x02732Au);
        call_68k(0x026A3Cu);
    }
}

static void hook_hugo_state_074(void) { hook_hugo_state_moonsault(0); }
static void hook_hugo_state_075(void) { hook_hugo_state_moonsault(1); }

/* State $076 / $077 — Shootdown Backbreaker (Light B / Heavy D) */
static void hook_hugo_state_shootdown(int is_heavy) {
    uint32_t a4 = CPU.a[4];
    uint16_t action = ng_r16(a4 + KOF_OBJ_ACTION);

    if (action != 0x00A7u && action != 0x00A8u) {
        CPU.d[0] = 0x00A7u;
        call_68k(0x0272FCu);
        ng_w32(a4 + KOF_OBJ_VEL_Y, is_heavy ? 0x00074000u : 0x0005C000u);
        ng_w32(a4 + KOF_OBJ_VEL_X, is_heavy ? 0x00028000u : 0x0001C000u);
        ng_w32(a4 + KOF_OBJ_ACC_Y, 0xFFFFA000u);
    } else if (action == 0x00A7u) {
        int32_t y = (int32_t)ng_r32(a4 + KOF_OBJ_POS_Y);
        int32_t vy = (int32_t)ng_r32(a4 + KOF_OBJ_VEL_Y);
        if (y <= 0 && vy <= 0) {
            CPU.d[0] = 0x00A8u;
            call_68k(0x0272FCu);
            ng_w32(a4 + KOF_OBJ_VEL_X, 0);
            ng_w32(a4 + KOF_OBJ_VEL_Y, 0);
            ng_w32(a4 + KOF_OBJ_ACC_Y, 0);
        }
    }

    call_68k(0x026F50u);

    call_68k(0x0106D8u);
    if ((int16_t)(CPU.d[0] & 0xFFFF) == -1 && action == 0x00A8u) {
        CPU.d[0] = 0x0000u;
        call_68k(0x02732Au);
        call_68k(0x026A3Cu);
    }
}

static void hook_hugo_state_076(void) { hook_hugo_state_shootdown(0); }
static void hook_hugo_state_077(void) { hook_hugo_state_shootdown(1); }

/* State $078 / $079 — Meat Squasher (Light B / Heavy D) */
static void hook_hugo_state_squasher(int is_heavy) {
    uint32_t a4 = CPU.a[4];
    uint16_t action = ng_r16(a4 + KOF_OBJ_ACTION);

    if (action != 0x00A9u && action != 0x00AAu) {
        CPU.d[0] = 0x00A9u;
        call_68k(0x0272FCu);
        ng_w32(a4 + KOF_OBJ_VEL_X, is_heavy ? 0x00078000u : 0x0005C000u);
    } else if (action == 0x00A9u) {
        /* Check wall or opponent contact */
        uint8_t phys = ng_r8(a4 + KOF_OBJ_PHYS_CONTACT_FLAGS);
        if (phys & 0x20u) { /* Wall contact */
            CPU.d[0] = 0x00AAu;
            call_68k(0x0272FCu);
            ng_w32(a4 + KOF_OBJ_VEL_X, 0);
        }
    }

    call_68k(0x026F50u);

    call_68k(0x0106D8u);
    if ((int16_t)(CPU.d[0] & 0xFFFF) == -1 && action == 0x00AAu) {
        CPU.d[0] = 0x0000u;
        call_68k(0x02732Au);
        call_68k(0x026A3Cu);
    }
}

static void hook_hugo_state_078(void) { hook_hugo_state_squasher(0); }
static void hook_hugo_state_079(void) { hook_hugo_state_squasher(1); }

/* State $07A — Hammer Frenzy (Super ↓↘→↓↘→ + P) */
static void hook_hugo_state_07A(void) {
    uint32_t a4 = CPU.a[4];
    uint16_t action = ng_r16(a4 + KOF_OBJ_ACTION);

    if (action != 0x00ABu && action != 0x00ACu) {
        CPU.d[0] = 1;
        call_68k(0x028506u); /* spend 1 power stock */
        CPU.d[0] = 0x00ABu;
        call_68k(0x0272FCu);
        ng_w32(a4 + KOF_OBJ_VEL_X, 0x00030000u);
    }

    call_68k(0x026F50u);

    call_68k(0x0106D8u);
    if ((int16_t)(CPU.d[0] & 0xFFFF) == -1) {
        if (action == 0x00ABu) {
            CPU.d[0] = 0x00ACu;
            call_68k(0x0272FCu);
        } else {
            CPU.d[0] = 0x0000u;
            call_68k(0x02732Au);
            call_68k(0x026A3Cu);
        }
    }
}

/* State $07B — Megaton Press (Super ↓↘→↓↘→ + K) */
static void hook_hugo_state_07B(void) {
    uint32_t a4 = CPU.a[4];
    uint16_t action = ng_r16(a4 + KOF_OBJ_ACTION);

    if (action != 0x00ADu) {
        CPU.d[0] = 1;
        call_68k(0x028506u);
        CPU.d[0] = 0x00ADu;
        call_68k(0x0272FCu);
        ng_w32(a4 + KOF_OBJ_VEL_Y, 0x00088000u);
        ng_w32(a4 + KOF_OBJ_VEL_X, 0x00038000u);
        ng_w32(a4 + KOF_OBJ_ACC_Y, 0xFFFFA000u);
    }

    call_68k(0x026F50u);

    call_68k(0x0106D8u);
    if ((int16_t)(CPU.d[0] & 0xFFFF) == -1) {
        CPU.d[0] = 0x0000u;
        call_68k(0x02732Au);
        call_68k(0x026A3Cu);
    }
}

/* State $07C — Hammer Mountain (Exceed ↓↘→↓↘→ + BD) */
static void hook_hugo_state_07C(void) {
    uint32_t a4 = CPU.a[4];
    uint16_t action = ng_r16(a4 + KOF_OBJ_ACTION);

    if (action != 0x00AEu) {
        CPU.d[0] = 0x00AEu;
        call_68k(0x0272FCu);
        ng_w32(a4 + KOF_OBJ_VEL_X, 0x00078000u);
    }

    call_68k(0x026F50u);

    call_68k(0x0106D8u);
    if ((int16_t)(CPU.d[0] & 0xFFFF) == -1) {
        CPU.d[0] = 0x0000u;
        call_68k(0x02732Au);
        call_68k(0x026A3Cu);
    }
}

/* Command Evaluator on Idle / Ground Movement */
static int evaluate_hugo_commands(void) {
    uint32_t a4 = CPU.a[4];
    int is_p1 = (ng_r16(a4 + KOF_OBJ_TEAM_FLAGS) & 5) != 0;
    uint32_t inp_desc = is_p1 ? KOF_WRAM_P1_INPUT_DESC : KOF_WRAM_P2_INPUT_DESC;
    uint8_t edge = ng_r8(inp_desc + 5);

    if (!edge) return 0;

    /* 1. Exceed: Double QCF + BD */
    if ((edge & (KOF_IN_B | KOF_IN_D)) == (KOF_IN_B | KOF_IN_D) && check_motion_double_qcf(is_p1, 28)) {
        CPU.d[0] = 0x007Cu;
        call_68k(0x02732Au);
        call_68k(0x026A3Cu);
        hook_hugo_state_07C();
        return 1;
    }

    /* 2. Super: Double QCF + P */
    if ((edge & (KOF_IN_A | KOF_IN_C)) && check_motion_double_qcf(is_p1, 28)) {
        CPU.d[0] = 0x007Au;
        call_68k(0x02732Au);
        call_68k(0x026A3Cu);
        hook_hugo_state_07A();
        return 1;
    }

    /* 3. Super: Double QCF + K */
    if ((edge & (KOF_IN_B | KOF_IN_D)) && check_motion_double_qcf(is_p1, 28)) {
        CPU.d[0] = 0x007Bu;
        call_68k(0x02732Au);
        call_68k(0x026A3Cu);
        hook_hugo_state_07B();
        return 1;
    }

    /* 4. Moonsault Press: HCB + P */
    if ((edge & (KOF_IN_A | KOF_IN_C)) && check_motion_hcb(is_p1, 22)) {
        uint16_t st = (edge & KOF_IN_C) ? 0x0075u : 0x0074u;
        CPU.d[0] = st;
        call_68k(0x02732Au);
        call_68k(0x026A3Cu);
        if (st == 0x0075u) hook_hugo_state_075(); else hook_hugo_state_074();
        return 1;
    }

    /* 5. Shootdown Backbreaker: DP + K */
    if ((edge & (KOF_IN_B | KOF_IN_D)) && check_motion_dp(is_p1, 18)) {
        uint16_t st = (edge & KOF_IN_D) ? 0x0077u : 0x0076u;
        CPU.d[0] = st;
        call_68k(0x02732Au);
        call_68k(0x026A3Cu);
        if (st == 0x0077u) hook_hugo_state_077(); else hook_hugo_state_076();
        return 1;
    }

    /* 6. Meat Squasher: HCB + K */
    if ((edge & (KOF_IN_B | KOF_IN_D)) && check_motion_hcb(is_p1, 22)) {
        uint16_t st = (edge & KOF_IN_D) ? 0x0079u : 0x0078u;
        CPU.d[0] = st;
        call_68k(0x02732Au);
        call_68k(0x026A3Cu);
        if (st == 0x0079u) hook_hugo_state_079(); else hook_hugo_state_078();
        return 1;
    }

    /* 7. Monster Lariat: QCF + K */
    if ((edge & (KOF_IN_B | KOF_IN_D)) && check_motion_qcf(is_p1, 16)) {
        uint16_t st = (edge & KOF_IN_D) ? 0x0073u : 0x0072u;
        CPU.d[0] = st;
        call_68k(0x02732Au);
        call_68k(0x026A3Cu);
        if (st == 0x0073u) hook_hugo_state_073(); else hook_hugo_state_072();
        return 1;
    }

    /* 8. Giant Palm Bomber: QCB + P */
    if ((edge & (KOF_IN_A | KOF_IN_C)) && check_motion_qcb(is_p1, 16)) {
        uint16_t st = (edge & KOF_IN_C) ? 0x0071u : 0x0070u;
        CPU.d[0] = st;
        call_68k(0x02732Au);
        call_68k(0x026A3Cu);
        if (st == 0x0071u) hook_hugo_state_071(); else hook_hugo_state_070();
        return 1;
    }

    return 0;
}

/* Universal State Wrappers that check command inputs before calling engine */
static void hook_hugo_state_000(void) {
    if (!evaluate_hugo_commands()) call_68k(0x02580Au);
}

static void hook_hugo_state_001(void) {
    if (!evaluate_hugo_commands()) call_68k(0x02589Cu);
}

static void hook_hugo_state_002(void) {
    if (!evaluate_hugo_commands()) call_68k(0x0258AAu);
}

static void hook_hugo_state_005(void) {
    if (!evaluate_hugo_commands()) call_68k(0x025A60u);
}

void kof2003_register_native_hooks(ng_func_t *s_tab_fixed) {
    s_tab = s_tab_fixed;
    if (!s_tab) return;

    /* Register Hugo Special Moves ($070..$07C) */
    s_tab[KOF_SLOT30_HOOK_STATE(0x70) >> 1] = hook_hugo_state_070;
    s_tab[KOF_SLOT30_HOOK_STATE(0x71) >> 1] = hook_hugo_state_071;
    s_tab[KOF_SLOT30_HOOK_STATE(0x72) >> 1] = hook_hugo_state_072;
    s_tab[KOF_SLOT30_HOOK_STATE(0x73) >> 1] = hook_hugo_state_073;
    s_tab[KOF_SLOT30_HOOK_STATE(0x74) >> 1] = hook_hugo_state_074;
    s_tab[KOF_SLOT30_HOOK_STATE(0x75) >> 1] = hook_hugo_state_075;
    s_tab[KOF_SLOT30_HOOK_STATE(0x76) >> 1] = hook_hugo_state_076;
    s_tab[KOF_SLOT30_HOOK_STATE(0x77) >> 1] = hook_hugo_state_077;
    s_tab[KOF_SLOT30_HOOK_STATE(0x78) >> 1] = hook_hugo_state_078;
    s_tab[KOF_SLOT30_HOOK_STATE(0x79) >> 1] = hook_hugo_state_079;
    s_tab[KOF_SLOT30_HOOK_STATE(0x7A) >> 1] = hook_hugo_state_07A;
    s_tab[KOF_SLOT30_HOOK_STATE(0x7B) >> 1] = hook_hugo_state_07B;
    s_tab[KOF_SLOT30_HOOK_STATE(0x7C) >> 1] = hook_hugo_state_07C;

    /* Register Universal State Command Overrides ($000, $001, $002, $005) */
    s_tab[(0x055320u) >> 1] = hook_hugo_state_000;
    s_tab[(0x055322u) >> 1] = hook_hugo_state_001;
    s_tab[(0x055324u) >> 1] = hook_hugo_state_002;
    s_tab[(0x05532Au) >> 1] = hook_hugo_state_005;
}
