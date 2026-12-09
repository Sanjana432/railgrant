import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent


def replay(policy, trace, beats, seed=275):
    if policy not in ("fixed","round") or trace not in ("full","bursty") or not 20 <= beats <= 100:
        raise ValueError("Choose arbitration, traffic, and 20–100 cycles.")
    cmd = [os.environ.get("RAIL_VVP","vvp"), str(ROOT/"build"/"replay"),
           f"+policy={int(policy=='round')}",f"+mode={int(trace=='bursty')}",f"+beats={beats}",f"+seed={seed}"]
    try:
        output = subprocess.run(cmd,check=True,capture_output=True,text=True,timeout=5)
    except subprocess.SubprocessError as error:
        raise RuntimeError("The RTL replay failed.") from error
    rows = [tuple(map(int,line.split(","))) for line in output.stdout.splitlines()
            if line.count(",")==4]
    if len(rows)!=beats:
        raise RuntimeError("The simulator did not emit the requested cycles.")
    return rows


def run(inputs):
    trace, beats = inputs.get("traffic"), int(inputs.get("cycles","40"))
    fixed, fair = (replay(policy,trace,beats) for policy in ("fixed","round"))
    hist = [[sum(ready and valid and selected==index for _,_,ready,valid,selected in rows)
             for index in range(4)] for rows in (fixed,fair)]
    table = [[cycle,f"{mask:04b}", "Ready" if ready else "Stalled",
              f"L{selected}" if valid else "—", "Accepted" if ready and valid else "Held" if valid else "Idle"]
             for cycle,mask,ready,valid,selected in fair]
    return {
        "summary":"Icarus Verilog ran both arbiters. The trace table shows the round-robin selection on every cycle.",
        "metrics":[["Least-served lane · fixed",min(hist[0])],["Least-served lane · round robin",min(hist[1])],
                   ["Transfers · round robin",sum(hist[1])]],
        "chart":{"title":"Accepted transfers per lane · round robin","points":[
            {"label":f"Lane {i}","value":b,"detail":f"Lane {i} · fixed {a} · round robin {b}"}
            for i,(a,b) in enumerate(zip(*hist,strict=True))]},
        "table":{"title":"RTL cycle trace","columns":["Cycle","Request bits","Consumer","Selection","Result"],"rows":table},
    }
