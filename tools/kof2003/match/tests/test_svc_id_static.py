"""Static reader inventory for SVC Chaos fighter IDs (wayfinder ticket 28).

The code here is invented 68000 machine code, not game bytes.
"""
import pytest

pytest.importorskip("capstone")

from match.svc_id_static import (  # noqa: E402
    COMMAND_ROLES, COMMAND_TABLES, HOLD_SELECTOR, Insn, LookupCall, _write_records, fighter_palette_number, field_uses,
    hold_record, hold_table, lookup_calls, normalise_program, palette_block, palette_file_offset, pointer_uses,
    portrait_palette_number, read_command_targets, read_fighter_animation_tables, read_palette, runner_after,
    summarise, sweep, table_reads, window_file_offset)

# moveq #0,d0 / move.b $1d6(a4),d0 / lea $1e(pc),a0 / add.w d0,d0 / move.w (a0,d0.w),d0 / rts
JUMP_TABLE = bytes.fromhex("7000" "102c01d6" "41fa0016" "d040" "30300000" "4e75")
# moveq #0,d2 / move.b $71(a4),d2 / lea $a65ba.l,a0 / move.b (a0,d2.w),d2 / rts
BYTE_TABLE = bytes.fromhex("7400" "142c0071" "41f9000a65ba" "14302000" "4e75")
# move.b $1d6(a4),d0 / mulu.w #$90,d0 / lea $1000.l,a0 / adda.l d0,a0 / move.l (a0),d1 / rts
ROW_TABLE = bytes.fromhex("102c01d6" "c0fc0090" "41f900001000" "d1c0" "2210" "4e75")


def test_a_program_stored_with_swapped_bytes_is_put_right():
    right = bytes.fromhex("0010f300") + bytes(4)
    swapped = bytes.fromhex("1000" "00f3") + bytes(4)
    assert normalise_program(right) == right
    assert normalise_program(swapped) == right


def test_a_file_that_is_neither_order_is_refused():
    with pytest.raises(ValueError, match="reset vector"):
        normalise_program(bytes.fromhex("deadbeef") + bytes(4))


def test_the_sweep_gives_each_instruction_its_address_width_and_operands():
    insns = sweep(JUMP_TABLE)
    assert [i.address for i in insns] == [0, 2, 6, 10, 12, 16]
    assert insns[1] == Insn(2, 4, "move", "b", ("$1d6(a4)", "d0"))
    assert insns[2].operands == ("$1e(pc)", "a0")


def test_the_sweep_skips_a_word_that_is_not_an_instruction():
    insns = sweep(bytes.fromhex("4e75" "0048" "4e75"))
    assert [i.address for i in insns] == [0, 4]


def test_a_use_of_a_field_is_a_read_a_write_or_a_test():
    code = bytes.fromhex("122c0071" "19410071" "0c2c001a01d6" "082b00060077")
    uses = field_uses(sweep(code), {0x71, 0x77, 0x1D6})
    assert [(u.address, u.field, u.role) for u in uses] == [
        (0, 0x71, "read"), (4, 0x71, "write"), (8, 0x1D6, "test"), (14, 0x77, "test")]
    assert uses[2].immediate == 0x1A


def test_an_absolute_address_is_not_a_field_use_but_an_indexed_displacement_is():
    # move.b $71.w,d0 (absolute address) and move.b $71(a4,d1.w),d0 (8-bit displacement, indexed)
    uses = field_uses(sweep(bytes.fromhex("10380071" "10341071")), {0x71})
    assert [(u.address, u.indexed) for u in uses] == [(4, True)]


def test_a_jump_table_indexed_by_the_id_is_found_with_its_scale():
    insns = sweep(JUMP_TABLE)
    (read,) = table_reads(insns, field_uses(insns, {0x1D6}))
    assert (read.field, read.base, read.scale, read.width) == (0x1D6, 0x1E, 2, "w")
    assert read.site == 2 and read.access == 12 and read.kind == "table"


def test_a_byte_table_at_an_absolute_address_has_scale_one():
    insns = sweep(BYTE_TABLE)
    (read,) = table_reads(insns, field_uses(insns, {0x71}))
    assert (read.base, read.scale, read.width) == (0xA65BA, 1, "b")


