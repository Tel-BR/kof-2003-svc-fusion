"""Static reader inventory for SVC Chaos fighter IDs (wayfinder ticket 28).

The code here is invented 68000 machine code, not game bytes.
"""
import pytest

pytest.importorskip("capstone")

from match.svc_id_static import (  # noqa: E402
    Insn, field_uses, lookup_calls, normalise_program, pointer_uses, summarise, sweep, table_reads)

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
