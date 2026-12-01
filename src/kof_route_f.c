#include "kof_route_f.h"
#include "ng_internal.h"
#include <neogeorecomp/bus.h>
#include <neogeorecomp/cpu.h>

#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAX_SAMPLE_ID 4094u
#define HEADER_BYTES 12u
#define ENTRY_BYTES 20u
#define ADPCM_PAGE_BYTES 256u
#define OWNERS 3u
#define SFX_SLOTS 4u
#define CHANNELS (1u + SFX_SLOTS)
#define VOICE_CATEGORY 0u
#define VOICE_CHANNEL 0u
#define FIRST_SFX_CHANNEL 1u

typedef struct {
    const uint8_t *data;
    uint32_t length;
    uint32_t gain_q15;
    uint8_t category;
} route_f_sample;

typedef struct {
    const route_f_sample *sample;
    size_t nibble;
    unsigned id;
    kof_route_f_owner owner;
    int accumulator;
    int step_index;
    int64_t held;
    unsigned remaining;
    uint64_t serial;
} route_f_voice;

static route_f_sample samples[MAX_SAMPLE_ID + 1];
static uint8_t *pack_data;
/* Per owner: channel 0 is the voice, the rest are effect slots. */
static route_f_voice channels[OWNERS][CHANNELS];
static uint64_t play_serial;
static FILE *trace;
static const char *const owner_names[] = {"global", "p1", "p2"};
static const char *const categories[] = {"voice", "sfx"};

static unsigned read16(const uint8_t *p) {
    return (unsigned)p[0] | (unsigned)p[1] << 8;
}

static uint32_t read32(const uint8_t *p) {
    return read16(p) | (uint32_t)read16(p + 2) << 16;
}

static uint8_t *read_pack(FILE *file, size_t *length) {
#ifdef _WIN32
    if (_fseeki64(file, 0, SEEK_END)) return NULL;
    int64_t bytes = _ftelli64(file);
#else
    if (fseek(file, 0, SEEK_END)) return NULL;
    long bytes = ftell(file);
#endif
    if (bytes < HEADER_BYTES || (uint64_t)bytes > UINT32_MAX || fseek(file, 0, SEEK_SET))
        return NULL;
    *length = (size_t)bytes;
    uint8_t *data = malloc(*length);
    if (data && fread(data, 1, *length, file) == *length) return data;
    free(data);
    return NULL;
}

static int read_directory(size_t length) {
    if (memcmp(pack_data, "RTF\0", 4) || read16(pack_data + 4) != 1) return -1;
    unsigned count = read16(pack_data + 6);
    size_t offset = read32(pack_data + 8);
    if (!count || count > MAX_SAMPLE_ID || offset != HEADER_BYTES + ENTRY_BYTES * count ||
        offset > length) return -1;

    unsigned previous = 0;
    for (unsigned i = 0; i < count; i++) {
        const uint8_t *entry = pack_data + HEADER_BYTES + ENTRY_BYTES * i;
        unsigned id = read16(entry);
        unsigned category = entry[3];
        uint32_t size = read32(entry + 16);
        if (id <= previous || id > MAX_SAMPLE_ID || category >= sizeof(categories) / sizeof(*categories) ||
            entry[5] || entry[6] || entry[7] || read32(entry + 12) != offset ||
            !size || size % ADPCM_PAGE_BYTES || size > 0x1000000u || size > length - offset) return -1;
        samples[id] = (route_f_sample){pack_data + offset, size, read32(entry + 8), (uint8_t)category};
        previous = id;
        offset += size;
    }
    return offset == length ? 0 : -1;
}

int kof_route_f_load(const char *rom_dir) {
    static const char filename[] = "/route-f.pack";
    size_t dir_len = strlen(rom_dir);
    char *path = malloc(dir_len + sizeof(filename));
    if (!path) return -1;
    memcpy(path, rom_dir, dir_len);
    memcpy(path + dir_len, filename, sizeof(filename));
    FILE *file = fopen(path, "rb");
    int open_error = errno;
    free(path);

    if (file) {
        size_t length;
        pack_data = read_pack(file, &length);
        fclose(file);
        if (!pack_data || read_directory(length)) {
            fprintf(stderr, "[route-f] invalid route-f.pack in the candidate ROM directory\n");
            kof_route_f_shutdown();
            return -1;
        }
    } else if (open_error != ENOENT) {
        fprintf(stderr, "[route-f] cannot open route-f.pack: %s\n", strerror(open_error));
        return -1;
    }

    const char *log = getenv("KOF_ROUTE_F_TRACE");
    if (log && *log) {
        trace = fopen(log, "w");
        if (!trace) {
            fprintf(stderr, "[route-f] cannot open the event trace: %s\n", strerror(errno));
            kof_route_f_shutdown();
            return -1;
        }
    }
    return 0;
}

static void trace_event(const route_f_voice *voice, const char *event, int64_t cycles) {
    if (trace)
        fprintf(trace, "%lld\t%u\t%s\t%s\t%s\n", (long long)(cycles / NG_CLOCKS_PER_FRAME),
                voice->id, owner_names[voice->owner], categories[voice->sample->category], event);
}

/* An audio reset silences every voice and effect at once, in step with the YM2610. */
void kof_route_f_reset(void) {
    for (unsigned owner = 0; owner < OWNERS; owner++)
        for (unsigned slot = 0; slot < CHANNELS; slot++)
            if (channels[owner][slot].sample) trace_event(&channels[owner][slot], "cut", ng_cycles);
    memset(channels, 0, sizeof(channels));
}

void kof_route_f_shutdown(void) {
    memset(channels, 0, sizeof(channels));
    memset(samples, 0, sizeof(samples));
    free(pack_data);
    pack_data = NULL;
    if (trace) fclose(trace);
    trace = NULL;
}

