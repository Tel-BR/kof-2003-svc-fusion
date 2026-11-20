"""Static inventory of what SVC Chaos reads by a fighter's ID (wayfinder ticket 28).

MAME's taps and watchpoints cannot see work-RAM reads (see svc_id_readers.lua), so the readers
are found in the decrypted program instead: sweep the 68000 code, list every instruction that
touches the ID fields of a fighter object, and follow the loaded ID forward to the tables it
indexes.

    py -3 -m match.svc_id_static PROGRAM OUT_DIR [--end 0x80000] [--also OFFSETS]
        [--through POINTERS] [--lookup ROUTINES] [--records FIGHTER] [--range START:END]

--also follows more object offsets, --through follows a pointer (the data block at +$1A6, or a team
slot named a5:0x2c24) to every use of what it points to, and --lookup lists the calls to routines
that pick a row by ID for their caller (the frame pointer at $25C70), and --records reads what the
program holds for one fighter: his palettes (palettes.tsv) and, with --lookup, what the rows of each
frame table are (frame-tables.tsv).

PROGRAM is the decrypted main CPU file (word-swapped as MAME exports it, or already in 68000
order). OUT_DIR must be under private/: the TSV files it gets carry disassembly text, bytes and
palette contents, which are game data. Needs `pip install capstone`. What goes into docs is only addresses, sizes and counts.
"""
import argparse
import re
import struct
import sys
from collections import Counter
from pathlib import Path
from typing import NamedTuple, Optional

from capstone import CS_ARCH_M68K, CS_MODE_BIG_ENDIAN, CS_MODE_M68K_000, Cs

# Offsets in an SVC fighter object that carry the fighter ID (ticket 28): the ID byte (+$71, the
# low byte of the word at +$70), the team-slot copy (+$77), a second copy (+$1D6), and the ID
# doubled (the word at +$180, low byte +$181, a word offset into a table). The word at +$70 itself
# is every object's type or state (a menu counter, an effect's kind), so it is only followed where
# asked with --also, and only code that runs on fighter objects tells it apart.
ID_FIELDS = (0x71, 0x77, 0x1D6, 0x180, 0x181, 0x182, 0x184, 0x186)
# The creation code stores the ID times 2, 4, 8 and 16 as words at +$180, +$182, +$184 and +$186,
# ready to index tables; a read of one of them is an ID read with that scale already applied.
PREMULTIPLIED = {0x180: 2, 0x181: 2, 0x182: 4, 0x184: 8, 0x186: 16}

_TESTS = {"cmp", "cmpi", "cmpa", "tst", "btst"}
_ENDS_ROUTINE = {"rts", "rte", "jmp", "bra"}
_KEEPS_VALUE = {"cmp", "cmpi", "cmpa", "tst", "btst", "andi", "and", "ext"}
_MEM = re.compile(r"^(-?)(?:\$([0-9a-f]+))?\((a[0-7]|pc)(?:, ([ad][0-7])\.([wl]))?\)([+]?)$")
_ABS = re.compile(r"^\$([0-9a-f]+)\.[wl]$")
_IMM = re.compile(r"^#\$([0-9a-f]+)$")
_REG_D = re.compile(r"^d[0-7]$")


class Insn(NamedTuple):
    address: int
    size: int
    mnemonic: str
    width: str
    operands: tuple


class Use(NamedTuple):
    address: int
    field: int
    role: str          # read, write or test
    indexed: bool
    immediate: Optional[int]


class TableRead(NamedTuple):
    field: int
    site: int          # where the ID was loaded
    access: int        # the instruction that used it
    kind: str          # table (indexed read), identity (compared with a literal ID), call
    base: Optional[int]
    scale: int
    width: str
    immediate: Optional[int] = None
    callee: Optional[int] = None
    argument: Optional[int] = None   # d1 at a call, usually the row size


def normalise_program(raw):
    """The program in 68000 order. MAME's export stores each 16-bit word byte-swapped."""
    def vector_ok(data):
        return 0x100000 <= int.from_bytes(data[:4], "big") <= 0x10FFFF
    if vector_ok(raw):
        return bytes(raw)
    swapped = bytearray(raw)
    swapped[0::2], swapped[1::2] = raw[1::2], raw[0::2]
    if vector_ok(swapped):
        return bytes(swapped)
    raise ValueError("the reset vector (stack pointer) is not work RAM in either byte order")