def test_a_row_table_reached_by_multiplying_and_adding_to_a_pointer():
    insns = sweep(ROW_TABLE)
    (read,) = table_reads(insns, field_uses(insns, {0x1D6}))
    assert (read.base, read.scale, read.width) == (0x1000, 0x90, "l")


def test_tracking_stops_when_the_register_is_loaded_with_something_else():
    # move.b $71(a4),d0 / moveq #1,d0 / lea $1000.l,a0 / move.b (a0,d0.w),d1 / rts
    code = bytes.fromhex("102c0071" "7001" "41f900001000" "12300000" "4e75")
    insns = sweep(code)
    assert table_reads(insns, field_uses(insns, {0x71})) == []


def test_a_comparison_of_the_loaded_id_with_a_literal_is_an_identity_test():
    # move.b $1d6(a4),d0 / cmpi.b #$13,d0 / beq.b +2 / rts
    code = bytes.fromhex("102c01d6" "0c000013" "6702" "4e75")
    insns = sweep(code)
    (read,) = table_reads(insns, field_uses(insns, {0x1D6}))
    assert (read.kind, read.immediate) == ("identity", 0x13)


def test_a_call_that_receives_the_id_reports_its_table_and_row_size():
    # lea $1000.l,a0 / move.w $70(a4),d0 / moveq #$40,d1 / jsr $2000.l
    code = bytes.fromhex("41f900001000" "302c0070" "7240" "4eb900002000")
    insns = sweep(code)
    (read,) = table_reads(insns, field_uses(insns, {0x70}))
    assert (read.kind, read.base, read.callee, read.argument) == ("call", 0x1000, 0x2000, 0x40)


def test_a_premultiplied_id_word_indexes_with_its_scale_already_applied():
    # lea $1000.l,a0 / move.w $182(a4),d0 / move.l (a0,d0.w),d1
    insns = sweep(bytes.fromhex("41f900001000" "302c0182" "22300000"))
    (read,) = table_reads(insns, field_uses(insns, {0x182}))
    assert (read.base, read.scale, read.width) == (0x1000, 4, "l")


def test_a_field_can_be_limited_to_one_base_register():
    # move.b $2c34(a5),d1 and move.b $2c34(a4),d1
    insns = sweep(bytes.fromhex("122d2c34" "122c2c34"))
    assert [u.address for u in field_uses(insns, {("a5", 0x2C34)})] == [0]
    assert [u.address for u in field_uses(insns, {0x2C34})] == [0, 4]


def test_the_summary_counts_uses_by_field_and_role():
    code = bytes.fromhex("122c0071" "19410071" "0c2c001a01d6")
    uses = field_uses(sweep(code), {0x71, 0x1D6})
    assert summarise(uses) == {(0x71, "read"): 1, (0x71, "write"): 1, (0x1D6, "test"): 1}


# --- a pointer stored in the fighter object (ticket 28: the data block at +$1A6) ---------------

def test_a_row_read_through_a_pointer_loaded_from_the_object_is_found_with_its_offset():
    # movea.l $1a6(a4),a0 / move.b $a2(a0),d0 / rts
    insns = sweep(bytes.fromhex("206c01a6" "102800a2" "4e75"))
    (use,) = pointer_uses(insns, {0x1A6})
    assert (use.load, use.address, use.displacement, use.role, use.width) == (0, 4, 0xA2, "read", "b")


def test_a_write_and_a_test_through_the_pointer_are_told_apart():
    # movea.l $1a6(a4),a0 / move.b #$10,$79(a0) / tst.b $1be(a0) / move.l (a0),d0
    code = bytes.fromhex("206c01a6" "117c00100079" "4a2801be" "2010")
    uses = pointer_uses(sweep(code), {0x1A6})
    assert [(u.displacement, u.role) for u in uses] == [(0x79, "write"), (0x1BE, "test"), (0, "read")]


def test_an_address_made_from_the_pointer_is_followed_and_keeps_its_offset():
    # movea.l $1a6(a4),a0 / lea $a2(a0),a1 / move.b $2(a1),d0
    uses = pointer_uses(sweep(bytes.fromhex("206c01a6" "43e800a2" "10290002")), {0x1A6})
    assert [(u.displacement, u.role) for u in uses] == [(0xA2, "address"), (0xA4, "read")]


