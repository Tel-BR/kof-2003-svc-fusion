/*
 * kof2003_ram.h — Tracked KOF 2003 Work RAM and NEO-PVC RAM definitions
 *
 * Provides typed Work RAM ($100000..$10FFFF) and NEO-PVC RAM ($2FE000..$2FFFFF)
 * offsets for Native C Dispatch Hooks and the native recompiled player.
 *
 * This file contains only addresses, struct offsets and constants: zero ROM
 * data, zero copyright material.
 */

#ifndef KOF2003_RAM_H
#define KOF2003_RAM_H

#include <stdint.h>

/* Global Work RAM ($100000..$10FFFF, A5 = $108000) */
#define KOF_WRAM_BASE               0x100000u
#define KOF_A5_BASE                 0x108000u
#define KOF_FIGHTER_P1_SLOT0        0x101080u
#define KOF_FIGHTER_P2_SLOT0_3V3    0x101C80u
#define KOF_OBJ_STRIDE              0x000300u

#define KOF_WRAM_P1_TEAM_IDS        0x107D12u /* u8[3] */
#define KOF_WRAM_P2_TEAM_IDS        0x107D15u /* u8[3] */
#define KOF_WRAM_P1_LEADER_IDX      0x107D18u /* u8 */
#define KOF_WRAM_P2_LEADER_IDX      0x107D19u /* u8 */
#define KOF_WRAM_P1_ACTIVE_IDX      0x107D1Au /* u8 */
#define KOF_WRAM_P2_ACTIVE_IDX      0x107D1Bu /* u8 */
#define KOF_WRAM_ACTIVE_OBJ_PTRS    0x107D1Cu /* u32[16]: [0]=P1, [4..7]=P1 bullets, [8]=P2, [12..15]=P2 bullets */
#define KOF_WRAM_ROUND_LIVE_FLAG    0x107D60u /* u8 */
#define KOF_WRAM_MATCH_TIMER        0x107D62u /* u16 */

/* Input descriptors (8 bytes, facing-normalised bits below), measured 2026-11-22 in the
 * native player: +0 = previous held, +1 = held now, +2 = newly held (one frame late),
 * +4 = a countdown (NOT input), +5 = buttons pressed, latched for a few frames while
 * +7 counts down (the command buffer). */
#define KOF_WRAM_P1_INPUT_DESC      0x107D7Au
#define KOF_WRAM_P2_INPUT_DESC      0x107D82u
#define KOF_INPUT_DESC_HELD         1u
#define KOF_INPUT_DESC_PRESSED      5u
/* Input history: u16 cursor (byte offset, steps by 2) + 64-byte ring of 2-byte segments
 * {frames held, input byte}; the segment at the cursor is the last completed one, the
 * one in progress is the descriptor's held byte. One segment per input change. */
#define KOF_WRAM_P1_INPUT_RING      0x107D8Au
#define KOF_WRAM_P2_INPUT_RING      0x107DCCu
#define KOF_INPUT_RING_BYTES        0x40u
#define KOF_WRAM_CAM_LEFT_X         0x1087CCu /* s16 */
#define KOF_WRAM_CAM_RIGHT_X        0x1087CEu /* s16 */

/* Normalized Input Bits (+4 held / +5 edge in INPUT_DESC, and INPUT_RING bytes) */
#define KOF_IN_UP                   0x01u
#define KOF_IN_DOWN                 0x02u
#define KOF_IN_BACK                 0x04u
#define KOF_IN_FWD                  0x08u
#define KOF_IN_A                    0x10u
#define KOF_IN_B                    0x20u
#define KOF_IN_C                    0x40u
#define KOF_IN_D                    0x80u