def _split_operands(text):
    parts, depth, current = [], 0, ""
    for char in text:
        if char == "," and depth == 0:
            parts.append(current.strip())
            current = ""
            continue
        depth += (char == "(") - (char == ")")
        current += char
    if current.strip():
        parts.append(current.strip())
    return tuple(parts)


def sweep(code, start=0, end=None):
    """Linear sweep from `start`; a word that is not an instruction (data) is skipped."""
    disassembler = Cs(CS_ARCH_M68K, CS_MODE_M68K_000 | CS_MODE_BIG_ENDIAN)
    end = len(code) if end is None else min(end, len(code))
    out, pc = [], start
    while pc < end:
        decoded = next(disassembler.disasm(bytes(code[pc:pc + 12]), pc, 1), None)
        if decoded is None:
            pc += 2
            continue
        name, _, width = decoded.mnemonic.partition(".")
        out.append(Insn(pc, decoded.size, name, width, _split_operands(decoded.op_str)))
        pc += decoded.size
    return out


def _field_operand(text):
    """(displacement, indexed, base register) of a (d,An) or (d,An,Xn) operand, positive displacement."""
    match = _MEM.match(text)
    if not match or match.group(3) == "pc" or match.group(1) or match.group(2) is None:
        return None
    return int(match.group(2), 16), match.group(4) is not None, match.group(3)


def field_uses(insns, fields):
    """Uses of the given offsets. An entry is a displacement, or ("a5", displacement) to match
    only that base register (the team slots are addressed from the RAM base in a5)."""
    uses = []
    for insn in insns:
        for position, text in enumerate(insn.operands):
            found = _field_operand(text)
            if not found or not (found[0] in fields or (found[2], found[0]) in fields):
                continue
            if insn.mnemonic in _TESTS:
                role = "test"
            elif position == len(insn.operands) - 1:
                role = "write"
            else:
                role = "read"
            immediate = None
            if role == "test" and insn.operands and _IMM.match(insn.operands[0]):
                immediate = int(insn.operands[0][2:], 16)
            uses.append(Use(insn.address, found[0], role, found[1], immediate))
    return uses


def summarise(uses):
    return dict(Counter((use.field, use.role) for use in uses))


def _constant(text):
    for pattern in (_ABS, _IMM):
        match = pattern.match(text)
        if match:
            return int(match.group(1), 16)
    match = _MEM.match(text)
    if match and match.group(3) == "pc" and match.group(4) is None and match.group(2):
        return int(match.group(2), 16)
    return None


def _target(text):
    """Address a jsr/bsr/jmp/bra operand names: absolute, pc-relative, or a plain address (what a
    relative branch prints as)."""
    plain = re.match(r"^\$([0-9a-f]+)$", text)
    return int(plain.group(1), 16) if plain else _constant(text)


def _sets_base(insn):
    if insn.mnemonic in ("lea", "movea") and len(insn.operands) == 2 and insn.operands[1].startswith("a"):
        value = _constant(insn.operands[0])
        if value is not None:
            return insn.operands[1], value
    return None


def _bases_before(insns, k, reach=16):
    bases = {}
    for insn in reversed(insns[max(0, k - reach):k]):
        if insn.mnemonic in _ENDS_ROUTINE:
            break
        found = _sets_base(insn)
        if found and found[0] not in bases:
            bases[found[0]] = found[1]
    return bases


def _small_constant(insn):
    """(register, value) when the instruction loads a small literal into a data register."""
    if insn.mnemonic in ("moveq", "move") and len(insn.operands) == 2 and _REG_D.match(insn.operands[1]):
        match = _IMM.match(insn.operands[0])
        if match:
            return insn.operands[1], int(match.group(1), 16)
    return None


