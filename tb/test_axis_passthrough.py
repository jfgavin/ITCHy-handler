# cocotb tests for rtl/axis_passthrough.sv. Run with `pytest`; WAVES=1 also dumps a VCD.

import random
from pathlib import Path

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles
from cocotb_tools.runner import get_runner
from cocotbext.axi import AxiStreamBus, AxiStreamFrame, AxiStreamSink, AxiStreamSource

ROOT = Path(__file__).resolve().parents[1]
TOPLEVEL = "axis_passthrough"
CLK_PERIOD_NS = 6.4  # 156.25 MHz, the 10G MAC clock


def random_stalls(probability):  # cocotbext-axi pause generator: True stalls one cycle
    while True:
        yield random.random() < probability


async def start(dut, stall_input, stall_output):
    Clock(dut.clk, CLK_PERIOD_NS, unit="ns").start()
    source = AxiStreamSource(AxiStreamBus.from_prefix(dut, "s_axis"), dut.clk, dut.rst)
    sink = AxiStreamSink(AxiStreamBus.from_prefix(dut, "m_axis"), dut.clk, dut.rst)
    if stall_input:
        source.set_pause_generator(random_stalls(0.3))
    if stall_output:
        sink.set_pause_generator(random_stalls(0.3))

    dut.rst.value = 1
    await ClockCycles(dut.clk, 4)
    dut.rst.value = 0
    await ClockCycles(dut.clk, 2)
    return source, sink


@cocotb.test(timeout_time=1, timeout_unit="ms")
@cocotb.parametrize(stall_input=[False, True], stall_output=[False, True])
async def frames_pass_through_unchanged(dut, stall_input, stall_output):
    source, sink = await start(dut, stall_input, stall_output)

    sent = [random.randbytes(random.randint(1, 64)) for _ in range(200)]  # 1-64 B hits every tkeep
    for payload in sent:
        await source.send(AxiStreamFrame(payload))

    for i, payload in enumerate(sent):
        frame = await sink.recv()
        assert frame.tdata == payload, f"frame {i} corrupted"
    assert sink.empty(), "sink received extra frames"


def test_axis_passthrough():  # pytest entry point: Verilator build, then the cocotb tests
    build_dir = ROOT / "sim_build" / TOPLEVEL
    runner = get_runner("verilator")
    runner.build(
        sources=[ROOT / "rtl" / f"{TOPLEVEL}.sv"],
        hdl_toplevel=TOPLEVEL,
        build_dir=build_dir,
        timescale=("1ns", "1ps"),
        always=True,
    )
    runner.test(hdl_toplevel=TOPLEVEL, test_module=Path(__file__).stem, build_dir=build_dir)