void kof_route_f_play(unsigned sample_id, kof_route_f_owner owner) {
    if (sample_id == 0 || sample_id > MAX_SAMPLE_ID || !samples[sample_id].data ||
        (unsigned)owner >= OWNERS) return;
    kof_route_f_sync();
    route_f_voice *voice = NULL;
    if (samples[sample_id].category == VOICE_CATEGORY) voice = &channels[owner][VOICE_CHANNEL];
    else {
        /* A free effect slot, otherwise this owner's oldest effect. */
        voice = &channels[owner][FIRST_SFX_CHANNEL];
        for (unsigned slot = FIRST_SFX_CHANNEL + 1; slot < CHANNELS && voice->sample; slot++) {
            route_f_voice *candidate = &channels[owner][slot];
            if (!candidate->sample || candidate->serial < voice->serial) voice = candidate;
        }
    }
    if (voice->sample) trace_event(voice, "cut", ng_cycles);
    *voice = (route_f_voice){.sample = &samples[sample_id], .id = sample_id, .owner = owner,
                             .serial = ++play_serial};
    trace_event(voice, "play", ng_cycles);
}

void kof_route_f_cut_voice(kof_route_f_owner owner) {
    if ((unsigned)owner >= OWNERS || !channels[owner][VOICE_CHANNEL].sample) return;
    kof_route_f_sync();
    trace_event(&channels[owner][VOICE_CHANNEL], "cut", ng_cycles);
    channels[owner][VOICE_CHANNEL] = (route_f_voice){0};
}

int kof_route_f_dispatch(void) {
    if ((CPU.pc & 0xFFFFFEu) != 0x016A70u) return 0;
    uint16_t sound_word = (uint16_t)CPU.d[0];
    if (sound_word < 0xE000 || sound_word > 0xEFFE) return 0;

    uint32_t a4 = CPU.a[4];
    kof_route_f_owner owner = KOF_ROUTE_F_GLOBAL;
    if (a4 >= 0x101080 && a4 <= 0x10197F) owner = KOF_ROUTE_F_P1;
    if (a4 >= 0x101980 && a4 <= 0x10227F) owner = KOF_ROUTE_F_P2;
    kof_route_f_play(sound_word & 0x0FFF, owner);
    NG_INSN(16);
    CPU.pc = ng_pop32();
    return 1;
}

static int64_t decode_nibble(route_f_voice *voice) {
    static const uint16_t steps[] = {
        16, 17, 19, 21, 23, 25, 28, 31, 34, 37, 41, 45, 50, 55, 60, 66, 73, 80, 88, 97,
        107, 118, 130, 143, 157, 173, 190, 209, 230, 253, 279, 307, 337, 371, 408, 449,
        494, 544, 598, 658, 724, 796, 876, 963, 1060, 1166, 1282, 1411, 1552
    };
    static const int8_t adaptation[] = {-1, -1, -1, -1, 2, 5, 7, 9};
    unsigned byte = voice->sample->data[voice->nibble / 2];
    unsigned nibble = (voice->nibble++ & 1) ? byte & 15 : byte >> 4;
    unsigned magnitude = nibble & 7;
    int delta = steps[voice->step_index] * (2 * magnitude + 1) / 8;
    voice->accumulator += (nibble & 8) ? -delta : delta;
    /* Accumulation wraps in the chip's 12-bit register. */
    voice->accumulator = (unsigned)voice->accumulator & 0xFFF;
    if (voice->accumulator >= 0x800) voice->accumulator -= 0x1000;
    voice->step_index += adaptation[magnitude];
    if (voice->step_index < 0) voice->step_index = 0;
    if (voice->step_index > 48) voice->step_index = 48;
    return (int64_t)voice->accumulator * 16 * voice->sample->gain_q15 / 32768;
}

static int16_t clamp_pcm(int64_t sample) {
    if (sample > INT16_MAX) return INT16_MAX;
    if (sample < INT16_MIN) return INT16_MIN;
    return (int16_t)sample;
}

void kof_route_f_mix(int16_t *stereo, size_t frames, int64_t first_cycle, int cycles_per_sample) {
    for (size_t i = 0; i < frames; i++) {
        int64_t mixed = 0;
        for (unsigned owner = 0; owner < OWNERS; owner++)
            for (unsigned slot = 0; slot < CHANNELS; slot++) {
                route_f_voice *voice = &channels[owner][slot];
                if (!voice->sample) continue;
                if (!voice->remaining) {
                    voice->held = decode_nibble(voice);
                    voice->remaining = 3;
                }
                mixed += voice->held;
            }
        stereo[i * 2] = clamp_pcm((int64_t)stereo[i * 2] + mixed);
        stereo[i * 2 + 1] = clamp_pcm((int64_t)stereo[i * 2 + 1] + mixed);
        for (unsigned owner = 0; owner < OWNERS; owner++)
            for (unsigned slot = 0; slot < CHANNELS; slot++) {
                route_f_voice *voice = &channels[owner][slot];
                if (voice->sample && --voice->remaining == 0 &&
                    voice->nibble == (size_t)voice->sample->length * 2) {
                    trace_event(voice, "end", first_cycle + (int64_t)i * cycles_per_sample);
                    *voice = (route_f_voice){0};
                }
            }
    }
}

#ifdef KOF2003_ROUTE_F_REPLAY
void kof_route_f_trace_probe(long frame, uint16_t sound_word, int returned) {
    if (trace)
        fprintf(trace, "68k\t%ld\t%04X\t%s\n", frame, (unsigned)sound_word,
                returned ? "return" : "fallthrough");
}
#endif