def test_adding_an_index_to_the_pointer_marks_what_follows_as_indexed():
    # movea.l $1a6(a4),a0 / adda.w d3,a0 / move.b $a2(a0),d0
    uses = pointer_uses(sweep(bytes.fromhex("206c01a6" "d0c3" "102800a2")), {0x1A6})
    assert [(u.displacement, u.indexed) for u in uses] == [(0xA2, True)]


def test_the_pointer_is_no_longer_followed_after_a_return_or_when_the_register_is_reloaded():
    # movea.l $1a6(a4),a0 / rts / move.b $a2(a0),d0   and   movea.l $1a6(a4),a0 / lea $1000.l,a0 / move.b $a2(a0),d0
    assert pointer_uses(sweep(bytes.fromhex("206c01a6" "4e75" "102800a2")), {0x1A6}) == []
    assert pointer_uses(sweep(bytes.fromhex("206c01a6" "41f900001000" "102800a2")), {0x1A6}) == []


def test_the_address_of_a_slot_in_the_work_ram_base_is_followed_like_a_pointer():
    # lea $2c24(a5),a0 / move.b $c(a0),d0 / tst.b $3(a0)    (the team slot: ID at +$0C, member index at +$03)
    insns = sweep(bytes.fromhex("41ed2c24" "1028000c" "4a280003"))
    uses = pointer_uses(insns, {("a5", 0x2C24)})
    assert [(u.displacement, u.role) for u in uses] == [(0xC, "read"), (3, "test")]
    assert pointer_uses(insns, {("a5", 0x2C48)}) == []
    assert pointer_uses(insns, {0x2C24}) == []


# --- routines that look a row up for the caller (ticket 28: frames and sound by ID) ---------------

def test_a_call_to_a_lookup_routine_reports_the_table_and_the_row_size_it_passes():
    # lea $251910.l,a0 / move.w #$10,d0 / jsr $25c70.l   and a call to another routine, left out:
    # lea $2527b0.l,a0 / moveq #$c,d0 / jsr $25c86.l
    code = bytes.fromhex("41f900251910" "303c0010" "4eb900025c70"
                         "41f9002527b0" "700c" "4eb900025c86")
    calls = lookup_calls(sweep(code), {0x25C70})
    assert [(c.address, c.callee, c.base, c.size) for c in calls] == [(0xA, 0x25C70, 0x251910, 0x10)]


def test_a_lookup_call_with_the_table_or_size_not_set_just_before_it_is_still_listed():
    # move.w #$10,d0 / jsr $25c70.l  (the table was set by the caller's caller)
    (call,) = lookup_calls(sweep(bytes.fromhex("303c0010" "4eb900025c70")), {0x25C70})
    assert (call.base, call.size) == (None, 0x10)


def test_the_search_for_the_table_stops_at_the_end_of_the_previous_routine():
    # lea $1000.l,a0 / rts / move.w #$10,d0 / jsr $25c70.l
    (call,) = lookup_calls(sweep(bytes.fromhex("41f900001000" "4e75" "303c0010" "4eb900025c70")), {0x25C70})
    assert call.base is None


def test_a_call_made_while_the_pointer_is_held_is_listed_with_its_target():
    # lea $2c24(a5),a1 / jsr $747bc.l / move.b $c(a1),d0
    insns = sweep(bytes.fromhex("43ed2c24" "4eb9000747bc" "1029000c"))
    uses = pointer_uses(insns, {("a5", 0x2C24)})
    assert [(u.role, u.callee, u.displacement) for u in uses] == [("call", 0x747BC, 0), ("read", None, 0xC)]


def test_a_relative_call_is_reported_with_its_target_address():
    # lea $2c24(a5),a1 / bsr.w $100 (disp $fa from the word after the opcode) / move.b $c(a1),d0
    (call, _) = pointer_uses(sweep(bytes.fromhex("43ed2c24" "610000fa" "1029000c")), {("a5", 0x2C24)})
    assert (call.role, call.callee) == ("call", 0x100)
    # move.w #$10,d0 / bsr.w $100
    (found,) = lookup_calls(sweep(bytes.fromhex("303c0010" "610000fa")), {0x100})
    assert (found.callee, found.size) == (0x100, 0x10)


# --- the banked window, the palettes and the frame records (ticket 28, research 2.9) ------------------

def test_the_banked_window_maps_to_the_file_by_the_bank_selector_the_code_writes():
    # the palette routines write (n + 1) ror 4 & $7000 to $2FFFF2: n = 3 reads the window from file $500000,
    # n = 2 (what they restore) from $400000
    assert window_file_offset(0x262538, selector=3) == 0x562538
    assert window_file_offset(0x262538) == 0x462538
    assert window_file_offset(0x200000, selector=2) == 0x400000