def _follow(insns, k, field, window):
    load = insns[k]
    reg = load.operands[-1]
    scale, bases, pointers, found = PREMULTIPLIED.get(field, 1), _bases_before(insns, k), {}, []
    constants = {}

    def note(insn, kind, base, width=None, **extra):
        found.append(TableRead(field, load.address, insn.address, kind, base, scale,
                               width or insn.width, **extra))

    for insn in insns[k + 1:k + 1 + window]:
        for text in insn.operands:
            match = _MEM.match(text)
            if not match:
                continue
            area, index = match.group(3), match.group(4)
            if index == reg:
                if area == "pc":
                    base = int(match.group(2), 16)
                elif area in bases:
                    base = bases[area] + int(match.group(2) or "0", 16)
                else:
                    base = None
                note(insn, "table", base)
            elif area in pointers:
                base, pointer_scale = pointers.pop(area)
                found.append(TableRead(field, load.address, insn.address, "table", base,
                                       pointer_scale, insn.width))
        mnemonic, ops = insn.mnemonic, insn.operands
        if (loaded := _small_constant(insn)) and loaded[0] != reg:
            constants[loaded[0]] = loaded[1]
        if mnemonic == "adda" and ops[0] == reg and ops[1].startswith("a"):
            pointers[ops[1]] = (bases.get(ops[1]), scale)
        if (based := _sets_base(insn)):
            bases[based[0]] = based[1]
            pointers.pop(based[0], None)
        if mnemonic in ("cmp", "cmpi") and ops[-1] == reg and _IMM.match(ops[0]):
            note(insn, "identity", None, immediate=int(ops[0][2:], 16))
        if mnemonic in ("jsr", "bsr"):
            note(insn, "call", bases.get("a0"), callee=_constant(ops[0]), argument=constants.get("d1"))
            break
        if mnemonic in _ENDS_ROUTINE:
            break
        if len(ops) == 2 and ops[1] == reg:
            if mnemonic == "add" and ops[0] == reg:
                scale *= 2
            elif mnemonic in ("lsl", "asl") and _IMM.match(ops[0]):
                scale <<= int(ops[0][2:], 16)
            elif mnemonic in ("mulu", "muls") and _IMM.match(ops[0]):
                scale *= int(ops[0][2:], 16)
            elif mnemonic not in _KEEPS_VALUE:
                break
        elif ops and ops[-1] == reg and mnemonic not in _KEEPS_VALUE:
            break
    return found


def table_reads(insns, uses, window=30):
    position = {insn.address: k for k, insn in enumerate(insns)}
    reads = []
    for use in uses:
        insn = insns[position[use.address]]
        if use.role == "read" and not use.indexed and _REG_D.match(insn.operands[-1]):
            reads.extend(_follow(insns, position[use.address], use.field, window))
    return reads


class PointerUse(NamedTuple):
    load: int           # the instruction that loaded the pointer from the object
    address: int        # the instruction that used it
    displacement: int   # offset from the pointer's target (the load's own offset is not added)
    role: str           # read, write, test, address (formed from it with lea), or call (made while it is held)
    indexed: bool       # an index was added to the pointer or used in the operand, so the offset is a base
    width: str
    callee: Optional[int] = None   # for a call: the routine, which may read what the register points to


