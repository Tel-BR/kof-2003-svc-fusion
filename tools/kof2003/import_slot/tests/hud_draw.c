/* Execute the owner's HUD routines against a RAM and fix-layer video bus. */
#include <assert.h>
#include <stdint.h>
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include "m68k.h"

struct Machine {
    uint8_t ram[0x10000];
    uint16_t vram[0x10000], address, stride;
    unsigned writes;
};
static struct Machine reference, candidate, *machine;
static uint8_t stock[0x100000], installed[0x100000];
static const uint8_t *rom;

unsigned m68k_read_memory_8(unsigned a) {
    if (a < sizeof stock) return rom[a];
    if ((a >> 16) == 0x10) return machine->ram[a & 0xffff];
    return 0;
}
unsigned m68k_read_memory_16(unsigned a) { return m68k_read_memory_8(a) * 256 + m68k_read_memory_8(a+1); }
unsigned m68k_read_memory_32(unsigned a) { return m68k_read_memory_16(a) * 65536u + m68k_read_memory_16(a+2); }
unsigned m68k_read_immediate_16(unsigned a) { return m68k_read_memory_16(a); }
unsigned m68k_read_immediate_32(unsigned a) { return m68k_read_memory_32(a); }
unsigned m68k_read_pcrelative_8(unsigned a) { return m68k_read_memory_8(a); }
unsigned m68k_read_pcrelative_16(unsigned a) { return m68k_read_memory_16(a); }
unsigned m68k_read_pcrelative_32(unsigned a) { return m68k_read_memory_32(a); }
unsigned m68k_read_disassembler_16(unsigned a) { return m68k_read_memory_16(a); }
unsigned m68k_read_disassembler_32(unsigned a) { return m68k_read_memory_32(a); }
void m68k_write_memory_8(unsigned a, unsigned v) { if ((a >> 16) == 0x10) machine->ram[a & 0xffff] = v; }
void m68k_write_memory_16(unsigned a, unsigned v) {
    if (a == 0x3c0000) machine->address = v;
    else if (a == 0x3c0004) machine->stride = v;
    else if (a == 0x3c0002) {
        machine->vram[machine->address] = v;
        machine->address += machine->stride;
        ++machine->writes;
    }
    else { m68k_write_memory_8(a, v >> 8); m68k_write_memory_8(a+1,v); }
}
void m68k_write_memory_32(unsigned a, unsigned v) { m68k_write_memory_16(a,v>>16); m68k_write_memory_16(a+2,v); }

static void call(unsigned pc, unsigned tag) {
    m68k_pulse_reset();
    m68k_set_reg(M68K_REG_SR,0x2700);
    m68k_set_reg(M68K_REG_A7,0x10fffc);
    m68k_set_reg(M68K_REG_PC,pc);
    m68k_set_reg(M68K_REG_A0,0x108010);
    m68k_set_reg(M68K_REG_A5,0x108000);
    m68k_set_reg(M68K_REG_A6,0x3c0000);
    m68k_set_reg(M68K_REG_D3,0x12345678);
    m68k_set_reg(M68K_REG_D7,tag);
    m68k_write_memory_32(0x10fffc,0x108000);
    m68k_write_memory_32(0x108000,0x4e722700);
    m68k_execute(5000);
    assert(m68k_get_reg(NULL,M68K_REG_PC) == 0x108004);
    if (pc == 0x1ed44) assert(m68k_get_reg(NULL,M68K_REG_D3) == 0x12345678);
}


static void load_program(const char *path, uint8_t *destination) {
    FILE *file = fopen(path, "rb");
    assert(file && fread(destination, 1, sizeof stock, file) == sizeof stock);
    fclose(file);
}

static void draw_bars(unsigned side, unsigned active) {
    machine->ram[0xa53c + side] = active;
    call(0x1f5fe, side);
    call(side ? 0x1e59c : 0x1e568, 0);
}

/* Compare the viewport after each tag with the stock renderer. Only the active
   imported leader may change one cell, using its native leader attribute. */
static void check_tags(unsigned side, unsigned leader, unsigned imported_rows) {
    unsigned roster = side ? 0x7d15 : 0x7d12;
    unsigned cap = side ? 0x74a4 : 0x7044;
    unsigned palette_table = side ? 0x6efc4 : 0x6efb4;
    memset(&reference, 0, sizeof reference);
    reference.ram[0x7d18 + side] = leader;
    for (unsigned row = 0; row < 3; ++row)
        reference.ram[roster + row] = (imported_rows & (1u << row) ? 0x30 : 0) + row + (side ? 0x80 : 0);
    /* Give the opposite side a different leader and keep its roster original. */
    reference.ram[0x7d18 + !side] = (leader + 1) % 3;
    candidate = reference;

    for (unsigned tag = 0; tag < 4; ++tag) {
        unsigned active = (leader + tag) % 3;
        rom = stock;
        machine = &reference;
        draw_bars(side, active);
        if ((imported_rows & (1u << active)) && active == leader) {
            unsigned attribute = stock[palette_table + 4 * leader + active];
            reference.vram[cap + active] = (attribute << 8) | (reference.vram[cap + active] & 0xff);
        }
        rom = installed;
        machine = &candidate;
        draw_bars(side, active);
        if (memcmp(reference.vram, candidate.vram, sizeof reference.vram)) {
            fprintf(stderr, "Wrong bar after tag %u: side %u, leader %u, active %u, roster mask %u\n",
                    tag, side + 1, leader, active, imported_rows);
            exit(1);
        }
    }
}

static void check_names(unsigned side, unsigned row, unsigned fighter, unsigned leader, unsigned active) {
    static const unsigned widths[] = {5, 7, 7};
    unsigned width = widths[fighter];
    unsigned first_tile = 0xb6;  /* first tile allocated to the three authored plates */
    for (unsigned prior = 0; prior < fighter; ++prior)
        first_tile += widths[prior];
    unsigned slot = 0x30 + fighter;
    unsigned pos = (side ? 0x74c7 - width * 32 : 0x7047) + row;
    rom = installed;
    unsigned attr = m68k_read_memory_16(side ? 0x1f8ba : 0x1f8a6);
    machine = &candidate;
    memset(machine, 0, sizeof *machine);
    machine->ram[0x7d18 + side] = leader;
    machine->ram[0xa53c + side] = active;
    m68k_write_memory_16(0x108010, installed[0x6e9d0 + slot * 2]);
    m68k_write_memory_16(0x108012, pos);
    m68k_write_memory_16(0x108014, attr);
    call(0x1ed44, 0);
    assert(machine->writes == width);
    for (unsigned column = 0; column < width; ++column)
        assert(machine->vram[pos + column * 32] == (attr | (first_tile + column)));
}

int main(int argc, char **argv) {
    assert(argc == 3);
    load_program(argv[1], stock);
    load_program(argv[2], installed);
    m68k_init();
    m68k_set_cpu_type(M68K_CPU_TYPE_68000);
    for (unsigned side = 0; side < 2; ++side) {
        for (unsigned leader = 0; leader < 3; ++leader) {
            for (unsigned imported_rows = 0; imported_rows < 8; ++imported_rows)
                check_tags(side, leader, imported_rows);
            for (unsigned active = 0; active < 3; ++active)
                for (unsigned row = 0; row < 3; ++row)
                    for (unsigned fighter = 0; fighter < 3; ++fighter)
                        check_names(side, row, fighter, leader, active);
        }
    }
    return 0;
}