def test_the_palette_number_is_built_the_way_the_routine_at_0034f6_builds_it():
    assert fighter_palette_number(0x13, colour=0) == 0xA80      # ID * $80 + colour * $10 + $100
    assert fighter_palette_number(0x13, colour=1) == 0xA90
    assert fighter_palette_number(0x13, colour=1, mode=0x60) == 0xAF0
    assert portrait_palette_number(0x13) == 0x17C0              # ID * $40 + $1300, the routine at 0034DC


def test_a_palette_number_names_32_bytes_in_the_bank_after_the_default_one():
    assert palette_file_offset(0xA80) == 0x577538               # research 05: Guile's first colour set
    assert palette_file_offset(0xA90) == 0x577738
    assert palette_file_offset(0xA81) - palette_file_offset(0xA80) == 0x20


def _program_with_palette(number, header, colours):
    code = bytearray(0x600000)
    at = palette_file_offset(number)
    code[at:at + 2] = header.to_bytes(2, "big")
    for k, colour in enumerate(colours):
        code[at + 2 + 2 * k:at + 4 + 2 * k] = colour.to_bytes(2, "big")
    return bytes(code)


def test_a_palette_is_a_header_word_then_fifteen_colours():
    code = _program_with_palette(0xA80, 0x0A80, list(range(0x100, 0x10F)))
    header, colours = read_palette(code, 0xA80)
    assert header == 0xA80
    assert colours == tuple(range(0x100, 0x10F))


def test_a_palette_block_marks_the_palettes_whose_colours_are_all_the_same():
    code = bytearray(_program_with_palette(0xA80, 0x0A80, list(range(0x100, 0x10F))))
    same = palette_file_offset(0xA81)
    code[same:same + 2] = (0xA81).to_bytes(2, "big")
    for k in range(15):
        code[same + 2 + 2 * k:same + 4 + 2 * k] = (0x1234).to_bytes(2, "big")
    rows = palette_block(bytes(code), fighter=0x13, colours=1, palettes=2)
    assert [(row.number, row.offset, row.header_ok, row.uniform) for row in rows] == [
        (0xA80, 0x577538, True, False), (0xA81, 0x577558, True, True)]


# --- the hold tables the frame pointer names (ticket 28, research 2.10) --------------------------------

def test_the_runners_read_the_hold_tables_with_the_bank_that_maps_the_window_onto_itself():
    # the runners write n = 0 to the bank selector: the window then reads file $200000, so a table's file
    # offset is its own address
    assert window_file_offset(0x2A1234, HOLD_SELECTOR) == 0x2A1234


def test_a_hold_record_is_two_offsets_an_animation_number_and_flags():
    # x: bit 7 picks which of the two is drawn over the other, bit 6 the sign, six bits of magnitude in units of 4;
    # y: bit 7 the facing, bit 6 the sign; then a word of 7 flag bits over a 9-bit animation number
    record = hold_record(bytes.fromhex("d3" "90" "87a8"))
    assert (record.x, record.y, record.layer, record.facing) == (-76, 64, True, True)
    assert (record.animation, record.flags, record.last) == (0x1A8, 0x43, True)
    plain = hold_record(bytes.fromhex("13" "4a" "01a8"))
    assert (plain.x, plain.y, plain.layer, plain.facing, plain.flags, plain.last) == (76, -40, False, False, 0, False)


def _hold_program(table, size, rows):
    program = bytearray(table + 36 * size + 16)
    for fighter, row in enumerate(rows):
        program[table + fighter * size:table + (fighter + 1) * size] = row
    return bytes(program)


def test_a_hold_table_has_one_row_of_records_per_fighter_and_the_last_record_closes_it():
    open_row = bytes.fromhex("13000001" "13000001")
    closed = bytes.fromhex("13000001" "13008001")
    rows = [closed] * 36
    rows[5] = open_row
    rows[0x13] = bytes.fromhex("14000002" "14008002")
    summary = hold_table(_hold_program(0x250000, 8, rows), 0x250000, 8, fighter=0x13)
    assert (summary.table, summary.size, summary.records) == (0x250000, 8, 2)
    assert summary.closed_rows == 35
    assert (summary.fighter_offset, summary.fighter_closed) == (0x250000 + 0x13 * 8, True)
    assert summary.fighter_distinct and not summary.fighter_as_id0
    assert summary.flags == {0, 0x40}