def pointer_uses(insns, fields, window=60):
    """Uses of the data a fighter object points to. An object holds a pointer at each offset in
    `fields` (+$1A6 is its data block, which creation fills with one row per ID); this follows the
    address register the pointer is loaded into and lists every operand that reaches through it,
    also through an address made from it with lea or copied to another register. Tracking ends at
    a return or jump, when a register is loaded with something else, or after `window` instructions."""
    uses = []
    for k, load in enumerate(insns):
        if load.mnemonic not in ("movea", "lea") or len(load.operands) != 2 or not load.operands[1].startswith("a"):
            continue
        found = _field_operand(load.operands[0])
        if not found or found[1]:
            continue
        # a pointer stored in the object is loaded with movea (+$1A6); the address of a slot in
        # the work RAM base is formed with lea and named with its register (("a5", 0x2C24))
        if load.mnemonic == "movea" and found[0] not in fields:
            continue
        if load.mnemonic == "lea" and (found[2], found[0]) not in fields:
            continue
        aliases = {load.operands[1]: (0, False)}
        for insn in insns[k + 1:k + 1 + window]:
            ops = insn.operands
            for position, text in enumerate(ops):
                match = _MEM.match(text)
                if not match or match.group(3) not in aliases:
                    continue
                bias, indexed = aliases[match.group(3)]
                if match.group(1):
                    continue
                displacement = bias + int(match.group(2) or "0", 16)
                if insn.mnemonic == "lea":
                    role = "address"
                elif insn.mnemonic in _TESTS:
                    role = "test"
                else:
                    role = "write" if position == len(ops) - 1 else "read"
                uses.append(PointerUse(load.address, insn.address, displacement, role,
                                       indexed or match.group(4) is not None, insn.width))
                if insn.mnemonic == "lea" and ops[-1].startswith("a"):
                    aliases[ops[-1]] = (displacement, indexed)
            if insn.mnemonic in ("jsr", "bsr") and ops:
                for bias, indexed in aliases.values():
                    uses.append(PointerUse(load.address, insn.address, bias, "call", indexed, insn.width,
                                           _target(ops[0])))
            if insn.mnemonic == "movea" and len(ops) == 2 and ops[0] in aliases:
                aliases[ops[1]] = aliases[ops[0]]
            elif insn.mnemonic in ("adda", "add", "addq") and len(ops) == 2 and ops[1] in aliases:
                bias, indexed = aliases[ops[1]]
                if _IMM.match(ops[0]):
                    aliases[ops[1]] = (bias + int(ops[0][2:], 16), indexed)
                else:
                    aliases[ops[1]] = (bias, True)
            elif insn.mnemonic in ("movea", "lea", "move") and ops and ops[-1] in aliases \
                    and not (insn.mnemonic == "lea" and _MEM.match(ops[0]) and _MEM.match(ops[0]).group(3) in aliases):
                del aliases[ops[-1]]
            if insn.mnemonic in _ENDS_ROUTINE or not aliases:
                break
    return uses


class LookupCall(NamedTuple):
    address: int            # the call
    callee: int
    base: Optional[int]     # the table passed in the base register, when set just before
    size: Optional[int]     # the row size passed in the size register, when set just before


def lookup_calls(insns, callees, base_reg="a0", size_reg="d0", reach=8):
    """Calls to routines that pick a row for the caller (the routine at $25C70 sets the frame
    pointer to `table + mapped ID * row size`), with the table and row size the caller loaded
    into the registers just before. One call per action means one table per action, so the
    list is the directory of what is looked up by ID. The search back stops at a return or jump."""
    calls = []
    for k, insn in enumerate(insns):
        if insn.mnemonic not in ("jsr", "bsr", "jmp", "bra") or not insn.operands:
            continue
        callee = _target(insn.operands[0])
        if callee not in callees:
            continue
        base = size = None
        for before in reversed(insns[max(0, k - reach):k]):
            if before.mnemonic in _ENDS_ROUTINE:
                break
            if base is None and before.mnemonic == "lea" and before.operands[-1] == base_reg:
                base = _constant(before.operands[0])
            loaded = _small_constant(before)
            if size is None and loaded and loaded[0] == size_reg:
                size = loaded[1]
        calls.append(LookupCall(insn.address, callee, base, size))
    return calls


# --- the banked window, the palettes and the frame records (ticket 28, research 2.9) ------------
# The cartridge maps $200000-$2FFFFF onto one megabyte of the program file chosen by two registers.
# The palette copy routines ($003D6C, $0040BA) select a bank with `(n + 1) ror 4 & $7000` into the
# word at $2FFFF2 and a zero byte into $2FFFF0, then restore n = 2 (the state the rest of the game runs
# in); the file offset of the window is then (n + 2) megabytes, which puts the palette header word of
# every fighter on its own number.
WINDOW = 0x200000
WINDOW_END = 0x300000
POINTER_TABLE_MIN_ROWS = 8     # rows of window pointers that make a table a pointer table
RECORD_TABLE_MIN_ROWS = 30     # self-contained rows that make a table a record table
SMALL_BYTE = 0x20              # a sprite entry opens with two bytes below this
DEFAULT_SELECTOR = 2
PALETTE_SELECTOR = 3
PALETTE_TABLE = 0x262538
PALETTE_BYTES = 0x20


