"""Apply Route F integration calls to build-local copies of the native runtime sources."""
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

AUDIO_SYNC = """
void kof_route_f_sync(void) {
    audio_sync();
    generate_to_now();
}

"""


def replace(source, marker, replacement, name):
    if source.count(marker) != 1:
        raise ValueError(f"expected one Route F integration point {marker.strip()!r} in {name}")
    return source.replace(marker, replacement, 1)


def attach_hooks(name, source):
    source = replace(source, '#include "ng_internal.h"', '#include "ng_internal.h"\n#include "kof_route_f.h"', name)

    def insert(marker, call):
        nonlocal source
        source = replace(source, marker, call + marker, name)

    if name == "exec.c":
        source = '#include "kof_attached_projectile.h"\n' + source
        # Try Route F before stock lookup and oracle comparison. Original sound
        # words continue through the unmodified dispatch and verification path.
        marker = "        if (CPU.stopped) { ng_cycles = ng_next_event; break; }\n"
        source = replace(source, marker, marker +
                         "        if (!s_interp_only && kof_route_f_dispatch()) continue;\n"
                         "        if (!s_interp_only && kof_attached_projectile_dispatch()) continue;\n"
                         "#ifdef KOF2003_ROUTE_F_REPLAY\n"
                         "        if (kof_route_f_replay_injecting()) return;\n"
                         "#endif\n", name)
    elif name == "audio.c":
        marker = "        ym2610_generate(s_ring + tail * 2, n);\n"
        source = replace(source, marker, marker +
                         "        kof_route_f_mix(s_ring + tail * 2, n,\n"
                         "                        s_samples_done * SAMPLE_CLOCKS * 3, SAMPLE_CLOCKS * 3);\n", name)
        insert("void audio_command(uint8_t cmd)", AUDIO_SYNC)
        insert("    ym2610_reset();", "    kof_route_f_reset();\n")
        marker = "    if (s_trace && s_trace_cmds++ < 400)\n"
        source = replace(source, marker,
                         "#ifdef KOF2003_ROUTE_F_REPLAY\n"
                         "    if (s_trace && (s_trace_cmds++ < 400 || kof_route_f_replay_enabled()))\n"
                         "#else\n" + marker + "#endif\n", name)
    elif name == "neogeo.c":
        insert("    static int16_t samples[4096 * 2];",
               "    if (kof_route_f_load(o.rom_path)) { platform_shutdown(); return 1; }\n"
               "#ifdef KOF2003_ROUTE_F_REPLAY\n"
               "    if (kof_route_f_replay_open()) { kof_route_f_shutdown(); platform_shutdown(); return 1; }\n"
               "#endif\n"
               "    int route_f_result = 0;\n")
        # Probe-enabled runtimes can sample memory between the frame and audio drain.
        insert("        run_frame();\n",
               "#ifdef KOF2003_ROUTE_F_REPLAY\n"
               "        if (kof_route_f_replay_frame(frame)) { route_f_result = 1; break; }\n"
               "        for (int steps = kof_route_f_replay_steps(); steps > 0; steps--) {\n"
               "#endif\n")
        marker = "        platform_audio(samples, audio_take_samples(samples, 4096));\n"
        source = replace(source, marker, marker +
                         "#ifdef KOF2003_ROUTE_F_REPLAY\n"
                         "        }\n"
                         "#endif\n", name)
        marker = "    audio_shutdown();\n    return 0;"
        source = replace(source, marker,
                         "    audio_shutdown();\n"
                         "#ifdef KOF2003_ROUTE_F_REPLAY\n"
                         "    kof_route_f_replay_close();\n"
                         "#endif\n"
                         "    kof_route_f_shutdown();\n    return route_f_result;", name)
    elif name == "io.c":
        # The BIOS reads the host calendar during boot. Freeze it only for an
        # explicitly scripted proof so separate replays start identically.
        # 2000-01-01 09:00:00 (Saturday), independent of the host timezone.
        insert("    time_t t = time(NULL);",
               "    if (kof_route_f_replay_enabled()) return UINT64_C(0x001601090000);\n")
    else:
        raise ValueError(f"unsupported runtime source: {name}")
    return source


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        output = args.output.resolve()
        if not output.is_relative_to((ROOT / "private").resolve()) and output.is_relative_to(ROOT):
            raise ValueError("runtime output within the checkout must stay under private/")
        if output == args.source.resolve():
            raise ValueError("Route F requires a separate runtime output")
        source = args.source.read_text(encoding="utf-8")
        result = attach_hooks(args.source.name, source)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(result, encoding="utf-8")
    except (OSError, ValueError) as error:
        parser.exit(1, f"Cannot wire Route F into the runtime: {error}\n")


if __name__ == "__main__":
    main()
