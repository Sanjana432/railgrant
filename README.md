# RailGrant

RailGrant compares two synthesizable four-lane bus arbiters. It runs the RTL under Icarus Verilog and presents both accepted-transfer distributions and the round-robin cycle trace.

~~~sh
mkdir -p build
iverilog -g2012 -s testbench -o build/replay rtl/arbiter.sv sim/replay.sv
python -m unittest -v
python app.py
~~~

Open http://127.0.0.1:8102. In 100 saturated cycles the consumer accepts 60 transfers. Fixed priority sends all 60 from lane 0. Round robin sends 15 from each lane. Switch to bursty producers and inspect the held selection around the consumer's stalled cycles.

A request remains asserted until its transfer is accepted. The arbiter locks a selected lane while ready is low and advances the round-robin pointer only on a handshake. The independent Python checker reconstructs the expected winner on every cycle for twelve traffic, arbitration, and seed combinations. The scheduler guarantees service within four accepted transfers for a continuously requesting lane when the consumer eventually accepts work. It does not promise a finite cycle delay under indefinite backpressure or implement multiple clock domains.