def window_file_offset(address, selector=DEFAULT_SELECTOR):
    """File offset of an address in the banked window while the bank selector is `selector`."""
    return (selector + 2) * 0x100000 + (address - WINDOW)


def fighter_palette_number(fighter, colour, mode=0):
    """Palette number the routine at $0034F6 passes in d1: ID * $80 + colour * $10 + mode + $100."""
    return fighter * 0x80 + colour * 0x10 + mode + 0x100


def portrait_palette_number(fighter):
    """Palette number the routine at $0034DC passes in d1: ID * $40 + $1300."""
    return fighter * 0x40 + 0x1300


def palette_file_offset(number):
    """Where the copy routines read a palette: `$262538 + number * $20` under the palette bank."""
    return window_file_offset(PALETTE_TABLE + number * PALETTE_BYTES, PALETTE_SELECTOR)


def read_palette(code, number):
    """(header word, 15 colour words): the copy routines skip the first word, which is the number itself."""
    at = palette_file_offset(number)
    words = struct.unpack(">16H", code[at:at + PALETTE_BYTES])
    return words[0], tuple(words[1:])


class PaletteRow(NamedTuple):
    number: int
    offset: int
    header_ok: bool     # the header word is the palette's own number
    uniform: bool        # all fifteen colours are the same word (an unused slot)


def palette_row(code, number):
    header, values = read_palette(code, number)
    return PaletteRow(number, palette_file_offset(number), header == number,
                      len(set(values)) == 1)


def palette_block(code, fighter, colours=8, palettes=8, mode=0, first_colour=0):
    """The palettes the fighter routine copies: `palettes` slots from each of `colours` colour sets."""
    rows = []
    for colour in range(first_colour, first_colour + colours):
        first = fighter_palette_number(fighter, colour, mode)
        rows.extend(palette_row(code, number) for number in range(first, first + palettes))
    return rows


# $FD opens a box; $FB..$F8 open commands (movement or sound, not decoded); all take 6 bytes
_SIX_BYTE_OPCODES = (0xFD, 0xFB, 0xFA, 0xF9, 0xF8)


def _script_unit(buf, at):
    """Size of the unit at `at`: a 2-byte marker ($FE00, $FF00), a 6-byte box or command ($FD, $FB..$F8
    and an operand) or a 6-byte sprite entry (two small bytes, a tile number, an attribute word)."""
    if at + 1 >= len(buf):
        return None
    first, second = buf[at], buf[at + 1]
    if first in (0xFE, 0xFF) and second == 0:
        return 2
    if first in _SIX_BYTE_OPCODES:
        return 6
    if first < SMALL_BYTE and second < SMALL_BYTE:
        return 6
    return None


def script_units(buf, start, stop):
    """Walk the frame script from `start` until `stop`: (start of each unit, where it ended, whether it ended
    on a known unit rather than on a byte it does not know). The grammar is read off the data, not off the
    routine that runs it, so a stop is a hint and not a verdict."""
    units, at = [], start
    while at < stop:
        size = _script_unit(buf, at)
        if size is None:
            return units, at, False
        units.append(at)
        at += size
    return units, at, True


class FrameTable(NamedTuple):
    table: int
    size: int
    pointer_rows: int           # rows made only of longs that point into the window
    self_contained_rows: int    # rows whose script ends exactly at the row's end
    kind: str                   # pointers, records or windows


def classify_frame_table(code, table, size, rows=36):
    """What the 36 rows of `table + ID * size` are: rows of pointers, self-contained script records, or
    windows cut through one contiguous script (a row then starts or ends inside an entry)."""
    at = window_file_offset(table)
    data = code[at:at + rows * size + 16]
    pointer_rows = self_contained = 0
    for row in range(rows):
        begin = row * size
        if size % 4 == 0 and all(WINDOW <= int.from_bytes(data[begin + k:begin + k + 4], "big") < WINDOW_END
                                 for k in range(0, size, 4)):
            pointer_rows += 1
        _, end, clean = script_units(data, begin, begin + size)
        if clean and end == begin + size:
            self_contained += 1
    kind = "pointers" if pointer_rows >= POINTER_TABLE_MIN_ROWS else "records" if self_contained >= RECORD_TABLE_MIN_ROWS else "windows"
    return FrameTable(table, size, pointer_rows, self_contained, kind)


