/*
 * kof2003_hooks.h — Native C Dispatch Hooks interface for KOF 2003
 *
 * Implements ADR 0004: Character-specific logic runs as Native C Dispatch
 * Hooks registered in s_tab_fixed for synthetic 68000 PCs ($055200..$0553FE),
 * with access to typed Work RAM and shared 68000 engine helpers.
 *
 * Zero ROM data, zero copyright material.
 */

#ifndef KOF2003_HOOKS_H
#define KOF2003_HOOKS_H

#include <stdint.h>
#include <neogeorecomp/recomp.h>
#include "kof2003_ram.h"

/* Fixed-ROM Synthetic Hook Allocation for Imported Slot $30 ($055200..$0553FE) */
#define KOF_SLOT30_STATE_TABLE_ROM  0x054600u /* 721 * 4B = 2,884B ($054600..$055143) */
#define KOF_SLOT30_BULLET_TABLE_ROM 0x055144u /* 16 * 4B  = 64B    ($055144..$055183) */
#define KOF_SLOT30_EFFECT_TABLE_ROM 0x055184u /* 16 * 4B  = 64B    ($055184..$0551C3) */
#define KOF_SLOT30_CMD_TABLE_ROM    0x0551C4u /* 60B               ($0551C4..$0551FF) */
#define KOF_SLOT30_HOOK_BASE_ROM    0x055200u /* 256 * 2B = 512B   ($055200..$0553FF) */

#define KOF_SLOT30_HOOK_STATE(st)   (KOF_SLOT30_HOOK_BASE_ROM + (((uint32_t)(st) - 0x70u) * 2u))
#define KOF_SLOT30_HOOK_TAIL(st)    (0x0552A0u + (((uint32_t)(st) - 0x2C5u) * 2u))
#define KOF_SLOT30_HOOK_BULLET(bst) (0x0552E0u + ((uint32_t)(bst) * 2u))
#define KOF_SLOT30_HOOK_EFFECT(est) (0x055300u + ((uint32_t)(est) * 2u))

/* Recompiled KOF 2003 68000 Shared Engine Helpers */
extern void fn_0106d8(void); /* is_step_script_finished -> D0.w (-1 if done) */
extern void fn_016a70(void); /* request_sound (D0.w = sound ID) */
extern void fn_026a3c(void); /* commit_state_transition (D0.w = new state) */
extern void fn_026f50(void); /* shared_frame_epilogue (step + physics + draw + hitboxes) */
extern void fn_02712e(void); /* physics_mover_integrate */
extern void fn_0272fc(void); /* init_action_step_script (D0.w = action ID) */
extern void fn_02732a(void); /* set_wanted_state (D0.w = target state) */
extern void fn_027408(void); /* load_self_leader_into_A3 */
extern void fn_027420(void); /* load_opponent_into_A3 */
extern void fn_0274c0(void); /* update_facing_to_opponent (A3 = opponent) */
extern void fn_028506(void); /* spend_power_stocks (D0.b = stocks -> D0.w = -1 on success) */
extern void fn_02a0a2(void); /* spawn_bullet_child (A0=handler, D0.w=prio, D2.w=dx, D3.w=dy -> A1, D1.w) */
extern void fn_02a1ae(void); /* despawn_bullet_self (A4 = bullet object) */
extern void fn_02a1e4(void); /* bullet_check_hit_or_clash (A4 = bullet object) */
extern void fn_02a1f6(void); /* bullet_frame_epilogue (A4 = bullet object) */

void kof2003_register_native_hooks(ng_func_t *s_tab_fixed);
int  kof2003_is_native_hook_pc(uint32_t pc);

#endif /* KOF2003_HOOKS_H */
