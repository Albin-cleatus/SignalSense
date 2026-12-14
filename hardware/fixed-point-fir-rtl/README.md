# Fixed-point FIR RTL — review candidate

An independent educational digital design project extending DSP software concepts into streaming hardware. AI-assisted initial implementation; student review, execution and original contribution pending. No confidential research material.

## Design

Both variants implement H(z)=(1+z^-1)^3/8, with Q1.15 samples and coefficient integers [4096,12288,12288,4096]. Each accepted sample produces a registered 34-bit raw sum and a signed 16-bit result (arithmetic right shift by 15; negative values floor). DC gain=1, Nyquist gain=0, group delay=1.5 accepted samples.

Direct: 4096*x0+12288*x1+12288*x2+4096*x3.
Symmetric shift-add: a=x0+x3, b=x1+x2, w=a+b+2*b, raw=w<<12. Pair sums require signed 17 bits; weighted sum requires 19 bits (range -262144 to 262136). Sign extend before shifting. No explicit multiplier in optimized source. Synthesis may already optimize constant multiplication in the baseline, so savings are not guaranteed.

| Property | Direct | Shift-add |
|---|---|---|
| Input and output width | 16 | 16 |
| Raw sum width | 34 | 34 |
| Source multiplication operators | 4 | 0 |
| Accepted samples/cycle, no stalls | 1 | 1 |
| Output register latency | 1 edge to earliest downstream transfer | same |
| Generic mapped cell count | pending | pending |
| Timing/power/FPGA/silicon | not measured | not measured |

Interface: synchronous active-high reset; accepted transfer on rising edge when valid and ready are high and reset is low. Reset clears history and drops pending output. Input history advances only on accepted input. Output valid and both payloads remain stable during stalls until transfer or reset. The source holds valid and data while stalled. Combinational backpressure path; not AXI4-Stream compliant. No coefficient reconfiguration or saturation needed for these nonnegative unity-sum coefficients.

## Reproduction (Ubuntu)

    sudo apt update
    sudo apt install -y python3 make iverilog yosys gtkwave
    make all
    make wave
    gtkwave build/fir4.vcd

Run inside hardware/fixed-point-fir-rtl when using the SignalSense review branch. The standalone folder has no dependency on SignalSense. Python-only: python3 model/reference.py.

- make regression: five deterministic 10,000-cycle random sequences plus directed edges, comparing BOTH RTL variants against a Python direct-convolution oracle cycle by cycle.
- make synth: identical generic Yosys mapping settings, JSON netlists, tool version and cell-type comparison. Cell count is not physical area.
- make formal: SAT proof target for all four signed input words at the combinational datapath; not a sequential proof.
- make wave: waveform for debugging.
- CI should execute these steps; see workflow run and logs before claiming verification.

## Review acceptance

1. Python oracle tests pass, including 7^4 edge combinations and 100,000 seeded arithmetic pairs.
2. Both HDL variants pass five seeds, stalls, reset while stalled and signed rails.
3. SAT proof reports success (not just timeout).
4. Both netlists pass Yosys check; inspect comparison.json and explain actual results even if optimization loses.
5. Student explains fixed-point widths, negative flooring, handshake and limitations, reproduces results and records own changes before resume claims.

## Sources and design basis

- AMD, Versal DSP Engine Architecture Manual AM004, [Symmetric Systolic FIR Filter](https://docs.amd.com/r/en-US/am004-versal-dsp-engine/Symmetric-Systolic-FIR-Filter): symmetric tap pairing and pre-addition.
- AMD FIR Compiler PG149, [Filter Symmetry](https://docs.amd.com/r/en-US/pg149-fir-compiler/Filter-Symmetry): symmetry in production FIR architecture.
- Arm, [AMBA AXI and ACE Protocol Specification](https://developer.arm.com/documentation/ihi0022/latest/): ready/valid transfer concept only, no compliance claim.
- YosysHQ, [command reference](https://yosyshq.readthedocs.io/projects/yosys/en/latest/cmd_ref.html): synth, check, SAT, netlist export.

Status: review candidate. HDL simulation, SAT, cell counts and physical implementation are not yet verified. No publication, tapeout, or hardware performance claim.
