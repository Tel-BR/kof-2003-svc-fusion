#ifndef KOF_ROUTE_F_H
#define KOF_ROUTE_F_H

#include <stddef.h>
#include <stdint.h>

typedef enum {
    KOF_ROUTE_F_GLOBAL,
    KOF_ROUTE_F_P1,
    KOF_ROUTE_F_P2
} kof_route_f_owner;

void kof_route_f_play(unsigned sample_id, kof_route_f_owner owner);
void kof_route_f_cut_voice(kof_route_f_owner owner);

/* Native player adapter. */
int kof_route_f_load(const char *rom_dir);
void kof_route_f_shutdown(void);
void kof_route_f_reset(void);
int kof_route_f_dispatch(void);
void kof_route_f_mix(int16_t *stereo, size_t frames, int64_t first_cycle, int cycles_per_sample);
void kof_route_f_sync(void);

#ifdef KOF2003_ROUTE_F_REPLAY
int kof_route_f_replay_open(void);
int kof_route_f_replay_frame(long frame);
int kof_route_f_replay_steps(void);
void kof_route_f_replay_close(void);
int kof_route_f_replay_enabled(void);
int kof_route_f_replay_injecting(void);
void kof_route_f_trace_probe(long frame, uint16_t sound_word, int returned);
#endif

#endif
