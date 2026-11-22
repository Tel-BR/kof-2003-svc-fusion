/*
 * kof2003_hooks.h — Native C Dispatch Hooks interface for KOF 2003
 *
 * Implements ADR 0004: Character-specific logic runs as Native C Dispatch
 * Hooks registered in s_tab_fixed for synthetic 68000 PCs ($055200..$0553FE),
 * with access to typed Work RAM and shared 68000 engine helpers.
 *
 * Calling protocol (the recompiled code is "flat", docs/recompiler.md of the
 * runtime): every recompiled routine picks its entry point from CPU.pc and
 * returns to the dispatcher at its first JSR/RTS/JMP. So a hook
 *   - never calls a recompiled routine as a C function: it uses
 *     kof_call_68k(addr), which runs the 68000 subroutine to completion
 *     through exec_call_68k() (added to the runtime's exec.c by
 *     build_candidate.patch_exec_c);
 *   - is entered by a JSR from the engine and leaves like an RTS:
 *     CPU.pc = ng_pop32().
 * KOF 2003 state handlers are coroutines: the table entry runs once, on the
 * state commit ($026A3C), and the handler then points the object's handler
 * long (+$00) at its per-frame continuation. Hugo's special states do the
 * same with an entry slot and a continuation slot.
 *
 * Zero ROM data, zero copyright material.
 */

#ifndef KOF2003_HOOKS_H
#define KOF2003_HOOKS_H

#include <stdint.h>
#include <neogeorecomp/recomp.h>
#include "kof2003_ram.h"

/* Fixed-ROM Neutral Template allocation for Imported Slot $30 */
#define KOF_SLOT30_STATE_TABLE_ROM  0x054600u /* 721 * 4B = 2,884B ($054600..$055143) */
#define KOF_SLOT30_BULLET_TABLE_ROM 0x055144u /* 16 * 4B  = 64B    ($055144..$055183) */
#define KOF_SLOT30_EFFECT_TABLE_ROM 0x055184u /* 16 * 4B  = 64B    ($055184..$0551C3) */
#define KOF_SLOT30_HOOK_BASE_ROM    0x055200u /* 256 * 2B = 512B   ($055200..$0553FF) */
#define KOF_SLOT30_HOOK_END_ROM     0x055400u
#define KOF_SLOT30_CMD_MAIN_LIST    0x055400u /* universal 12-byte command records + end marker */
#define KOF_SLOT30_CMD_EMPTY_LIST   0x0555F0u /* end marker only ($FFFFFFFF) */

/* Synthetic hook slots (2-byte stride, RTS in ROM) */
#define KOF_SLOT30_HOOK_STATE(st)   (KOF_SLOT30_HOOK_BASE_ROM + (((uint32_t)(st) - 0x70u) * 2u)) /* $055200..$05529E */
#define KOF_SLOT30_HOOK_TAIL(st)    (0x0552A0u + (((uint32_t)(st) - 0x2C5u) * 2u))              /* $0552A0..$0552B6 */
#define KOF_SLOT30_HOOK_BULLET(bst) (0x0552E0u + ((uint32_t)(bst) * 2u))                         /* $0552E0..$0552FE */
#define KOF_SLOT30_HOOK_EFFECT(est) (0x055300u + ((uint32_t)(est) * 2u))                         /* $055300..$05531E */
#define KOF_SLOT30_HOOK_CONT(st)    (0x055340u + (((uint32_t)(st) - 0x70u) * 2u))              /* $055340..$0553DE */
#define KOF_HOOK_CALL_SENTINEL      0x0553FEu /* return address pushed by exec_call_68k(); never dispatched */

/* Shared engine routine replaced natively for the imported slot */
#define KOF_ENGINE_COMMAND_CHECK    0x029436u /* per-frame command check (A4 fighter, A1 command object) */

/* KOF 2003 68000 shared engine helpers (run with kof_call_68k) */
#define KOF_FN_STEP_FINISHED        0x0106D8u /* D0.w != 0 when the step script ended */
#define KOF_FN_ATTACK_PROLOGUE      0x026F06u /* per-frame prologue of attack states */
#define KOF_FN_COMMIT_STATE         0x026A3Cu /* D0.w -> +$20, (A4) = state table entry */
#define KOF_FN_FRAME_EPILOGUE       0x026F50u /* steps + physics + boxes + draw */
#define KOF_FN_INIT_ACTION          0x0272FCu /* D0.w -> +$22, restart step script */
#define KOF_FN_SET_WANTED_STATE     0x02732Au /* D0.w -> +$140 */
#define KOF_FN_LOAD_OPPONENT        0x027420u /* opponent -> A3 */
#define KOF_FN_SPEND_STOCKS         0x028506u /* D0.b stocks -> D0.w = -1 on success */
#define KOF_FN_COMMAND_MATCHER      0x029510u /* A2 = list -> D7 = 1 and D0 = state on a match */
#define KOF_FN_SPAWN_EFFECT         0x0414DEu /* D0.w effect ID (0x2C super, 0x2D leader), D1.w x, D2.w y, A4 fighter */

/* Provided by the candidate runtime's exec.c (build_candidate.patch_exec_c). */
void exec_call_68k(uint32_t addr);

void kof2003_register_native_hooks(ng_func_t *s_tab_fixed);
int  kof2003_is_native_hook_pc(uint32_t pc);

#endif /* KOF2003_HOOKS_H */
