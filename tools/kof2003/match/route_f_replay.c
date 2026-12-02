#include "kof_route_f.h"
#include "ng_internal.h"
#include <neogeorecomp/bus.h>
#include <neogeorecomp/cpu.h>

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static FILE *script;
static long next_frame = -1;
static enum { REQUEST_PLAY, REQUEST_68K, REQUEST_CUT, REQUEST_RESET, REQUEST_PACE } kind;
static enum { PACE_PAUSE, PACE_RESUME, PACE_STEP, PACE_FAST } pace;
static int paused, frames_this_tick = 1, fast_frames;
static int injecting;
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

static int parse_owner(const char *name) {
    if (!strcmp(name, "global")) owner = KOF_ROUTE_F_GLOBAL;
    else if (!strcmp(name, "p1")) owner = KOF_ROUTE_F_P1;
    else if (!strcmp(name, "p2")) owner = KOF_ROUTE_F_P2;
    else return 1;
    return 0;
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
    /* Test-only stand-ins for the player controls it does not have. A tick is one pass of
     * the player's frame loop: it runs one emulated frame, none while paused, one on
     * `step` while paused, or `ff N` frames. */
    if (!strcmp(interface, "pace")) {
        if (!strcmp(argument, "pause")) pace = PACE_PAUSE;
        else if (!strcmp(argument, "resume")) pace = PACE_RESUME;
        else if (!strcmp(argument, "step")) pace = PACE_STEP;
        else if (!strcmp(argument, "ff")) pace = PACE_FAST;
        else return 1;
        if (pace == PACE_FAST) {
            unsigned long count = strtoul(target, &end, 10);
            if (*end || end == target || count < 1 || count > 32) return 1;
            fast_frames = (int)count;
        } else if (strcmp(target, "-")) return 1;
        kind = REQUEST_PACE;
        next_frame = frame;
        return 0;
    }
    if (!strcmp(interface, "reset")) {
        if (strcmp(argument, "audio") || strcmp(target, "all")) return 1;
        kind = REQUEST_RESET;
        next_frame = frame;
        return 0;
    }
    if (!strcmp(interface, "cut")) {
        if (strcmp(argument, "voice") || parse_owner(target)) return 1;
        kind = REQUEST_CUT;
        next_frame = frame;
        return 0;
    }
    unsigned long long value = strtoull(argument, &end, strcmp(interface, "68k") == 0 ? 16 : 10);
    if (*end || end == argument || value > UINT16_MAX) return 1;
    request = (unsigned)value;
    kind = strcmp(interface, "68k") == 0 ? REQUEST_68K : REQUEST_PLAY;
    if (kind == REQUEST_68K) {
        value = strtoull(target, &end, 16);
        if (*end || end == target || value > UINT32_MAX) return 1;
        a4 = (unsigned)value;
    } else if (strcmp(interface, "c") || parse_owner(target)) return 1;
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

int kof_route_f_replay_steps(void) {
    return frames_this_tick;
}

int kof_route_f_replay_frame(long frame) {
    frames_this_tick = paused ? 0 : 1;
    while (next_frame == frame) {
        if (kind == REQUEST_PACE) {
            if (pace == PACE_PAUSE) paused = 1;
            if (pace == PACE_RESUME) paused = 0;
            frames_this_tick = pace == PACE_PAUSE ? 0 : pace == PACE_FAST ? fast_frames : 1;
        } else if (kind == REQUEST_RESET) {
            audio_reset();
        } else if (kind == REQUEST_CUT) {
            kof_route_f_cut_voice(owner);
        } else if (kind == REQUEST_68K) {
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
