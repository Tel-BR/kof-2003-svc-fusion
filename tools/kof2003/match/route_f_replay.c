#include "kof_route_f.h"
#include "ng_internal.h"
#include <neogeorecomp/bus.h>
#include <neogeorecomp/cpu.h>

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static FILE *script;
static long next_frame = -1;
static int guest, injecting;
static unsigned request, a4;
static kof_route_f_owner owner;

int kof_route_f_replay_enabled(void) {
    const char *path = getenv("KOF_ROUTE_F_REPLAY");
    return path && *path;
}

int kof_route_f_replay_injecting(void) {
    return injecting;
}

/* Enter the regular guest dispatcher with the register/stack state of a JSR.
 * If the hook declines, the dispatcher yields before executing stock code. */
static int replay_request(uint16_t sound_word, uint32_t a4) {
    const ng_cpu_t saved = CPU;
    const uint32_t stack = CPU.a[7] & 0xFFFFFFu;
    if (stack < 0x100004u || stack > 0x110000u || (stack & 1)) return -1;
    const int64_t cycles = ng_cycles, event = ng_next_event;
    const uint64_t insns = ng_icount;
    const uint32_t stack_word = ng_r32(CPU.a[7] - 4);
    ng_push32(saved.pc);
    CPU.pc = 0x016A70u;
    CPU.d[0] = sound_word;
    CPU.a[4] = a4;
    CPU.stopped = 0;
    CPU.ipl = 7;
    injecting = 1;
    exec_run(cycles + 1);
    injecting = 0;
    int returned = ng_cycles != cycles;
    int ok = returned ? CPU.pc == saved.pc && CPU.a[7] == saved.a[7]
                      : CPU.pc == 0x016A70u && CPU.a[7] == saved.a[7] - 4;
    CPU = saved;
    ng_w32(CPU.a[7] - 4, stack_word);
    ng_cycles = cycles;
    ng_next_event = event;
    ng_icount = insns;
    return ok ? returned : -1;
}

static int read_request(void) {
    char line[128], interface[8], argument[24], target[24], trailing;
    long frame;
    if (!fgets(line, sizeof(line), script)) {
        next_frame = -1;
        return ferror(script) != 0;
    }
    if (!strchr(line, '\n') ||
        sscanf(line, "%ld %7s %23s %23s %c", &frame, interface, argument, target, &trailing) != 4 ||
        frame < 0 || frame < next_frame) return 1;

    char *end;
    unsigned long long value = strtoull(argument, &end, strcmp(interface, "68k") == 0 ? 16 : 10);
    if (*end || end == argument || value > UINT16_MAX) return 1;
    request = (unsigned)value;
    guest = strcmp(interface, "68k") == 0;
    if (guest) {
        value = strtoull(target, &end, 16);
        if (*end || end == target || value > UINT32_MAX) return 1;
        a4 = (unsigned)value;
    } else if (!strcmp(interface, "c")) {
        if (!strcmp(target, "global")) owner = KOF_ROUTE_F_GLOBAL;
        else if (!strcmp(target, "p1")) owner = KOF_ROUTE_F_P1;
        else if (!strcmp(target, "p2")) owner = KOF_ROUTE_F_P2;
        else return 1;
    } else return 1;
    next_frame = frame;
    return 0;
}

static int bad_script(void) {
    fprintf(stderr, "[route-f] cannot read or execute the replay request script\n");
    return 1;
}

int kof_route_f_replay_open(void) {
    const char *path = getenv("KOF_ROUTE_F_REPLAY");
    if (!path || !*path) return 0;
    script = fopen(path, "r");
    if (script && !read_request()) return 0;
    kof_route_f_replay_close();
    return bad_script();
}

int kof_route_f_replay_frame(long frame) {
    while (next_frame == frame) {
        if (guest) {
            int result = replay_request((uint16_t)request, a4);
            if (result < 0) return bad_script();
            kof_route_f_trace_probe(frame, (uint16_t)request, result);
        } else {
            kof_route_f_play(request, owner);
        }
        if (read_request()) return bad_script();
    }
    return 0;
}

void kof_route_f_replay_close(void) {
    if (script) fclose(script);
    script = NULL;
    next_frame = -1;
}