/* Fighter / Child Object Offsets (relative to A4 = cpu.a[4]) */
#define KOF_OBJ_HANDLER_PC          0x000u /* u32 */
#define KOF_OBJ_NEXT_OBJ_OFF        0x004u /* u16 */
#define KOF_OBJ_PREV_OBJ_OFF        0x006u /* u16 */
#define KOF_OBJ_PRIORITY            0x008u /* u16 */
#define KOF_OBJ_ACTIVE_CHILD_MASK   0x00Au /* u8  */
#define KOF_OBJ_OBJ_FLAGS_B         0x00Bu /* u8  */
#define KOF_OBJ_PHYS_CONTACT_FLAGS  0x00Cu /* u8: bit 1=push, bit 5=wall, bit 6=landed */
#define KOF_OBJ_RENDER_FLAGS_D      0x00Du /* u8  */
#define KOF_OBJ_STEP_CTRL_FLAGS     0x00Eu /* u8: bit 0=init, bit 4=freeze_phys, bit 5=ignore_step_vel */
#define KOF_OBJ_FACING_FLAGS        0x00Fu /* u8: bit 1=facing_right (0x02), bit 2=flip_v */
#define KOF_OBJ_TAG                 0x010u /* char[8] */
#define KOF_OBJ_INIT_HANDLER_PC     0x018u /* u32 */
#define KOF_OBJ_TEAM_FLAGS          0x01Cu /* u16: mask 0x0005 != 0 -> P1; 0x0010 -> bullet; 0x0020 -> effect */
#define KOF_OBJ_FIGHTER_ID          0x01Eu /* u16 (low byte +0x01F = u8 ID) */
#define KOF_OBJ_STATE               0x020u /* u16 */
#define KOF_OBJ_ACTION              0x022u /* u16 */
#define KOF_OBJ_POS_X               0x024u /* s32 (16.16) */
#define KOF_OBJ_POS_Y               0x028u /* s32 (16.16, 0=ground, + = up) */
#define KOF_OBJ_POS_Z               0x02Cu /* s32 (16.16) */
#define KOF_OBJ_VEL_X               0x034u /* s32 (16.16, + = forward) */
#define KOF_OBJ_VEL_Y               0x038u /* s32 (16.16, + = up) */
#define KOF_OBJ_ACC_X               0x03Cu /* s32 (16.16) */
#define KOF_OBJ_ACC_Y               0x040u /* s32 (16.16, - = gravity) */
#define KOF_OBJ_STEP_STREAM_PTR     0x044u /* u32 */
#define KOF_OBJ_STEP_BASE_OFF       0x048u /* u16 */
#define KOF_OBJ_STEP_INDEX          0x04Au /* u8  */
#define KOF_OBJ_STEP_LOOP_COUNT     0x04Bu /* u8  */
#define KOF_OBJ_STEP_RESTART_IDX    0x04Cu /* u8  */
#define KOF_OBJ_STEP_TICK           0x04Du /* u8  */
#define KOF_OBJ_STEP_DURATION       0x04Eu /* u8  */
#define KOF_OBJ_STEP_LAYER_MASK     0x04Fu /* u8  */
#define KOF_OBJ_STEP_FLAGS          0x050u /* u8[4] */
#define KOF_OBJ_STEP_CTRL_A         0x054u /* u8: 0x80=hold, 0x40=restart */
#define KOF_OBJ_STEP_CTRL_B         0x055u /* u8: bit 7=sound, bits 0..5=command */
#define KOF_OBJ_FRAME_BLOCK_PTR     0x060u /* u32 */
#define KOF_OBJ_LAYER1_POSE         0x064u /* u8[14] */
#define KOF_OBJ_LAYER2_POSE         0x072u /* u8[14] */
#define KOF_OBJ_LAYER3_POSE         0x080u /* u8[14] */
#define KOF_OBJ_PAL_BASE            0x090u /* u8  */
#define KOF_OBJ_PAL_HIT_BURN        0x091u /* u8  */
#define KOF_OBJ_PAL_SELF_TINT       0x092u /* u8  */
#define KOF_OBJ_SPRITE_PRIO         0x093u /* u8  */
#define KOF_OBJ_DAMP_X              0x098u /* s32 (16.16, 0x10000 = 1.0) */
#define KOF_OBJ_DAMP_Y              0x09Cu /* s32 (16.16, 0x10000 = 1.0) */
#define KOF_OBJ_BOX_GUARD_THROW     0x0A0u /* u8[6] */
#define KOF_OBJ_BOX_HURT_HEAD       0x0A6u /* u8[6] */
#define KOF_OBJ_BOX_HURT_BODY       0x0ACu /* u8[6] */
#define KOF_OBJ_BOX_ATTACK          0x0B2u /* u8[6] */
#define KOF_OBJ_BOX_PUSH            0x0B8u /* u8[6] */
#define KOF_OBJ_HIT_CONTACT_FLAGS   0x0CCu /* u8: bit 7=contact, bit 6=guarded, bit 5=clean */
#define KOF_OBJ_HIT_CONFIRM_FLAGS   0x0CDu /* u8  */
#define KOF_OBJ_HITSTOP_TIMER       0x0CEu /* u8  */
#define KOF_OBJ_ATTACKER_OBJ_OFF    0x0D0u /* u16 */
#define KOF_OBJ_STATE_FLAGS_D4      0x0D4u /* u8: bit 1=trans, bit 4=cancel */
#define KOF_OBJ_JUMP_TYPE_FLAGS     0x0D7u /* u8: bits 3..5=jump family */
#define KOF_OBJ_COMBAT_FLAGS_D8     0x0D8u /* u8: bit 2=airborne, bit 6=KO */
#define KOF_OBJ_BURN_STATUS_DA      0x0DAu /* u8  */
#define KOF_OBJ_VULN_FLAGS_DB       0x0DBu /* u8: bit 2=can_take_stun */
#define KOF_OBJ_CANCEL_WINDOW_DC    0x0DCu /* u8  */
#define KOF_OBJ_SPECIAL_MODE_DD     0x0DDu /* u8  */
#define KOF_OBJ_MOVE_DIR_FLAGS      0x0DEu /* u8: bit 0=moving_back */
#define KOF_OBJ_HIT_PROP_STAGING    0x0E0u /* u8[8] */
#define KOF_OBJ_PUSHBOX_CACHE       0x100u /* u8[24] */
#define KOF_OBJ_PARENT_OFFSET       0x13Eu /* u16 */
#define KOF_OBJ_WANTED_STATE        0x140u /* u16 */
#define KOF_OBJ_PREV_STATE          0x142u /* u16 */
#define KOF_OBJ_MOVE_SCRIPT_PTR     0x144u /* u32 */
#define KOF_OBJ_MOVE_TICK           0x150u /* u8: current move script tick; +$151 stores the previous tick */
#define KOF_OBJ_SCRIPT_TRAVEL       0x152u /* u16 */
#define KOF_OBJ_SCRIPT_PHASE        0x154u /* u8  */
#define KOF_OBJ_SCRIPT_WAIT_KIND    0x155u /* u8  */
#define KOF_OBJ_SCRIPT_WAIT_ARG     0x156u /* u8  */
#define KOF_OBJ_POWER_GAIN_PEND     0x172u /* u16 */
#define KOF_OBJ_CHILD_REL_X         0x176u /* s16 */
#define KOF_OBJ_CHILD_REL_Y         0x178u /* s16 (also mode_timer for fighters) */
#define KOF_OBJ_PUSHBACK_DX         0x17Au /* s16 */
#define KOF_OBJ_CHILD_SLOT_TAG      0x17Cu /* u8  */