def routine_start(insns, address):
    """First instruction after the last rts/rte/jmp/bra before `address` (a heuristic)."""
    start = insns[0].address
    for insn in insns:
        if insn.address >= address:
            break
        if insn.mnemonic in _ENDS_ROUTINE:
            start = insn.address + insn.size
    return start


def _write_reports(insns, uses, reads, out_dir):
    by_address = {insn.address: insn for insn in insns}
    with open(out_dir / "uses.tsv", "w") as out:
        out.write("address\tfield\trole\tindexed\timmediate\troutine\ttext\n")
        for use in uses:
            insn = by_address[use.address]
            immediate = "" if use.immediate is None else f"{use.immediate:X}"
            out.write(f"{use.address:06X}\t{use.field:X}\t{use.role}\t{int(use.indexed)}\t{immediate}\t"
                      f"{routine_start(insns, use.address):06X}\t{insn.mnemonic}.{insn.width} {','.join(insn.operands)}\n")
    with open(out_dir / "tables.tsv", "w") as out:
        out.write("field\tsite\taccess\tkind\tbase\tscale\twidth\timmediate\tcallee\targument\n")
        for read in reads:
            fmt = lambda value: "" if value is None else f"{value:X}"  # noqa: E731
            out.write(f"{read.field:X}\t{read.site:06X}\t{read.access:06X}\t{read.kind}\t{fmt(read.base)}\t"
                      f"{read.scale:X}\t{read.width}\t{fmt(read.immediate)}\t{fmt(read.callee)}\t{fmt(read.argument)}\n")


def _write_through(insns, through, out_dir):
    by_address = {insn.address: insn for insn in insns}
    with open(out_dir / "through.tsv", "w") as out:
        out.write("address\tload\tdisplacement\trole\tindexed\twidth\tcallee\troutine\ttext\n")
        for use in through:
            insn = by_address[use.address]
            callee = "" if use.callee is None else f"{use.callee:X}"
            out.write(f"{use.address:06X}\t{use.load:06X}\t{use.displacement:X}\t{use.role}\t{int(use.indexed)}\t"
                      f"{use.width}\t{callee}\t{routine_start(insns, use.address):06X}\t{insn.mnemonic}.{insn.width} {','.join(insn.operands)}\n")


def _write_lookups(insns, calls, out_dir):
    fmt = lambda value: "" if value is None else f"{value:X}"  # noqa: E731
    with open(out_dir / "lookups.tsv", "w") as out:
        out.write("call\tcallee\tbase\tsize\troutine\n")
        for call in calls:
            out.write(f"{call.address:06X}\t{call.callee:X}\t{fmt(call.base)}\t{fmt(call.size)}\t"
                      f"{routine_start(insns, call.address):06X}\n")


