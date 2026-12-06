from itertools import product

import cocotb
from cocotb.triggers import Timer


# Transition table is indexed by present state and sampled input.
NEXT = {
    0b000: (0b001, 0b010),
    0b001: (0b011, 0b100),
    0b011: (0b000, 0b000),
    0b010: (0b100, 0b011),
    0b100: (0b000, 0b000),
}
HIGH = {0b011: 1, 0b100: 0}


@cocotb.test()
async def mealy_state_table(dut):
    dut.clk.value = 0
    dut.ena.value = 1
    dut.rst_n.value = 0
    dut.ui_in.value = 0
    dut.uio_in.value = 0x5A
    await Timer(10, units="ns")
    dut.clk.value = 1
    await Timer(10, units="ns")

    def check(state, z1):
        got = int(dut.uo_out.value)
        assert got == (z1 << 3) | state, (f"{got:08b}", state, z1)
        assert int(dut.uio_out.value) == int(dut.uio_oe.value) == 0

    check(0, 0)
    visited = set()
    for sequence in product((0, 1), repeat=3):
        state = 0
        dut.rst_n.value = 1
        for x1 in sequence:
            dut.clk.value = 0
            dut.ui_in.value = 0xA0 | x1
            await Timer(10, units="ns")
            check(state, 0)
            dut.clk.value = 1
            next_state = NEXT[state][x1]
            await Timer(10, units="ns")
            z1 = int(HIGH.get(next_state) == x1)
            check(next_state, z1)
            dut._log.info("state=%s x1=%d next=%s post_edge_z1=%d",
                          f"{state:03b}", x1, f"{next_state:03b}", z1)
            visited.add((state, x1))
            state = next_state
        assert state == 0

    # Reach C and E separately. Change x1 while clk is held high and
    # verify that z1 responds while the state pins hold their encoding.
    for target, path in ((0b011, (0, 0)), (0b100, (0, 1))):
        for x1 in path:
            dut.clk.value = 0
            dut.ui_in.value = x1
            await Timer(10, units="ns")
            dut.clk.value = 1
            await Timer(10, units="ns")
        for x1 in (0, 1, 0):
            dut.ui_in.value = x1
            await Timer(10, units="ns")
            check(target, int(HIGH[target] == x1))
        dut.rst_n.value = 0
        await Timer(10, units="ns")
        check(target, int(HIGH[target] == 0))
        dut.clk.value = 0
        await Timer(10, units="ns")
        check(target, 0)
        dut.clk.value = 1
        await Timer(10, units="ns")
        check(0, 0)
        dut.rst_n.value = 1

    assert visited == {(state, x1) for state in NEXT for x1 in (0, 1)}
    dut._log.info("Passed 8 three-bit sequences and all 10 state/input pairs")
    dut._log.info("Passed high-phase input changes, falling edges and synchronous reset")
