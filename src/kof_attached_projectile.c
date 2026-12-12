#include "kof_attached_projectile.h"
#include "kof2003_ram.h"
#include "ng_internal.h"
#include <neogeorecomp/bus.h>
#include <neogeorecomp/cpu.h>

/* The opt-in spawn wait and its fallback are installed by special_scripts.py. */
#define ATTACHED_CONTACT_WAIT_PC 0x0BB380u
#define ATTACHED_CONTACT_GUARD   0x80u
#define PROJECTILE_CONTACT_FLAGS 0xD9u
#define PROJECTILE_CONTACT_ANY   0x02u
#define PROJECTILE_CONTACT_HIT   0x08u
#define SIDE_OBJECT_BYTES        0x20u
#define PROJECTILE_LIST_OFFSET   0x10u
#define PROJECTILE_SLOTS        4u
#define WRAM_LAST_OBJECT         (KOF_WRAM_BASE + 0x10000u - KOF_OBJ_STRIDE)

static int attached_projectile_contact(uint32_t owner, unsigned expected_state, unsigned contact_mask) {
    uint32_t side = KOF_WRAM_ACTIVE_OBJ_PTRS;
    if (ng_r32(side) != owner) {
        side += SIDE_OBJECT_BYTES;
        if (ng_r32(side) != owner) return 0;
    }
    for (unsigned i = 0; i < PROJECTILE_SLOTS; ++i) {
        uint32_t child = ng_r32(side + PROJECTILE_LIST_OFFSET + 4u * i);
        if (child < KOF_WRAM_BASE || child > WRAM_LAST_OBJECT) continue;
        if (ng_r16(child + KOF_OBJ_PARENT_OFFSET) != owner - KOF_WRAM_BASE) continue;
        if (ng_r16(child + KOF_OBJ_STATE) == expected_state &&
                (ng_r8(child + PROJECTILE_CONTACT_FLAGS) & contact_mask)) return 1;
    }
    return 0;
}

int kof_attached_projectile_dispatch(void) {
    if ((CPU.pc & 0xFFFFFEu) != ATTACHED_CONTACT_WAIT_PC) return 0;
    uint32_t owner = CPU.a[4];
    if (owner < KOF_WRAM_BASE || owner > WRAM_LAST_OBJECT) return 0;

    unsigned argument = (uint8_t)CPU.d[2];
    if (ng_r8(owner + KOF_OBJ_MOVE_TICK) < (argument & 0x7Fu)) return 0;

    /* Only the spawn command uses this wait. Its three words precede the wait.
     * Contact advances that projectile to its vanish variant (spawn variant + 1).
     * The projectile keeps the contact-class flags even after clearing the pulse. */
    uint32_t wait = ng_r32(owner + KOF_OBJ_MOVE_SCRIPT_PTR);
    unsigned vanish_state = ng_r8(wait - 5u) + 1u;
    unsigned contact_mask = argument & ATTACHED_CONTACT_GUARD ? PROJECTILE_CONTACT_ANY : PROJECTILE_CONTACT_HIT;
    if (!attached_projectile_contact(owner, vanish_state, contact_mask)) return 0;

    /* The build-local dispatcher excludes this successful predicate from --verify.
     * With no qualifying contact the regular dispatch runs and verifies the ROM fallback. */
    CPU.d[0] = UINT32_MAX;
    NG_INSN(16);
    CPU.pc = ng_pop32();
    return 1;
}