/* NEO-PVC RAM Vitals ($2FE800..$2FEFFF) */
#define KOF_PVC_P1_TEAM_HDR         0x2FE800u /* +0x00=gauge(u16), +0x04=stocks(u8), +0x0F=combo(u8) */
#define KOF_PVC_P2_TEAM_HDR         0x2FEC00u
#define KOF_PVC_P1_MEMBER_BASE      0x2FE900u /* + idx * 0x100 */
#define KOF_PVC_P2_MEMBER_BASE      0x2FED00u /* + idx * 0x100 */
#define KOF_PVC_MEM_FLAGS           0x00u     /* u8: bit 5=guard_crush, bit 6=dizzy/stun, bit 7=KO */
#define KOF_PVC_MEM_HP              0x1Cu     /* s16 (max 0x0070) */
#define KOF_PVC_MEM_HP_DELTA        0x1Eu     /* s16 */
#define KOF_PVC_MEM_STUN            0x20u     /* s16 (max 0x0070, low byte $2FE921) */
#define KOF_PVC_MEM_STUN_DELTA      0x22u     /* s16 */
#define KOF_PVC_MEM_GUARD           0x24u     /* s16 (max 0x0070, drained while blocking) */
#define KOF_PVC_MEM_GUARD_DELTA     0x26u     /* s16 */
#define KOF_PVC_MEM_STUN_TIMER      0x28u     /* u8  */
#define KOF_PVC_MEM_STUN_REGEN_TMR  0x29u     /* u8  */
#define KOF_PVC_MEM_GUARD_REGEN_TMR 0x2Au     /* u8  */

#endif /* KOF2003_RAM_H */
