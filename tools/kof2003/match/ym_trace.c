/* Optional YM2610 sample-register trace for the native player (pre-fight intro, ticket 04).
 *
 * Compiled into the private runtime copy only with the CMake option KOF2003_YM_TRACE, and
 * called for every write to Z80 ports $04-$07 by the hook that ym_trace_hook.py adds. Even
 * then it does nothing unless KOF_YM_TRACE names the output file.
 *
 * Ports $04/$06 latch a register number on side A/B and $05/$07 write its value. Only
 * sample registers are logged: side B $00-$2F (ADPCM-A key-on, levels, start and end pages)
 * and side A $10-$1F (ADPCM-B). One line per write, read by match/ym_trace.py:
 *
 *   <frame>\t<z80 clock>\t<A|B>\t<register hex>\t<value hex>
 *
 * The trace only observes; it never changes what the chip receives. Keep logs in private/. */
#include <stdio.h>
#include <stdlib.h>

static FILE *s_log;
static int s_ready;
static unsigned char s_address[2];

void kof_ym_trace(int port, unsigned char value, long long frame, long long clock)
{
    int side = port >> 1;
    if (!s_ready) {
        const char *path = getenv("KOF_YM_TRACE");
        s_ready = 1;
        s_log = path && *path ? fopen(path, "w") : NULL;
    }
    if (!s_log) return;
    if (!(port & 1)) {
        s_address[side] = value;
        return;
    }
    if (side ? s_address[1] < 0x30 : (s_address[0] & 0xF0) == 0x10) {
        fprintf(s_log, "%lld\t%lld\t%c\t%02x\t%02x\n", frame, clock, side ? 'B' : 'A',
                s_address[side], value);
        fflush(s_log);
    }
}