def test_a_fighter_row_equal_to_another_fighters_is_not_distinct():
    rows = [bytes.fromhex("13008001")] * 36
    summary = hold_table(_hold_program(0x250000, 4, rows), 0x250000, 4, fighter=0x13)
    assert not summary.fighter_distinct and summary.fighter_as_id0


# lea $2a0000.l,a0 / moveq #$10,d0 / jsr $25c70.l / move.l #$12,(a4) / jsr $26e96.l
HELD = bytes.fromhex("41f9002a0000" "7010" "4eb900025c70" "28bc00000012" "4eb900026e96")


def test_the_runner_that_reads_the_pointer_after_a_lookup_is_the_first_one_called():
    insns = sweep(HELD)
    (call,) = lookup_calls(insns, {0x25C70})
    assert runner_after(insns, call.address, {0x26E96: "opponent frame"}) == "opponent frame"


def test_a_pointer_replaced_before_any_runner_is_reported_as_overwritten():
    # lea $2a0000.l,a0 / moveq #$10,d0 / jsr $25c86.l / move.l #$1000,$c2(a4) / jsr $26e96.l
    insns = sweep(bytes.fromhex("41f9002a0000" "7010" "4eb900025c86" "297c0000100000c2" "4eb900026e96"))
    (call,) = lookup_calls(insns, {0x25C86})
    assert runner_after(insns, call.address, {0x26E96: "opponent frame"}) == "overwritten"


def test_no_runner_is_reported_when_the_next_lookup_comes_first():
    insns = sweep(HELD[:14] + HELD[:14])
    first, _ = lookup_calls(insns, {0x25C70})
    assert runner_after(insns, first.address, {0x26E96: "opponent frame"}, lookups={0x25C70}) is None


def test_the_walk_after_a_lookup_ends_at_a_return():
    # lea / moveq / jsr $25c70.l / rts / jsr $26e96.l   (the runner belongs to the next routine)
    insns = sweep(HELD[:14] + bytes.fromhex("4e75") + HELD[-6:])
    (call,) = lookup_calls(insns, {0x25C70})
    assert runner_after(insns, call.address, {0x26E96: "opponent frame"}) is None


def test_a_jump_to_a_runner_counts_and_any_other_jump_ends_the_walk():
    # lea / moveq / jsr $25c70.l / jmp $26e96.l       and the same with jmp $1000.l before the runner
    jump = bytes.fromhex("4ef900026e96")
    insns = sweep(HELD[:14] + jump)
    (call,) = lookup_calls(insns, {0x25C70})
    assert runner_after(insns, call.address, {0x26E96: "opponent frame"}) == "opponent frame"
    insns = sweep(HELD[:14] + bytes.fromhex("4ef900001000") + HELD[-6:])
    (call,) = lookup_calls(insns, {0x25C70})
    assert runner_after(insns, call.address, {0x26E96: "opponent frame"}) is None


def test_a_jump_skipped_by_an_earlier_conditional_branch_does_not_end_the_walk():
    # lea / moveq / jsr $25c70.l / beq.b +6 / jmp $1000.l / jsr $26e96.l   (the escape check jumps away, the
    # hold goes on below)
    insns = sweep(HELD[:14] + bytes.fromhex("6706" "4ef900001000") + HELD[-6:])
    (call,) = lookup_calls(insns, {0x25C70})
    assert runner_after(insns, call.address, {0x26E96: "opponent frame"}) == "opponent frame"


def test_when_the_state_yields_the_walk_goes_on_at_the_continuation_it_stored():
    # 0: lea / moveq / jsr $25c70.l / move.l #$18,(a4) / bra.w $1000 / 18: jsr $26e96.l
    insns = sweep(HELD[:14] + bytes.fromhex("28bc00000018" "60000fe8") + HELD[-6:])
    (call,) = lookup_calls(insns, {0x25C70})
    assert insns[-1].address == 0x18
    assert runner_after(insns, call.address, {0x26E96: "opponent frame"}) == "opponent frame"


