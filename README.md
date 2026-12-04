# ITCHy-handler

Feed handler for the NASDAQ ITCH 5.0 in SystemVerilog, verified with cocotb against a Python reference model.

## Requirements

- Python 3.13+
- [Verilator](https://verilator.org) 5.x on your `PATH` (CI uses 5.054). Distro packages are often older; [ci.yaml](.github/workflows/ci.yaml) shows a build from source.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
pre-commit install
```

## Running the tests

```bash
pytest
```

Each `tb/test_*.py` builds its RTL with Verilator into `sim_build/`, then runs its cocotb tests.

```bash
pytest -k axis_passthrough   # one testbench
pytest -s                    # show the simulator log
WAVES=1 pytest               # also write sim_build/<toplevel>/dump.vcd for GTKWave
```

## Linting

```bash
pre-commit run --all-files
```

Runs `verilator --lint-only -Wall` on the RTL. It only checks files git tracks, so `git add` new files first.

## Layout

```
rtl/   SystemVerilog sources
tb/    cocotb testbenches, run through pytest
```

CI ([ci.yaml](.github/workflows/ci.yaml)) runs the lint and tests on every push to `main` and on pull requests.