def _write_records(code, fighter, calls, out_dir):
    """palettes.tsv for the fighter (his colour sets and the portrait set) and, from the lookup calls,
    frame-tables.tsv with what the rows of each table are and where the fighter's row starts."""
    sets = [(f"colour {colour}", palette_block(code, fighter, colours=1, palettes=8, first_colour=colour))
            for colour in range(8)]
    first = portrait_palette_number(fighter)
    sets.append(("portrait", [palette_row(code, number) for number in range(first, first + 8)]))
    with open(out_dir / "palettes.tsv", "w") as out:
        out.write("set\tnumber\toffset\theader_ok\tuniform\n")
        for name, rows in sets:
            for row in rows:
                out.write(f"{name}\t{row.number:X}\t{row.offset:X}\t{int(row.header_ok)}\t{int(row.uniform)}\n")
    tables = {}
    for call in calls:
        if call.base is not None and call.size is not None:
            tables.setdefault((call.base, call.size), []).append(call.address)
    summaries = []
    if not tables:
        return sets, summaries
    with open(out_dir / "frame-tables.tsv", "w") as out:
        out.write("table\tsize\tkind\tpointer_rows\tself_contained_rows\tfighter_row\tcalls\n")
        for (table, size), sites in sorted(tables.items()):
            summary = classify_frame_table(code, table, size)
            summaries.append(summary)
            row = window_file_offset(table + fighter * size)
            out.write(f"{table:X}\t{size:X}\t{summary.kind}\t{summary.pointer_rows}\t"
                      f"{summary.self_contained_rows}\t{row:X}\t{len(sites)}\n")
    return sets, summaries


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("program", type=Path)
    parser.add_argument("out_dir", type=Path)
    parser.add_argument("--end", type=lambda text: int(text, 0), default=0x80000,
                        help="stop the sweep here (the code in the SVC program ends at 0x80000; what follows is data)")
    parser.add_argument("--also", default="", help="more offsets to follow, comma separated; BASE:OFFSET limits one to a register, e.g. 0x70,a5:0x2c34")
    parser.add_argument("--range", dest="span", default="",
                        help="keep only uses in START:END (hex or decimal), e.g. 0x17C00:0x17F00")
    parser.add_argument("--through", default="",
                        help="pointers to follow, comma separated; writes through.tsv with every use through them. "
                             "OFFSET is a pointer stored in the fighter object (0x1a6: the data block creation fills); "
                             "BASE:OFFSET is the address of a slot in the work RAM base, e.g. a5:0x2c24 (team slot)")
    parser.add_argument("--lookup", default="",
                        help="addresses of routines that pick a row by ID for their caller, comma separated "
                             "(0x25c70,0x25c86: the frame pointer); writes lookups.tsv with each call, the table "
                             "and the row size passed (a0 and d0)")
    parser.add_argument("--records", type=lambda text: int(text, 0), default=None, metavar="FIGHTER",
                        help="read what the program holds for this fighter ID (0x13: Guile): writes palettes.tsv "
                             "(his colour sets and the portrait set) and, with --lookup, frame-tables.tsv "
                             "(what the rows of each looked-up table are)")
    args = parser.parse_args(argv)
    if "private" not in args.out_dir.resolve().parts:
        parser.error("OUT_DIR must be under private/: the reports carry game disassembly")
    code = normalise_program(args.program.read_bytes())
    insns = sweep(code, 0, args.end)
    fields = set(ID_FIELDS)
    for item in filter(None, args.also.split(",")):
        base, _, offset = item.rpartition(":")
        fields.add((base, int(offset, 0)) if base else int(offset, 0))
    uses = field_uses(insns, fields)
    if args.span:
        low, high = (int(item, 0) for item in args.span.split(":"))
        uses = [use for use in uses if low <= use.address < high]
    reads = table_reads(insns, uses)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    _write_reports(insns, uses, reads, args.out_dir)
    if args.through:
        pointers = set()
        for item in filter(None, args.through.split(",")):
            base, _, offset = item.rpartition(":")
            pointers.add((base, int(offset, 0)) if base else int(offset, 0))
        through = pointer_uses(insns, pointers)
        if args.span:
            through = [use for use in through if low <= use.address < high]
        _write_through(insns, through, args.out_dir)
        print(f"{len(through)} uses through the pointer at "
              f"{', '.join(sorted(f'{p[0]}:+${p[1]:X}' if isinstance(p, tuple) else f'+${p:X}' for p in pointers))}, "
              f"in {len({routine_start(insns, use.address) for use in through})} routines")
    if args.lookup:
        calls = lookup_calls(insns, {int(item, 0) for item in args.lookup.split(",") if item})
        _write_lookups(insns, calls, args.out_dir)
        print(f"{len(calls)} calls to the lookup routines, {len({call.base for call in calls if call.base})} distinct tables")
    if args.records is not None:
        sets, summaries = _write_records(code, args.records, calls if args.lookup else [], args.out_dir)
        real = sum(1 for _, rows in sets for row in rows if row.header_ok and not row.uniform)
        print(f"fighter ${args.records:02X}: {real} of {sum(len(rows) for _, rows in sets)} palettes in the copied "
              f"sets carry colours; frame tables by kind: {dict(Counter(item.kind for item in summaries))}")
    print(f"{len(insns)} instructions swept, {len(uses)} uses, {len(reads)} followed reads")
    for (field, role), count in sorted(summarise(uses).items()):
        print(f"  +${field:X} {role}: {count}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