def test_reading_or_testing_the_pointer_is_not_overwriting_it():
    # lea / moveq / jsr $25c70.l / tst.l $c2(a4) / movea.l $c2(a4),a0 / jsr $26e96.l
    insns = sweep(HELD[:14] + bytes.fromhex("4aac00c2" "206c00c2") + HELD[-6:])
    (call,) = lookup_calls(insns, {0x25C70})
    assert runner_after(insns, call.address, {0x26E96: "opponent frame"}) == "opponent frame"


def test_the_walk_gives_up_after_its_reach():
    insns = sweep(HELD[:14] + bytes.fromhex("4e71") * 5 + HELD[-6:])
    (call,) = lookup_calls(insns, {0x25C70})
    assert runner_after(insns, call.address, {0x26E96: "opponent frame"}, reach=5) is None
    assert runner_after(insns, call.address, {0x26E96: "opponent frame"}, reach=6) == "opponent frame"


def test_the_records_report_lists_the_fighters_palettes_and_his_row_in_each_hold_table(tmp_path):
    code = bytearray(_program_with_palette(0xA80, 0x0A80, list(range(0x100, 0x10F))))
    code[0x250000:0x250000 + 36 * 8] = bytes.fromhex("13000001" "13008001") * 36
    calls = [LookupCall(0x100, 0x25C70, 0x250000, 8), LookupCall(0x200, 0x25C70, 0x250000, 8)]
    sets, summaries = _write_records(bytes(code), 0x13, calls, tmp_path, runners={0x100: "opponent frame"})
    palettes = (tmp_path / "palettes.tsv").read_text().splitlines()
    assert palettes[0] == "set\tnumber\toffset\theader_ok\tuniform"
    assert palettes[1] == "colour 0\tA80\t577538\t1\t0"
    assert len(palettes) == 1 + 9 * 8                      # eight colour sets and the portrait set, eight each
    tables = (tmp_path / "hold-tables.tsv").read_text().splitlines()
    assert tables[0] == ("table\tsize\trecords\tpicker\trunner\tclosed_rows\tflags\tfighter_offset\t"
                         "fighter_closed\tfighter_distinct\tfighter_as_id0\tcalls")
    assert tables[1] == f"250000\t8\t2\town\topponent frame\t36\t0,40\t{0x250000 + 0x13 * 8:X}\t1\t0\t1\t2"
    assert [item.records for item in summaries] == [2]


def test_the_records_report_writes_no_hold_tables_without_lookup_calls(tmp_path):
    _write_records(_program_with_palette(0xA80, 0x0A80, list(range(0x100, 0x10F))), 0x13, [], tmp_path)
    assert (tmp_path / "palettes.tsv").exists() and not (tmp_path / "hold-tables.tsv").exists()
    assert (tmp_path / "commands.tsv").exists() and (tmp_path / "animation.tsv").exists()


def test_command_targets_are_read_from_five_offset_tables():
    code = bytearray(0x20000)
    import struct
    # For fighter 0x13 in table 0x1DF74: offset +0x200 -> target 0x1DF74 + 0x200 = 0x1E174
    for idx, tbl in enumerate(COMMAND_TABLES):
        struct.pack_into(">h", code, tbl + 0x13 * 2, (idx + 1) * 0x100)
    targets = read_command_targets(bytes(code), 0x13)
    assert len(targets) == 5
    assert [t.role for t in targets] == list(COMMAND_ROLES)
    assert targets[0].target == COMMAND_TABLES[0] + 0x100
    assert targets[1].target == COMMAND_TABLES[1] + 0x200


def test_fighter_animation_tables_are_read_from_directory():
    code = bytearray(0x600000)
    import struct
    from match.svc_id_static import ANIMATION_INDEX_TABLE, ANIMATION_SCRIPT_TABLE, ANIMATION_PROP_TABLE
    # For fighter 0x13:
    struct.pack_into(">I", code, ANIMATION_INDEX_TABLE + 0x13 * 4, 0x0A189C)
    struct.pack_into(">I", code, ANIMATION_SCRIPT_TABLE + 0x13 * 4, 0x25AA9E)
    struct.pack_into(">I", code, ANIMATION_PROP_TABLE + 0x13 * 4, 0x0026DE92)
    anim = read_fighter_animation_tables(bytes(code), 0x13)
    assert anim.index_table == 0x0A189C
    assert anim.script_table == 0x25AA9E
    assert anim.prop == 0x0026DE92
    assert anim.script_file_offset == 0x45AA9E

